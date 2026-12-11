"""Verify the two neon circuits and optional MP4 for the logo sign."""

import argparse
import sys
from pathlib import Path

import bpy


def verify(scene, video=None):
    if (scene.frame_start, scene.frame_end, scene.render.fps, scene.render.fps_base) != (1, 96, 24, 1.0):
        raise ValueError("Expected a four-second animation at 24 fps.")
    materials = {slot.material for obj in scene.objects for slot in obj.material_slots if slot.material}
    blue = next(mat for mat in materials if mat.name.startswith("Cyan neon circuit"))
    amber = next(mat for mat in materials if mat.name.startswith("Amber neon circuit"))

    def strengths(frame):
        scene.frame_set(frame)
        shaders = [next(node for node in mat.node_tree.nodes if node.type == "BSDF_PRINCIPLED") for mat in (blue, amber)]
        return tuple(shader.inputs["Emission Strength"].default_value for shader in shaders)

    saved_frame = scene.frame_current
    try:
        dark = strengths(1)
        first = strengths(31)
        full = strengths(72)
        if max(dark) >= .1:
            raise ValueError("Both neon circuits should start dim.")
        if not (first[0] > 4 and first[1] < .1):
            raise ValueError("The cyan circuit should light up before the amber circuit.")
        if not (full[0] > 5 and full[1] > 6):
            raise ValueError("Both circuits should reach full power.")
        print(f"Neon sequence verified. Emission strengths: {dark}, {first}, {full}")
    finally:
        scene.frame_set(saved_frame)

    if video is not None:
        clip = bpy.data.movieclips.load(str(video.resolve()), check_existing=False)
        if tuple(clip.size) != (600, 400) or clip.frame_duration != 96 or abs(clip.fps - 24) > .001:
            raise ValueError(f"Unexpected MP4: {tuple(clip.size)}, {clip.frame_duration} frames, {clip.fps:g} fps.")
        print("MP4 verified. 600 × 400, 96 frames, 24 fps.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--video", type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    verify(bpy.context.scene, args.video)


if __name__ == "__main__":
    main()

