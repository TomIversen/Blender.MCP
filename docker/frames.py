"""Inventory and selectively clear the shared PNG cache."""
import argparse
import fcntl
import hashlib
import json
import os
import re
import stat
from collections import defaultdict
from contextlib import ExitStack
from pathlib import Path

SCENE = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
HASH = re.compile(r"[a-f0-9]{64}")
FRAME = re.compile(r"(?:[0-9]{6,}\.png(?:\.tmp)?|pending\.png)")


def directories(root, pattern):
    for path in sorted(root.iterdir()):
        if pattern.fullmatch(path.name) and not path.is_symlink() and path.is_dir():
            yield path


def inventory(root, args, stack):
    for scene in directories(root, SCENE):
        if args.scene and args.scene != scene.name:
            continue
        for kind in directories(scene, re.compile("blend|mp4")):
            if args.source and args.source != kind.name:
                continue
            for folder in directories(kind, HASH):
                if args.hash and not folder.name.startswith(args.hash):
                    continue
                # Keep the same lock inode as the renderer, including after cleanup.
                busy = False
                try:
                    fd = os.open(folder / ".lock", os.O_RDONLY | os.O_NOFOLLOW)
                    lock = stack.enter_context(os.fdopen(fd, "rb"))
                    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    if not args.apply:
                        lock.close()
                except (BlockingIOError, FileNotFoundError):
                    busy = True
                files = []
                for path in sorted(folder.iterdir()):
                    if not FRAME.fullmatch(path.name):
                        continue
                    try:
                        item = path.lstat()
                    except FileNotFoundError:
                        continue
                    if stat.S_ISREG(item.st_mode):
                        files.append((path, item.st_size, item.st_mtime_ns, item.st_ino))
                if not files and not busy:
                    continue
                expected = "?"
                manifest = folder / "sequence.json"
                if manifest.is_file() and not manifest.is_symlink():
                    try:
                        expected = int(json.loads(manifest.read_text())["count"])
                    except (ValueError, TypeError, KeyError):
                        pass
                yield folder, files, expected, busy


def run(args, root=Path("/frames")):
    with ExitStack() as stack:
        rows = list(inventory(root, args, stack))
        if args.hash and len(rows) > 1:
            raise SystemExit("Ambiguous hash. Specify more characters.")
        totals = defaultdict(int)
        selected = []
        if not args.usage:
            print('Scene                                  Input SHA-256       PNGs / expected       Size     State')
        for folder, files, expected, busy in rows:
            scene, source, digest = folder.relative_to(root).parts
            size = sum(item[1] for item in files)
            totals[scene, source] += size
            if not args.usage:
                count = sum(p.stem.isdigit() for p, *_ in files)
                status = "BUSY / skipped" if busy else "idle"
                print(f"{scene:38} {source:5} {digest[:12]} {count:6}/{expected:<6} {size/2**20:10.2f} MiB  {status}")
            if not busy:
                selected.extend(files)
        if args.usage:
            for (scene, source), size in sorted(totals.items()):
                print(f"{scene:38} {source:5} {size/2**20:10.2f} MiB")
        print(f"Total PNG storage: {sum(totals.values())/2**20:.2f} MiB")
        if not args.clean:
            return
        if not args.scene and not args.all:
            raise SystemExit("Cleanup requires --scene or --all.")
        if not selected:
            print("No idle PNGs selected.")
            return
        # Refuse changes to the file set between preview and confirmation.
        token = hashlib.sha256(repr(selected).encode()).hexdigest()
        summary = f"{len(selected)} files ({sum(f[1] for f in selected)/2**20:.2f} MiB)"
        if not args.apply:
            print("Selected for deletion:", summary)
            print("PLAN=" + token)
            return
        if args.apply != token:
            raise SystemExit("Cache changed since preview. Run cleanup again.")
        for path, *_ in selected:
            path.unlink()
        print("Deleted", summary)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    scope = parser.add_mutually_exclusive_group()
    scope.add_argument("--scene")
    scope.add_argument("--all", action="store_true")
    parser.add_argument("--source", choices=["blend", "mp4"])
    parser.add_argument("--hash")
    parser.add_argument("--usage", action="store_true")
    parser.add_argument("--clean", action="store_true")
    parser.add_argument("--apply")
    run(parser.parse_args())

