"""Check the star placement, timed lights and optional MP4 export."""
import sys
from pathlib import Path

import bpy


def verify(scene, video):
    if (scene.frame_start,scene.frame_end,scene.render.fps)!=(1,120,24):
        raise ValueError("Expected five seconds at 24 fps.")
    star=scene.objects["Star • placement pivot"]
    material=bpy.data.materials["Star • amber center"]
    shader=next(n for n in material.node_tree.nodes if n.type=="BSDF_PRINCIPLED")
    lamps=[ob for ob in scene.objects if ob.name.startswith("Tree lights • reflected pool")]
    if len(lamps)!=4:
        raise ValueError("The reflected tree lights are missing.")
    saved=scene.frame_current
    try:
        scene.frame_set(1)
        initial=star.location.copy()
        if shader.inputs["Emission Strength"].default_value!=0 or any(ob.data.energy!=0 for ob in lamps):
            raise ValueError("The tree should start dark.")
        scene.frame_set(62)
        planted=star.location.copy()
        if (planted-initial).length<.45 or any(ob.data.energy!=0 for ob in lamps):
            raise ValueError("The star should be placed before the lights come on.")
        scene.frame_set(89)
        if (star.location-planted).length>.01 or shader.inputs["Emission Strength"].default_value<5 or min(ob.data.energy for ob in lamps)<8:
            raise ValueError("The tree should be fully lit with the star in place.")
        print("Verified star placement, delayed ignition, and light spill.")
    finally:
        scene.frame_set(saved)
    if video:
        clip=bpy.data.movieclips.load(str(Path(video).resolve()),check_existing=False)
        if tuple(clip.size)!=(600,500) or clip.frame_duration!=120 or abs(clip.fps-24)>.001:
            raise ValueError("Unexpected MP4 dimensions or timing.")
        print("Verified MP4: 600 × 500, 120 frames at 24 fps.")


if __name__=="__main__":
    args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    verify(bpy.context.scene,args[0] if args else None)
