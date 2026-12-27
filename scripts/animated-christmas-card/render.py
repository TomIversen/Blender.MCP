"""Render one edition from a fresh load of the finished card."""
import bpy,sys,math,time
from pathlib import Path
args=sys.argv[sys.argv.index("--")+1:]
base=Path(args[0]).resolve()
mode=args[1]
s=bpy.context.scene
r=s.render
r.use_persistent_data=True
r.fps=24
s.eevee.taa_render_samples=6
def render(path,film=False):
    assert not path.exists(),path
    r.filepath=str(path)
    start=time.perf_counter()
    bpy.ops.render.render(animation=film,write_still=not film)
    assert path.is_file()
    print("MEASURED",path.name,round(time.perf_counter()-start,2),flush=True)
loop_mode=mode in ("loop","loop-frames","portrait-loop","portrait-loop-frames")
if mode in ("film","portrait") or loop_mode:
    r.image_settings.media_type="VIDEO"
    r.ffmpeg.format="MPEG4"
    r.ffmpeg.codec="H264"
    r.ffmpeg.constant_rate_factor="HIGH"
    if mode.startswith("portrait"):
        r.resolution_x,r.resolution_y=720,1280
        s.objects["Room"].scale.z=4
        s.camera.data.lens=28
        s.eevee.taa_render_samples=4
    if loop_mode:
        # The 96-frame cycles continue from the last film frame on wrap.
        end=s.frame_end
        s.frame_set(end)
        final_pose=s.camera.matrix_world.copy()
        camera=bpy.data.objects.new("Film end",s.camera.data.copy())
        camera.data.animation_data_clear()
        s.collection.objects.link(camera)
        camera.matrix_world=final_pose
        s.camera=camera
        for ob in list(s.objects):
            if ob.type!="CAMERA" and ob.animation_data and not ob.name.startswith(("Snowfall","Skater","Steam","Flame","Ember")):
                ob.animation_data_clear()
        s.frame_start=end-95
        print("Loop locked to film camera",camera.name,end,final_pose,flush=True)
    if mode.endswith("-frames"):
        base.mkdir(parents=True,exist_ok=True)
        r.image_settings.media_type="IMAGE"
        r.image_settings.file_format="PNG"
        r.image_settings.color_mode="RGB"
        r.image_settings.color_depth="8"
        r.image_settings.compression=15
        r.filepath=str(base/"loop-####")
        r.use_overwrite=False
        r.use_placeholder=False
        start=time.perf_counter()
        bpy.ops.render.render(animation=True)
        print("MEASURED loop frames",round(time.perf_counter()-start,2),flush=True)
    else:
        render(base.with_name(base.name+("" if mode=="film" else "-"+mode)+".mp4"),True)
else:
    r.image_settings.media_type="IMAGE"
    r.image_settings.file_format="PNG"
    for i in range(1,13):
        if mode=="hero" and i!=1:
            continue
        cam=next(o for o in s.objects if o.type=="CAMERA" and o.name.startswith(f"{i:02} "))
        s.camera=cam
        s.frame_set(697 if i==1 else cam["still"])
        r.resolution_x,r.resolution_y=(3840,2160) if i==1 else (1920,1080)
        s.eevee.taa_render_samples=16
        if mode=="proof":
            r.resolution_x,r.resolution_y=480,270
            s.eevee.taa_render_samples=3
        render(base.with_name(base.name+("" if i==1 else f"-{i:02}")+".png"))

