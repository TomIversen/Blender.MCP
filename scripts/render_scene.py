"""Render an active Blender scene to PNG or MP4."""

import argparse
import sys
from pathlib import Path
from shutil import copyfileobj
from tempfile import NamedTemporaryFile, TemporaryDirectory

import bpy


def configure_device(scene, device):
    scene.cycles.device = "CPU"
    if device == "CUDA":
        preferences = bpy.context.preferences.addons["cycles"].preferences
        preferences.compute_device_type = "CUDA"
        preferences.refresh_devices()
        if not any(item.type == "CUDA" for item in preferences.devices):
            raise RuntimeError("No CUDA device found. Use --device CPU.")
        for item in preferences.devices:
            item.use = item.type == "CUDA"
        scene.cycles.device = "GPU"


def render_scene(scene, output, frame, device):
    output = output.resolve()
    extension = output.suffix.lower()
    if extension not in {".png", ".mp4"}:
        raise ValueError("Choose an output path ending in .png or .mp4.")
    if output.exists():
        raise FileExistsError(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    configure_device(scene, device)
    render = scene.render

    if extension == ".png":
        scene.frame_set(scene.frame_current if frame is None else frame)
        render.image_settings.media_type = "IMAGE"
        render.image_settings.file_format = "PNG"
        render.filepath = str(output)
        result = bpy.ops.render.render(write_still=True)
        if "FINISHED" not in result or not output.is_file():
            raise RuntimeError("Blender did not save the still image.")
    else:
        render.resolution_percentage = 50
        render.image_settings.media_type = "VIDEO"
        render.ffmpeg.format = "MPEG4"
        render.ffmpeg.codec = "H264"
        render.ffmpeg.constant_rate_factor = "HIGH"
        render.ffmpeg.audio_codec = "NONE"
        scene.cycles.samples = 8
        scene.cycles.use_adaptive_sampling = True
        scene.cycles.adaptive_threshold = .14
        scene.cycles.use_denoising = True
        with TemporaryDirectory(prefix="winter-scene-render-", dir=output.parent) as folder:
            render.filepath = str(Path(folder) / "winter-scene-")
            result = bpy.ops.render.render(animation=True)
            videos = list(Path(folder).glob("*.mp4"))
            if "FINISHED" not in result or len(videos) != 1 or videos[0].stat().st_size == 0:
                raise RuntimeError("Blender did not save a complete video.")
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
    print(f"Saved render: {output}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--frame", type=int, default=None, help="Frame to render for PNG output.")
    parser.add_argument("--device", choices=("CPU", "CUDA"), default="CPU")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    render_scene(bpy.context.scene, args.output, args.frame, args.device)


if __name__ == "__main__":
    main()

