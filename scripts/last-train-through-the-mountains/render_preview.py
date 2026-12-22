"""Render the complete edit in restartable PNG ranges at the original 24 fps."""
from pathlib import Path
import sys
import time
import bpy

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from render_scene import configure_device

s = bpy.context.scene
r = s.render
assert bpy.app.version[:3]==(5,2,6) and s['cut_version']=='8.5'
assert (s.frame_start,s.frame_end,r.fps,r.fps_base,s.frame_current)==(1,1080,24,1,577)
configure_device(s,'CUDA')
r.resolution_x,r.resolution_y,r.resolution_percentage = 512,288,100
r.use_persistent_data = True
s.cycles.samples = 4
s.cycles.use_denoising = '--raw' not in sys.argv
s.cycles.volume_step_rate = 2
s.cycles.max_bounces = 2
r.image_settings.file_format = 'PNG'
r.image_settings.color_mode = 'RGB'
r.image_settings.color_depth = '8'
r.image_settings.compression = 12
args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
out = Path(__file__).resolve().parents[2]/'renders'/Path(__file__).parent.name/'phase-8.6'
folder = out/('test' if args else 'frames')
if '--raw' in args:
    args.remove('--raw')
    assert args, 'Specify the test frames after --raw'
    folder = out/'raw'
folder.mkdir(parents=True,exist_ok=True)
r.filepath = str(folder/'train-')
r.use_overwrite = False
def ready(f):
    file = folder/f'train-{f:04}.png'
    if not file.exists():
        return False
    with file.open('rb') as stream:
        stream.seek(-12,2)
        assert stream.read(8)==b'\0\0\0\0IEND',file
    return True

start = time.monotonic()
for lo,hi in ([(int(x),int(x)) for x in args] if args else [(1,144),(145,288),(289,480),(481,672),(673,816),(817,960),(961,1080)]):
    missing = [f for f in range(lo,hi+1) if not ready(f)]
    if not missing:
        continue
    s.frame_start,s.frame_end = missing[0],missing[-1]
    before = time.monotonic()
    result = bpy.ops.render.render(animation=True)
    assert 'FINISHED' in result and all(ready(f) for f in missing)
    message = f'{lo}-{hi} ({len(missing)} frames) {time.monotonic()-before:.2f} s'
    print(message,flush=True)
    with (folder/'times.txt').open('a') as log:
        print(message,file=log)
print(f'Finished in {time.monotonic()-start:.2f} s')
