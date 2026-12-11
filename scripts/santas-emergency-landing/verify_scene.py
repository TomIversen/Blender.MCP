"""Verify the sleigh release, planted Santa pose, and optional export."""

import argparse
import sys
from pathlib import Path

import bpy


def verify(scene, video):
    if (scene.frame_start,scene.frame_end,scene.render.fps,scene.render.fps_base)!=(1,144,24,1.0):
        raise ValueError("Expected six seconds at 24 fps.")
    sled=scene.objects["Sleigh • slide root"]
    santa=scene.objects["Santa • planted feet"]
    body=scene.objects["Santa • hip lean"]
    shovel=scene.objects["Shovel • held by Santa"]
    deer=scene.objects["Reindeer • perched on the gift"]
    gift=scene.objects["Reindeer's cushion gift"]
    if shovel.parent!=body or abs(deer.location.z-gift.location.z-.377)>.001:
        raise ValueError("The shovel or the seated reindeer is out of place.")
    frame_saved=scene.frame_current
    try:
        scene.frame_set(1)
        start=sled.location.copy()
        feet=santa.location.copy()
        resting=body.rotation_euler.x
        scene.frame_set(68)
        if (sled.location-start).length>.004 or body.rotation_euler.x<resting+.18:
            raise ValueError("Santa must lean before the sleigh slides.")
        scene.frame_set(109)
        movement=sled.location-start
        if not (1.0<movement.length<1.10 and movement.x>1 and movement.z<-.10):
            raise ValueError(f"Expected a downhill slide of about a meter, got {tuple(movement)}.")
        if (santa.location-feet).length>.004:
            raise ValueError("Santa's feet moved during the slide.")
        print(f"Verified Santa's lean, the seated reindeer, and a {movement.length:.2f} m downhill sleigh slide.")
    finally:
        scene.frame_set(frame_saved)
    if video is not None:
        clip=bpy.data.movieclips.load(str(video.resolve()),check_existing=False)
        if tuple(clip.size)!=(600,450) or clip.frame_duration!=144 or abs(clip.fps-24)>.001:
            raise ValueError(f"Unexpected MP4: {tuple(clip.size)}, {clip.frame_duration} frames, {clip.fps:g} fps.")
        print("MP4 verified. 600 × 450, 144 frames at 24 fps.")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--video",type=Path)
    args=parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    verify(bpy.context.scene,args.video)
