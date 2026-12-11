"""Verify the wind, envelope delivery, ski tracks, and optional MP4."""
import sys
from pathlib import Path

import bpy


def verify(scene, video):
    if (scene.frame_start,scene.frame_end,scene.render.fps)!=(1,132,24):
        raise ValueError("Expected 132 frames at 24 fps.")
    letter=scene.objects["Envelope • wind and delivery"]
    hand=scene.objects["Gnome • reaching mitten"]
    snow=scene.objects["Terrain • two ski tracks through snow"]
    drift=snow.data.shape_keys.key_blocks["Wind fills the ski grooves"]
    wind=scene.objects["Wind • snow band 1"]
    saved=scene.frame_current
    try:
        scene.frame_set(1)
        start=letter.location.copy()
        wind_start=wind.location.x
        if drift.value>.01:
            raise ValueError("The ski tracks should be open at the beginning.")
        scene.frame_set(42)
        if letter.location.x>start.x-.52 or letter.location.z<start.z+.33:
            raise ValueError("The gust should lift and carry the envelope away.")
        scene.frame_set(52)
        if (letter.location-hand.location).length>.17:
            raise ValueError("The gnome's mitten should meet the envelope.")
        scene.frame_set(105)
        if abs(letter.location.x-.96)>.02 or letter.location.y<.24 or drift.value<.9:
            raise ValueError("The envelope should reach the box after the tracks fill.")
        scene.frame_set(132)
        if wind.location.x>wind_start-1 or drift.value<.99:
            raise ValueError("The wind and ski-track animation did not complete.")
        print("Verified the gust, catch, mailbox delivery, and ski-track fade.")
    finally:
        scene.frame_set(saved)
    if video:
        clip=bpy.data.movieclips.load(str(Path(video).resolve()),check_existing=False)
        if tuple(clip.size)!=(600,450) or clip.frame_duration!=132 or abs(clip.fps-24)>.001:
            raise ValueError("Unexpected MP4 dimensions or timing.")
        print("Verified MP4: 600 × 450, 132 frames at 24 fps.")


if __name__=="__main__":
    args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    verify(bpy.context.scene,args[0] if args else None)
