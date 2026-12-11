"""Check that a winter scene and its rendered files agree with the Blender timeline."""

import argparse
import sys
from pathlib import Path

import bpy


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("still", type=Path)
    parser.add_argument("video", type=Path, nargs="?")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])

    scene = bpy.context.scene
    render = scene.render
    dimensions = (render.resolution_x, render.resolution_y)
    frame_count = scene.frame_end - scene.frame_start + 1
    require(scene.camera is not None, "The active scene has no render camera.")
    require(scene.frame_start <= scene.frame_current <= scene.frame_end,
            "The saved still frame falls outside the scene timeline.")
    still = bpy.data.images.load(str(args.still.resolve()))
    require(tuple(still.size) == dimensions, "The PNG does not match the project resolution.")

    if args.video:
        require(frame_count > 1, "The project has no animation range.")
        require(any(action.slots for action in bpy.data.actions), "The project has no animation channels.")
        video = bpy.data.movieclips.load(str(args.video.resolve()))
        require(video.frame_duration == frame_count, "The MP4 frame count differs from the project.")
        require(tuple(video.size) == tuple(dimension // 2 for dimension in dimensions),
                "The MP4 resolution does not match the shared renderer settings.")
        require(abs(video.fps - render.fps / render.fps_base) < .01, "The MP4 frame rate differs from the project.")

    print(f"Verified {scene.name}: {dimensions[0]} × {dimensions[1]}, {frame_count} timeline frames")


if __name__ == "__main__":
    main()
