"""Quick composition checks on a saved project, without saving overrides."""
import bpy,sys,time
import os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from render_scene import configure_device
s=bpy.context.scene
assert s.cycles.device=='GPU'
configure_device(s,'CUDA')
s.render.resolution_percentage=35
s.cycles.samples=4
s.render.image_settings.file_format='PNG'
folder=Path(os.environ.get('PREVIEW_DIR','/tmp/coffee-check'))
folder.mkdir(parents=True,exist_ok=True)
for f in (301,319,324,326,328,330,332,334,345,370,401,841):
    s.frame_set(f)
    s.render.filepath=str(folder/('check-%d.png'%f))
    t=time.perf_counter()
    bpy.ops.render.render(write_still=True)
    print(f,round(time.perf_counter()-t,2),flush=True)


