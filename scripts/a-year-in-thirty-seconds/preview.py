"""Render small seasonal proofs without overwriting the deliverables."""
import sys
from pathlib import Path
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from render_scene import configure_device
s = bpy.context.scene
assert s.cycles.device == 'GPU'
configure_device(s,'CUDA')
s.cycles.samples = 5
s.render.resolution_percentage = 30
folder = Path(__file__).resolve().parents[2]/'renders/a-year-in-thirty-seconds'
folder.mkdir(parents=True,exist_ok=True)
for f in [457,1,114,290,532,629,720]:
    s.frame_set(f)
    s.render.filepath = str(folder/f'{f}.png')
    bpy.ops.render.render(write_still=True)

