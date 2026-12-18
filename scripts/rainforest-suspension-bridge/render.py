"""Render from the saved project using CUDA."""
import bpy, sys
from pathlib import Path
s=bpy.context.scene
p=bpy.context.preferences.addons['cycles'].preferences
p.compute_device_type='CUDA'
p.refresh_devices()
for d in p.devices: d.use=d.type=='CUDA'
s.cycles.device='GPU'
r=s.render
args=sys.argv[sys.argv.index('--')+1:]
path=Path(args[0]).resolve()
if path.exists(): raise FileExistsError(path)
if path.suffix=='.mp4':
    r.image_settings.media_type='VIDEO'
    r.ffmpeg.format='MPEG4'
    r.ffmpeg.codec='H264'
    r.ffmpeg.constant_rate_factor='PERC_LOSSLESS'
    r.filepath=str(path)
    r.use_file_extension=False
    def report(scene,*args):
        print('Rendered',scene.frame_current,flush=True)
    bpy.app.handlers.render_write.append(report)
    bpy.ops.render.render(animation=True)
else:
    r.image_settings.file_format='PNG'
    r.image_settings.color_mode='RGB'
    r.resolution_percentage=int(args[1]) if len(args)>1 else 100
    for f in (args[2:] or ['289']):
        s.frame_set(int(f))
        r.filepath=str(path.with_stem(path.stem+f) if len(args)>2 else path)
        bpy.ops.render.render(write_still=True)

