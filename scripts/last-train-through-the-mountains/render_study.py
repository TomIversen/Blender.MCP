"""Render the 120-frame mechanism study without changing the saved 4K settings."""
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from render_scene import render_scene

scene = bpy.context.scene
assert scene.frame_end == 120 and scene.frame_start == 1
scene.render.use_persistent_data = True
# The shared video exporter renders at half resolution with eight samples.
scene.render.resolution_x, scene.render.resolution_y = 1280, 720
output = Path(bpy.data.filepath).with_suffix('.mp4')
render_scene(scene, output, None, 'CUDA')
