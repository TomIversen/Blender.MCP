"""Verify the camera orbit, snowfall, and optional video for the snow globe."""

import argparse
import sys
from pathlib import Path

import bpy


def verify_scene(scene):
    flakes = scene.objects["Snødryss i glasskulen"]
    first = scene.frame_start
    length = scene.frame_end - first + 1
    if (length, scene.render.fps, scene.render.fps_base) != (192, 24, 1.0):
        raise ValueError("Expected eight seconds at 24 frames per second.")

    def positions(frame):
        scene.frame_set(frame)
        depsgraph = bpy.context.evaluated_depsgraph_get()
        camera = scene.camera.evaluated_get(depsgraph)
        mesh = flakes.evaluated_get(depsgraph).data
        if len(mesh.vertices) != len(flakes.data.vertices):
            raise ValueError(f"The snow mesh topology changed at frame {frame}.")
        for vertex in mesh.vertices:
            x, y, z = vertex.co
            if x*x + y*y + (z - 2.78)**2 >= 2.29**2:
                raise ValueError(f"A snowflake is outside the glass at frame {frame}.")
        return camera.matrix_world.translation.copy(), mesh.vertices[0].co.copy()

    original_frame = scene.frame_current
    try:
        start = positions(first)
        if positions(first + 1)[1].z >= start[1].z:
            raise ValueError("The snow should fall between the first two frames.")
        for quarter in (1, 2, 3):
            if (positions(first + quarter * length // 4)[0] - start[0]).length < 10:
                raise ValueError(f"The camera did not move as expected at quarter {quarter}.")
        end = positions(first + length)
        if any((a - b).length > 1e-4 for a, b in zip(start, end)):
            raise ValueError("The loop does not return to its starting pose.")
    finally:
        scene.frame_set(original_frame)


def verify_video(path, scene):
    clip = bpy.data.movieclips.load(str(path.resolve()), check_existing=False)
    expected = (
        scene.render.resolution_x * 60 // 100,
        scene.render.resolution_y * 60 // 100,
    )
    if tuple(clip.size) != expected:
        raise ValueError(f"Expected video dimensions {expected}; got {tuple(clip.size)}.")
    if clip.frame_duration != 192 or abs(clip.fps - 24) > .001:
        raise ValueError(f"Expected 192 frames at 24 fps; got {clip.frame_duration} at {clip.fps:g} fps.")
    print(f"MP4 verified. {clip.size[0]} × {clip.size[1]}, {clip.frame_duration} frames, {clip.fps:g} fps.")


def render_angles(scene, folder):
    folder.mkdir(parents=True, exist_ok=True)
    scene.cycles.device = "CPU"
    scene.cycles.samples = 8
    scene.cycles.use_denoising = True
    scene.render.resolution_percentage = 32
    scene.render.image_settings.media_type = "IMAGE"
    scene.render.image_settings.file_format = "PNG"
    for frame in (49, 97, 145):
        scene.frame_set(frame)
        output = (folder / f"angle-{frame}.png").resolve()
        if output.exists():
            raise FileExistsError(output)
        scene.render.filepath = str(output)
        bpy.ops.render.render(write_still=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--video", type=Path)
    parser.add_argument("--angles", "--vinkler", type=Path, help="Save three camera angles as PNG files in this folder.")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    scene = bpy.context.scene
    verify_scene(scene)
    print("Camera orbit, snowfall, and loop verified.")
    if args.video:
        verify_video(args.video, scene)
    if args.angles:
        render_angles(scene, args.angles)


if __name__ == "__main__":
    main()
