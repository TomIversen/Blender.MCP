"""Run via docker compose run --rm --entrypoint python3 post docker/test_postprocess.py."""
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from postprocess import FF, PROFILES, encode, extract, probe
from sequence import png

with TemporaryDirectory() as root:
    folder = Path(root)
    source = folder / "av.mp4"
    subprocess.run(FF + [
        "-f", "lavfi", "-i", "testsrc2=s=320x180:r=30000/1001",
        "-f", "lavfi", "-i", "sine=frequency=440", "-t", "0.6",
        "-c:v", "libx264", "-c:a", "aac", str(source)
    ], check=True)
    info = extract(source, folder)
    assert info["audio"] == 1 and info["fps"] == "30000/1001"
    first = png(folder, 1).stat().st_mtime_ns
    png(folder, 3).write_bytes(b"truncated")
    extract(source, folder)
    assert png(folder, 1).stat().st_mtime_ns == first
    with patch("postprocess.probe", return_value=info), patch("postprocess.subprocess.run") as decoder:
        extract(source, folder)
        decoder.assert_not_called()
    for name in PROFILES:
        dest = folder / (name + ".mp4")
        encode(folder, source, dest, info, name)
        assert probe(dest) == info
        print("Verified", name, info)

    for name in PROFILES:
        dest = folder / (name + "-both.mp4")
        encode(folder, source, dest, info, name, fogglow=True, streaks=True)
        assert dest.read_bytes() != (folder / (name + ".mp4")).read_bytes()
        print("Verified both light effects with", name)
    for effect in ("fogglow", "streaks"):
        dest = folder / (effect + ".mp4")
        encode(folder, source, dest, info, "clean", **{effect: True})
        assert dest.read_bytes() != (folder / "clean.mp4").read_bytes()
    assert (folder / "fogglow.mp4").read_bytes() != (folder / "streaks.mp4").read_bytes()
