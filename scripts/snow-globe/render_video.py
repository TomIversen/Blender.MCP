"""Render the active snow globe scene to H.264/MP4."""

import argparse
import sys
from pathlib import Path
from shutil import copyfileobj
from tempfile import NamedTemporaryFile, TemporaryDirectory

import bpy


def render_video(scene, output, device):
    output = output.resolve()
    if output.suffix.lower() != ".mp4":
        raise ValueError("Choose a filename ending in .mp4.")
    if output.exists():
        raise FileExistsError(output)
    output.parent.mkdir(parents=True, exist_ok=True)

    scene.cycles.device = "CPU"
    if device == "CUDA":
        preferences = bpy.context.preferences.addons["cycles"].preferences
        preferences.compute_device_type = "CUDA"
        preferences.refresh_devices()
        cuda_devices = [item for item in preferences.devices if item.type == "CUDA"]
        if not cuda_devices:
            raise RuntimeError("No CUDA device found. Use --device CPU.")
        for item in preferences.devices:
            item.use = item.type == "CUDA"
        scene.cycles.device = "GPU"

    render = scene.render
    render.resolution_percentage = 60
    render.image_settings.media_type = "VIDEO"
    render.ffmpeg.format = "MPEG4"
    render.ffmpeg.codec = "H264"
    render.ffmpeg.constant_rate_factor = "HIGH"
    render.ffmpeg.audio_codec = "NONE"
    scene.cycles.samples = 16
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = .12
    scene.cycles.use_denoising = True

    with TemporaryDirectory(prefix="snow-globe-render-", dir=output.parent) as folder:
        render.filepath = str(Path(folder) / "snow-globe-")
        result = bpy.ops.render.render(animation=True)
        if "FINISHED" not in result:
            raise RuntimeError(f"Video rendering was cancelled: {result}")
        videos = list(Path(folder).glob("*.mp4"))
        if len(videos) != 1 or videos[0].stat().st_size == 0:
            raise RuntimeError("Blender did not produce a complete MP4 file.")
        # Create the published file in its destination folder so it inherits
        # the folder permissions instead of the private render directory ACL.
        staged_path = None
        try:
            with NamedTemporaryFile(dir=output.parent, prefix=".render-", suffix=".mp4", delete=False) as staged:
                staged_path = Path(staged.name)
                with videos[0].open("rb") as source:
                    copyfileobj(source, staged)
            if output.exists():
                raise FileExistsError(output)
            staged_path.rename(output)
        finally:
            if staged_path is not None:
                staged_path.unlink(missing_ok=True)
    print(f"Saved video: {output}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--device", "--enhet", choices=("CPU", "CUDA"), default="CPU")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    render_video(bpy.context.scene, args.output, args.device)


if __name__ == "__main__":
    main()
