"""Verify the dolly move, the footprint trail, and the optional MP4."""
import sys
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector


def verify(scene, video=None):
    if (scene.frame_start,scene.frame_end,scene.render.fps,scene.render.fps_base)!=(1,120,24,1.0):
        raise ValueError("Expected a five-second timeline at 24 fps.")
    terrain=scene.objects["Street • sculpted boot impressions"]
    pressure=terrain.data.attributes["footprint_pressure"]
    if pressure.domain!="POINT" or sum(p.value>.3 for p in pressure.data)<100:
        raise ValueError("The boot trail is missing.")
    mitten=scene.objects["Red mitten • placement"]
    target=mitten.matrix_world.translation+Vector((0,0,.07))
    camera=scene.camera
    original=scene.frame_current
    try:
        scene.frame_set(1)
        distance=(target-camera.location).length
        initial_focus=camera.data.dof.focus_distance
        for frame in (1,32,75,103,120):
            scene.frame_set(frame)
            p=world_to_camera_view(scene,camera,target)
            if not (0<p.x<1 and 0<p.y<1 and p.z>0):
                raise ValueError(f"The mitten goes out of shot at frame {frame}.")
        p=world_to_camera_view(scene,camera,target)
        if distance-(target-camera.location).length<3.6 or initial_focus-camera.data.dof.focus_distance<3.6:
            raise ValueError("The camera does not follow the trail to the mitten.")
        if abs(p.x-.5)>.05 or abs(p.y-.5)>.05:
            raise ValueError("The mitten does not sit near the center of the final frame.")
        print("Verified the boot impressions, camera travel, and final mitten framing.")
    finally:
        scene.frame_set(original)
    if video:
        clip=bpy.data.movieclips.load(str(Path(video).resolve()),check_existing=False)
        if tuple(clip.size)!=(600,480) or clip.frame_duration!=120 or abs(clip.fps-24)>.001:
            raise ValueError("Unexpected MP4 dimensions or timing.")
        print("Verified MP4: 600 × 480, 120 frames at 24 fps.")


if __name__=="__main__":
    args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    verify(bpy.context.scene,args[0] if args else None)
