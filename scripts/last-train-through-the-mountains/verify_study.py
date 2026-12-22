"""Check playback metadata and compare the decoded opening frame with the 4K still."""
from pathlib import Path
import bpy
import numpy as np

project = Path(bpy.data.filepath)
movie = bpy.data.movieclips.load(str(project.with_suffix('.mp4')))
assert movie.frame_duration == 120 and abs(movie.fps-24)<.001
assert tuple(movie.size) == (640,360)
assert bpy.context.scene.frame_current == 1

def pixels(path):
    image = bpy.data.images.load(str(path))
    image.colorspace_settings.name = 'Non-Color'
    data = np.empty(len(image.pixels),dtype=np.float32)
    image.pixels.foreach_get(data)
    width,height = image.size
    return data.reshape(height,width,4)[:,:,:3]

still = pixels(project.with_suffix('.png'))
review = project.parents[2]/'renders'/project.parent.name/project.stem
decoded = pixels(review/'review-001.png')
small = still.reshape(360,6,640,6,3).mean(axis=(1,3))
delta = np.abs(small-decoded)
print('Study: 640 x 360, 120 frames at 24 fps. Frame 1 mean absolute RGB difference:',float(delta.mean()*255))
assert delta.mean()<.065, 'The opening shot and the saved still disagree'
