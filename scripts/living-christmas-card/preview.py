"""Compress the first 20 seconds into a ten-second motion study."""
import bpy,sys
from pathlib import Path
out=Path(sys.argv[-1]).resolve()
assert out.suffix==".mp4" and not out.exists()
s=bpy.context.scene
s.frame_start,s.frame_end=1,120
s.render.frame_map_old,s.render.frame_map_new=4,1
s.render.resolution_percentage=40
s.render.fps=12
s.cycles.device="CPU"
s.cycles.samples=4
s.render.image_settings.media_type="VIDEO"
s.render.ffmpeg.format="MPEG4"
s.render.ffmpeg.codec="H264"
s.render.ffmpeg.constant_rate_factor="HIGH"
s.render.filepath=str(out)
bpy.ops.render.render(animation=True)
clip=bpy.data.movieclips.load(str(out))
assert clip.frame_duration==120 and tuple(clip.size)==(640,400) and clip.fps==12
print("PREVIEW_OK")
