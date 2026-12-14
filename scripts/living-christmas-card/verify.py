"""Inspect the timeline, all camera exports and encoded movies."""
import bpy, sys
from pathlib import Path

base=Path(sys.argv[-1]).resolve()
s=bpy.context.scene
assert s.frame_end==720 and s.render.fps==24
assert len([o for o in s.objects if o.type=="CAMERA"])==13
for i in range(1,13):
    image=base.with_name(base.name+("" if i==1 else f"-{i:02}")+".png")
    still=bpy.data.images.load(str(image))
    assert tuple(still.size)==((3840,2160) if i==1 else (1920,1080))
    bpy.data.images.remove(still)
for suffix,frames,dims in [("",720,(1920,1080)),("-loop",96,(1280,720)),("-portrait",720,(720,1280))]:
    clip=bpy.data.movieclips.load(str(base)+suffix+".mp4")
    assert tuple(clip.size)==dims and clip.frame_duration==frames and abs(clip.fps-24)<.001
    print("Verified",clip.name,dims,frames,clip.fps)
print("All 12 views verified")

