"""Render the edit at every cut and selected interior frames without changing the saved project."""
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
s.cycles.samples = 5
s.render.image_settings.file_format = 'PNG'
assert s['cut_version']=='8.5'
frames = [int(f) for f in sys.argv[sys.argv.index('--')+1:]] if '--' in sys.argv else [
    817,960,481,798,875,1,80,144,145,260,288,289,355,420,480,577,672,673,750,816,961,1015,1056,1080]
for frame in frames:
    s.frame_set(frame)
    out = Path(bpy.data.filepath).with_name(f'shot-{frame:04}.png')
    assert not out.exists(),out
    s.render.filepath = str(out)
    bpy.ops.render.render(write_still=True)
