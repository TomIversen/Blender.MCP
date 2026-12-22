"""Compare all decoded phase 8.6 frames against their numbered Cycles sources."""
from pathlib import Path
import bpy
import numpy as np

folder = Path(__file__).resolve().parents[2]/'renders'/Path(__file__).parent.name/'phase-8.6'
movie = bpy.data.movieclips.load(str(folder/'preview.mp4'))
assert movie.frame_duration==1080 and abs(movie.fps-24)<.001
assert tuple(movie.size)==(512,288)
starts = (1,145,289,481,673,817,961)


def pixels(path):
    im = bpy.data.images.load(str(path))
    try:
        assert tuple(im.size)==(512,288),path
        im.colorspace_settings.name = 'Non-Color'
        samples = np.empty(512*288*4,dtype=np.float32)
        im.pixels.foreach_get(samples)
        return samples.reshape(288,512,4)[:,:,:3]*255
    finally:
        bpy.data.images.remove(im)


errors,steps,brightness = [],[],[]
for f in range(1,1081):
    name = f'train-{f:04}.png'
    source = pixels(folder/'frames'/name)
    current = pixels(folder/'decoded'/name)
    error = float(np.mean(np.abs(current-source)))
    assert error<10,(f,error)
    errors.append(error)
    brightness.append(float(current.mean()))
    assert current.std()>2,(f,'flat frame')
    if f>1:
        steps.append(float(np.mean(np.abs(current-previous))))
    previous = current

print('Preview verified: 1080 frames, 512 x 288 at 24 fps.')
print('Average / peak frame / frame 577 RGB error (0-255): %.3f / %.3f / %.3f'%
      (np.mean(errors),max(errors),errors[576]))
for lo,hi in zip(starts,starts[1:]+(1081,)):
    changes = np.array(steps[lo-1:hi-2])
    print('Frames %d-%d: max RGB change %.2f at %d, largest mean brightness step %.2f, exact repeats %d'%
          (lo,hi-1,changes.max(),lo+1+changes.argmax(),max(abs(np.diff(brightness[lo-1:hi-1]))),
           np.count_nonzero(changes==0)))
print('RGB change across cuts:',[(f,round(steps[f-2],2)) for f in starts[1:]])
