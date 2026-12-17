"""Run inside the candidate image with only a read-only repository mount."""
import sys
from pathlib import Path

import bpy

expected = sys.argv[-1]
if bpy.app.version_string.split()[0] != expected:
    raise RuntimeError(f"Expected {expected}, found {bpy.app.version_string}")

sys.path.insert(0, "/workspace/scripts")
from render_scene import render_scene
import verify_scene

scene = bpy.context.scene
scene.render.resolution_x, scene.render.resolution_y = 640, 360
scene.cycles.samples = 8
path = Path("/tmp/rally.png")
render_scene(scene, path, None, "CUDA")
sys.argv = [__file__, "--", str(path)]
verify_scene.main()
if path.stat().st_size < 10000:
    raise RuntimeError("Unexpectedly small Winter Rally render")
print(f"Blender {expected} passed the CUDA render test.")
