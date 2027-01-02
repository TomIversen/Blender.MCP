"""Quick composition checks on a saved project, without saving overrides."""
import bpy,sys,time
import os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from render_scene import configure_device
s=bpy.context.scene
assert s.cycles.device=='GPU'
configure_device(s,'CUDA')
s.render.resolution_percentage=20
s.cycles.samples=4
s.render.image_settings.file_format='PNG'
folder=Path(os.environ.get('PREVIEW_DIR','/tmp/coffee-check'))
folder.mkdir(parents=True,exist_ok=True)
for f in (1,70,145,205,257,301,347,420,550,625,711,760,841,920,982,1003,1008,1011,1014,1021,1051,1080):
    s.frame_set(f)
    s.render.filepath=str(folder/('check-%d.png'%f))
    t=time.perf_counter()
    bpy.ops.render.render(write_still=True)
    print(f,round(time.perf_counter()-t,2),flush=True)


