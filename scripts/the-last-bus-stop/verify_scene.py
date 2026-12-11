"""Verify the bus approach, moving headlights, and rendered MP4."""
import sys
from pathlib import Path

import bpy


def verify(scene, video):
    if (scene.frame_start, scene.frame_end, scene.render.fps) != (1, 96, 24):
        raise ValueError("Expected 96 frames at 24 fps.")
    bus = scene.objects["Bus • approach root"]
    beams = [child for child in bus.children if child.type == "LIGHT"]
    saved_frame = scene.frame_current
    try:
        scene.frame_set(1)
        start = bus.location.x
        if len(beams) != 2 or any(beam.data.energy != 0 for beam in beams):
            raise ValueError("Expected two headlights that start off.")
        scene.frame_set(33)
        if bus.location.x <= start or any(beam.data.energy < 300 for beam in beams):
            raise ValueError("The bus or headlights do not animate during the approach.")
        scene.frame_set(86)
        stop = bus.location.x
        scene.frame_set(96)
        if stop - start < 6 or abs(bus.location.x - stop) > .001:
            raise ValueError("The bus does not pull up and come to a stop.")
        print("Verified the bus approach, headlights, and stop.")
    finally:
        scene.frame_set(saved_frame)
    if video:
        clip = bpy.data.movieclips.load(str(Path(video).resolve()), check_existing=False)
        if tuple(clip.size) != (600, 450) or clip.frame_duration != 96 or abs(clip.fps - 24) > .001:
            raise ValueError("Unexpected MP4 dimensions or timing.")
        print("Verified the MP4: 600 × 450, 96 frames at 24 fps.")


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    verify(bpy.context.scene, args[0] if args else None)
