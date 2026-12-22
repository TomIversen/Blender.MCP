"""Render the 4K still and restartable Full HD sequence from the delivery project."""
from pathlib import Path
import sys
import time
import struct
import hashlib
import bpy

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from render_scene import configure_device

s = bpy.context.scene
r = s.render
assert bpy.app.version[:3]==(5,2,6) and s.get('delivery_phase')=='8.7'
assert (s.frame_start,s.frame_end,r.fps,r.fps_base,s.frame_current)==(1,1080,24,1,577)
assert not s.cycles.use_denoising and not s.cycles.use_animated_seed
assert all(node.type!='DENOISE' for node in s.compositing_node_group.nodes)
assert (r.resolution_x,r.resolution_y,r.resolution_percentage)==(3840,2160,100)
project = Path(bpy.data.filepath)
out = Path(__file__).resolve().parents[2]/'renders'/project.parent.name/'phase-8.7'
folder = out/'frames'
folder.mkdir(parents=True,exist_ok=True)
identity = hashlib.sha256(project.read_bytes()).hexdigest()
stamp = out/'project.sha256'
if not stamp.exists():
    stamp.write_text(identity)
assert stamp.read_text()==identity, 'Archive the previous run before switching projects.'
configure_device(s,'CUDA')
r.use_persistent_data = True
r.use_overwrite = False
r.image_settings.media_type = 'IMAGE'
r.image_settings.file_format = 'PNG'
r.image_settings.color_mode = 'RGB'
r.image_settings.color_depth = '8'
r.image_settings.compression = 15
r.filepath = str(folder/'train-')


def complete(file,width,height):
    if not file.exists():
        return False
    with file.open('rb') as stream:
        stream.seek(16)
        assert stream.read(8)==struct.pack('>II',width,height),file
        stream.seek(-12,2)
        assert stream.read(8)==b'\0\0\0\0IEND',file
    return True


def log(name,start):
    message = f'{name} {time.monotonic()-start:.2f} s'
    print(message,flush=True)
    with (out/'times.txt').open('a') as file:
        print(message,file=file)


args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if not args or args==['still']:
    still = project.with_suffix('.png')
    if not complete(still,3840,2160):
        start = time.monotonic()
        r.filepath = str(still)
        bpy.ops.render.render(write_still=True)
        assert complete(still,3840,2160)
        log('4K still',start)
if args!=['still']:
    r.resolution_percentage = 50
    r.filepath = str(folder/'train-')
    def ready(f):
        return complete(folder/f'train-{f:04}.png',1920,1080)
    ranges = [(1,144),(145,288),(289,480),(481,672),(673,816),(817,960),(961,1080)]
    if args:
        lo,hi = int(args[0]),int(args[-1])
        assert 1<=lo<=hi<=1080
        ranges = [(lo,hi)]
    for lo,hi in ranges:
        missing = [f for f in range(lo,hi+1) if not ready(f)]
        if not missing:
            continue
        s.frame_start,s.frame_end = missing[0],missing[-1]
        start = time.monotonic()
        result = bpy.ops.render.render(animation=True)
        assert 'FINISHED' in result and all(ready(f) for f in missing)
        log(f'{lo}-{hi} ({len(missing)} frames)',start)
