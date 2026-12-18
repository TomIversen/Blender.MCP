"""Check the saved scene, decode film samples and compare frame 289."""
from pathlib import Path
import sys

import bpy
import numpy as np

args = sys.argv[sys.argv.index("--") + 1:]
base = Path(args[0]).resolve()
s = bpy.context.scene
r = s.render
dims = (r.resolution_x, r.resolution_y)
assert dims == (1920, 1080) and r.resolution_percentage == 100
assert (s.frame_start, s.frame_end, s.frame_current) == (1, 432, 289)
assert s.camera and s.camera.animation_data and r.fps / r.fps_base == 24
assert all(s.objects[name].animation_data for name in ("Flight", "Copper leaf", "Throat", "Dew"))
still = bpy.data.images.load(str(base.with_suffix(".png")))
assert tuple(still.size) == dims
clip = bpy.data.movieclips.load(str(base.with_suffix(".mp4")))
assert tuple(clip.size) == dims and clip.frame_duration == 432
assert abs(clip.fps - 24) < .001
print("Verified", clip.name, tuple(clip.size), clip.frame_duration, clip.fps)

# Decode with a temporary strip in the active scene, without the project's AgX transform.
review = s
review.view_settings.look = "None"
editor = review.sequence_editor_create()
editor.strips.new_movie("Film", clip.filepath, 1, 1)
review.view_settings.view_transform = "Standard"
out = Path(args[1]).resolve()
out.mkdir(parents=True, exist_ok=True)
r = review.render
r.resolution_x, r.resolution_y = dims
r.image_settings.file_format = "PNG"
r.image_settings.color_mode = "RGB"
r.fps = 24

def rgb(image):
    pixels = np.empty(dims[0] * dims[1] * 4, dtype=np.float32)
    image.pixels.foreach_get(pixels)
    return pixels.reshape((-1, 4))[:, :3]

for frame in [289, 1, 28, 55, 76, 115, 150, 184, 220, 260, 375, 390, 432]:
    review.frame_set(frame)
    r.resolution_percentage = 100 if frame == 289 else 30
    r.filepath = str(out / f"film{frame}.png")
    bpy.ops.render.render(scene=review.name, write_still=True)
    if frame == 289:
        decoded = bpy.data.images.load(r.filepath)
        error = float(np.mean(np.abs(rgb(decoded) - rgb(still))))
        print("Frame 289 mean absolute RGB difference", error)
        assert error < .02, "Check still against video"

