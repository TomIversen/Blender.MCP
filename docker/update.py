"""Update the Compose pin only after validating a Blender 5.2 LTS image."""
import argparse
import fcntl
import re
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "docker-compose.yml"
INDEX = "https://download.blender.org/release/Blender5.2/"
VERSION = r"5\.2\.[0-9]+"
SHA = r"[0-9a-f]{64}"
PREVIOUS = rf"^x-previous: ({VERSION}) ({SHA})$"


def fetch(file=""):
    return subprocess.check_output(
        ["curl", "-fsSL", "--proto", "=https", "--retry", "3", "--max-time", "45", INDEX + file],
        text=True,
    )


def latest(index):
    patches = re.findall(r'href="blender-5\.2\.([0-9]+)-linux-x64\.tar\.xz"', index)
    if not patches:
        raise ValueError("No stable Linux x64 Blender 5.2 releases found")
    return f"5.2.{max(map(int, patches))}"


def checksum(version):
    name = f"blender-{version}-linux-x64.tar.xz"
    matches = re.findall(rf"^({SHA})[ \t]+\*?{re.escape(name)}$", fetch(f"blender-{version}.sha256"), re.M)
    if len(matches) != 1:
        raise ValueError(f"Missing or ambiguous SHA-256 for {name}")
    return matches[0]


def pin(config):
    version, = re.findall(rf"^ +BLENDER_VERSION: ({VERSION})$", config, re.M)
    digest, = re.findall(rf"^ +BLENDER_SHA256: ({SHA})$", config, re.M)
    if f"image: blender-mcp:{version}\n" not in config:
        raise ValueError("Compose image and build version disagree")
    return version, digest


def revised(config, target):
    old, digest = pin(config)
    version, sha = target
    body = re.sub(PREVIOUS + r"\n", "", config, flags=re.M)
    body = body.replace(f"image: blender-mcp:{old}\n", f"image: blender-mcp:{version}\n")
    body = body.replace(f"BLENDER_VERSION: {old}\n", f"BLENDER_VERSION: {version}\n")
    body = body.replace(f"BLENDER_SHA256: {digest}", f"BLENDER_SHA256: {sha}")
    return f"x-previous: {old} {digest}\n" + body


def validate(version):
    subprocess.run([
        "docker", "run", "--rm", "--pull=never", "--network=none", "--gpus", "all",
        "-v", f"{ROOT}:/workspace:ro", f"blender-mcp:{version}",
        "scenes/winter-rally/winter-rally.blend", "--python", "scripts/winter-rally/check_race.py",
        "--python", "docker/validate_candidate.py", "--", version,
    ], check=True)


def change(action):
    original = CONFIG.read_text()
    current, digest = pin(original)
    print(f"Active pin: {current}", flush=True)
    if action == "rollback":
        previous = re.search(PREVIOUS, original, re.M)
        if not previous:
            raise SystemExit("No previous release recorded")
        target = previous.groups()
    else:
        version = latest(fetch())
        print(f"Latest stable 5.2.x: {version}", flush=True)
        if int(version.split(".")[-1]) < int(current.split(".")[-1]):
            raise SystemExit("Release index is older than the active version")
        sha = checksum(version)
        if version == current:
            if sha != digest:
                raise SystemExit("Published checksum differs from the active pin")
            print("Already up to date.")
            return
        if action == "check":
            print("Update available. Run ./update-blender.ps1 -Update")
            return
        target = version, sha

    candidate = revised(original, target)
    compose = ["docker", "compose", "-f", "-"]
    subprocess.run(compose + ["config", "--quiet"], input=candidate, text=True, check=True)
    if action == "update":
        subprocess.run(compose + ["build", "blender"], input=candidate, text=True, check=True)
    validate(target[0])
    if CONFIG.read_text() != original:
        raise SystemExit("Compose changed while testing. Activation cancelled.")
    with tempfile.TemporaryDirectory(dir=CONFIG.parent) as folder:
        staged = Path(folder) / CONFIG.name
        staged.write_text(candidate)
        staged.replace(CONFIG)
    print(f"Active Blender version: {target[0]}. Previous image retained: {current}.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["check", "update", "rollback"])
    action = parser.parse_args().action
    with Path(__file__).open() as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        change(action)
