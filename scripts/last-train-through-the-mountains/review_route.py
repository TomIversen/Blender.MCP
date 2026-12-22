"""Render representative survey frames without changing the saved project."""
from pathlib import Path
import sys
import bpy

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import render_scene

s = bpy.context.scene
assert s.frame_end == 1080
render_scene.configure_device(s,'CUDA')
s.render.resolution_percentage = 20
s.render.use_persistent_data = True
s.cycles.samples = 5
s.render.image_settings.file_format = 'PNG'
for frame in (577,316,827,965,1080,1):
    s.frame_set(frame)
    out = Path(bpy.data.filepath).with_name(f'route-{frame:04}.png')
    assert not out.exists(), out
    s.render.filepath = str(out)
    bpy.ops.render.render(write_still=True)
