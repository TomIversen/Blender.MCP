"""Content-addressed PNG sequences on the shared Docker volume."""
import fcntl
import hashlib
import json
import struct
import zlib
from contextlib import contextmanager
from pathlib import Path


def digest(source):
    with source.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


@contextmanager
def sequence(source):
    directory = Path("/frames") / source.parent.name / source.suffix[1:] / digest(source)
    directory.mkdir(parents=True, exist_ok=True)
    with (directory / ".lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        print("PNG cache:", directory, flush=True)
        yield directory


def png(directory, number):
    return directory / f"{number:06d}.png"


def valid(path, size):
    if not path.is_file():
        return False
    with path.open("rb") as stream:
        if stream.read(8) != b"\x89PNG\r\n\x1a\n":
            return False
        header = pixels = False
        while chunk := stream.read(8):
            if len(chunk) != 8:
                return False
            length, kind = struct.unpack(">I4s", chunk)
            if length > 128 * 1024**2:
                return False
            data = stream.read(length)
            if len(data) != length or stream.read(4) != struct.pack(">I", zlib.crc32(kind + data)):
                return False
            if kind == b"IHDR":
                header = data[:8] == struct.pack(">II", *size)
            if kind == b"IDAT":
                pixels = True
            if kind == b"IEND":
                return header and pixels and not length
    return False


def metadata(directory, info=None):
    path = directory / "sequence.json"
    if path.exists():
        saved = json.loads(path.read_text())
        if info is not None and info != saved:
            raise ValueError("Sequence settings changed. Use a fresh source.")
        return saved
    if info is None:
        raise FileNotFoundError("Run render.ps1 -Format Frames first.")
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(info))
    tmp.replace(path)
    return info


def first_missing(directory, info):
    return next((i for i in range(1, info["count"] + 1)
                 if not valid(png(directory, i), info["size"])), None)

