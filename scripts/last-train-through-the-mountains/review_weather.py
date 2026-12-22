"""Render consecutive weather review frames without changing the saved project."""
from pathlib import Path
import sys
import bpy

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import render_scene

s = bpy.context.scene
assert s.frame_end == 1080
render_scene.configure_device(s,'CUDA')
s.render.resolution_percentage = 15
s.render.use_persistent_data = True
s.cycles.samples = 4
s.render.image_settings.file_format = 'PNG'
folder = Path(bpy.data.filepath).parent/'weather-review'
folder.mkdir(exist_ok=True)
s.render.image_settings.color_mode = 'RGB'
s.render.image_settings.color_depth = '8'
s.render.filepath = str(folder/'weather-')
s.render.use_overwrite = False
assert s['effects_phase']=='8.4'
for start,end in ((565,600),(289,312)):
    s.frame_start,s.frame_end = start,end
    bpy.ops.render.render(animation=True)
