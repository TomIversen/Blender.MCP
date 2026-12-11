"""Verify the cat's route, the gnome's glance, and the optional MP4."""
import sys
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector


def verify(scene,video):
    if (scene.frame_start,scene.frame_end,scene.render.fps)!=(1,144,24):
        raise ValueError("Expected six seconds at 24 fps.")
    cat=scene.objects["Cat • root follows the steps"]
    head=scene.objects["Gnome • looks into the barn"]
    tracks=scene.objects["Cat trail • pressed paw prints"].data.attributes["paw_pressure"]
    if sum(point.value>.15 for point in tracks.data)<30:
        raise ValueError("The trail of paw prints is missing.")
    saved=scene.frame_current
    try:
        scene.frame_set(1)
        initial=cat.location.copy()
        if initial.z>.055 or head.rotation_euler.z>.12:
            raise ValueError("The cat should start on the snow as the gnome faces forward.")
        for frame,height in ((77,.259),(99,.472),(118,.682)):
            scene.frame_set(frame)
            if abs(cat.location.z-height)>.009 or head.rotation_euler.z<.56:
                raise ValueError(f"The cat should climb while the gnome looks away at frame {frame}.")
            target=world_to_camera_view(scene,scene.camera,cat.location+Vector((0,0,.25)))
            if not (0<target.x<1 and 0<target.y<1 and target.z>0):
                raise ValueError(f"The cat is out of frame at {frame}.")
        scene.frame_set(144)
        if cat.location.y-initial.y<1.8 or cat.location.z<.67:
            raise ValueError("The cat should finish on the top step.")
        print("Verified the paw trail, the gnome's glance, and all three steps.")
    finally:
        scene.frame_set(saved)
    if video:
        clip=bpy.data.movieclips.load(str(Path(video).resolve()),check_existing=False)
        if tuple(clip.size)!=(600,450) or clip.frame_duration!=144 or abs(clip.fps-24)>.001:
            raise ValueError("Unexpected MP4 dimensions or timing.")
        print("Verified MP4: 600 × 450, 144 frames at 24 fps.")


if __name__=="__main__":
    args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    verify(bpy.context.scene,args[0] if args else None)
