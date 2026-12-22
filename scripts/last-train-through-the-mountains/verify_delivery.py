"""Check still/video alignment after encoding the final H.264 film."""
from pathlib import Path
import hashlib
import bpy
import numpy as np

s = bpy.context.scene
project = Path(bpy.data.filepath)
folder = project.parents[2]/'renders'/project.parent.name/'phase-8.7'
assert hashlib.sha256(project.read_bytes()).hexdigest()==(folder/'project.sha256').read_text()
assert not s.cycles.use_denoising and s.frame_current==577
assert not any(n.type=='DENOISE' for n in s.compositing_node_group.nodes)


def rgb(path):
    im = bpy.data.images.load(str(path))
    try:
        im.colorspace_settings.name = 'Non-Color'
        data = np.empty(len(im.pixels),np.float32)
        im.pixels.foreach_get(data)
        return data.reshape(im.size[1],im.size[0],4)[:,:,:3]*255
    finally:
        bpy.data.images.remove(im)


for i,f in enumerate((1,80,144,145,260,288,289,355,480,481,577,672,673,798,816,817,875,960,961,1015,1056,1080),1):
    frame = rgb(folder/'review'/f'frame-{i:03}.png')
    source = rgb(folder/'frames'/f'train-{f:04}.png')
    error = np.abs(frame-source).mean()
    print('Frame %d RGB error %.3f'%(f,error))
    assert frame.shape==source.shape==(1080,1920,3) and error<12 and frame.std()>2
    if f==577:
        full = rgb(project.with_suffix('.png'))
        small = full.reshape(1080,2,1920,2,3).mean(axis=(1,3))
        delta = np.abs(frame-small).mean()
        print('Still vs H.264 frame 577 mean RGB error %.3f'%delta)
        assert delta<20
