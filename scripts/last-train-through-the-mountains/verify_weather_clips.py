"""Compare decoded review clips with PNGs from the same saved project."""
from pathlib import Path
import bpy
import numpy as np

root = Path(__file__).resolve().parents[2]
scene = Path(__file__).parent.name
review = root/'renders'/scene/'phase-8.4'
source = root/'scenes'/scene/'weather-review'


def pixels(path):
    image = bpy.data.images.load(str(path))
    try:
        assert tuple(image.size)==(576,324)
        image.colorspace_settings.name = 'Non-Color'
        data = np.empty(576*324*4,dtype=np.float32)
        image.pixels.foreach_get(data)
        return data.reshape(324,576,4)[::-1,:,:3]*255
    finally:
        bpy.data.images.remove(image)


for name,start,end in [('bridge',565,600),('portal',289,312)]:
    clip = bpy.data.movieclips.load(str(review/(name+'.mp4')))
    assert clip.frame_duration==end-start+1 and abs(clip.fps-24)<.001
    assert tuple(clip.size)==(576,324)
    deltas,changes,falls = [],[],[]
    previous = None
    for f in range(start,end+1):
        decoded = pixels(review/f'{name}-{f:04}.png')
        original = pixels(source/f'weather-{f:04}.png')
        deltas.append(np.abs(original-decoded).mean())
        if previous is not None:
            delta = np.abs(decoded-previous)
            changes.append(delta.mean())
            if name=='bridge':
                falls.append(delta[47:133,432:457].mean())
        previous = decoded
    print(name,'mean RGB error %.3f, peak frame mean %.3f, adjacent RGB deltas %.3f to %.3f'%
          (np.mean(deltas),max(deltas),min(changes),max(changes)))
    assert max(deltas)<10 and min(changes)>0
    if falls:
        print('Upper falls mean absolute frame difference %.3f'%np.mean(falls))
        assert min(falls)>0
