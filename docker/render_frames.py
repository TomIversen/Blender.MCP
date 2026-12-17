"""Render numbered lossless frames to the Docker volume with atomic publication."""
import sys
from fractions import Fraction
from pathlib import Path

import bpy

sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parents[1] / "scripts")]
from render_scene import configure_device
from sequence import metadata, png, sequence, valid


def render_frames(scene, project, device, resume):
    render = scene.render
    start, end = scene.frame_start, scene.frame_end
    rate = (render.fps / Fraction(str(render.fps_base))).limit_denominator(1001)
    size = [render.resolution_x // 2, render.resolution_y // 2]
    if any(n % 2 for n in size):
        raise ValueError("H.264 export needs even frame dimensions")
    with sequence(project) as folder:
        info = metadata(folder, dict(size=size, fps=str(rate), count=end-start+1, audio=0))
        if not resume and any(folder.glob("*.png")):
            raise FileExistsError("Frames already exist. Use -Resume to fill gaps.")
        render.resolution_percentage = 50
        render.image_settings.media_type = "IMAGE"
        render.image_settings.file_format = "PNG"
        render.image_settings.color_mode = "RGB"
        render.image_settings.color_depth = "8"
        render.use_overwrite = True
        scene.cycles.samples = 8
        scene.cycles.use_adaptive_sampling = True
        scene.cycles.adaptive_threshold = .14
        scene.cycles.use_denoising = True
        configure_device(scene, device)
        completed = 0
        for i in range(1, info["count"]+1):
            dest = png(folder, i)
            if resume and valid(dest, size):
                continue
            scene.frame_set(start+i-1)
            temp = folder / "pending.png"
            render.filepath = str(temp)
            result = bpy.ops.render.render(write_still=True)
            if "FINISHED" not in result or not valid(temp, size):
                raise RuntimeError(f"PNG render failed at frame {scene.frame_current}")
            temp.replace(dest)
            completed += 1
            print(f"Saved PNG {i}/{info['count']}", flush=True)
        print(f"Rendered {completed}, reused {info['count']-completed} PNGs")


if __name__ == "__main__":
    device, mode = sys.argv[sys.argv.index("--")+1:]
    render_frames(bpy.context.scene, Path(bpy.data.filepath), device, mode == "resume")

