"""Kontroller snøkulas kamerarunde, snøfall og eventuelt videofilen."""

import argparse
import sys
from pathlib import Path

import bpy


def kontroller(scene):
    flakes = scene.objects["Snødryss i glasskulen"]
    first = scene.frame_start
    length = scene.frame_end - first + 1
    if (length, scene.render.fps, scene.render.fps_base) != (192, 24, 1.0):
        raise ValueError("Forventet åtte sekunder ved 24 bilder per sekund.")

    def positions(frame):
        scene.frame_set(frame)
        depsgraph = bpy.context.evaluated_depsgraph_get()
        camera = scene.camera.evaluated_get(depsgraph)
        mesh = flakes.evaluated_get(depsgraph).data
        if len(mesh.vertices) != len(flakes.data.vertices):
            raise ValueError(f"Snønettet har endret topologi i bilde {frame}.")
        for vertex in mesh.vertices:
            x, y, z = vertex.co
            if x*x + y*y + (z - 2.78)**2 >= 2.29**2:
                raise ValueError(f"Et snøfnugg er utenfor glasset i bilde {frame}.")
        return camera.matrix_world.translation.copy(), mesh.vertices[0].co.copy()

    original_frame = scene.frame_current
    try:
        start = positions(first)
        if positions(first + 1)[1].z >= start[1].z:
            raise ValueError("Snøen skal falle mellom de første to bildene.")
        for quarter in (1, 2, 3):
            if (positions(first + quarter * length // 4)[0] - start[0]).length < 10:
                raise ValueError(f"Kameraet har ikke flyttet seg som forventet ved kvartal {quarter}.")
        end = positions(first + length)
        if any((a - b).length > 1e-4 for a, b in zip(start, end)):
            raise ValueError("Sløyfen møter ikke startbildet.")
    finally:
        scene.frame_set(original_frame)


def kontroller_video(path, scene):
    clip = bpy.data.movieclips.load(str(path.resolve()), check_existing=False)
    expected = (
        scene.render.resolution_x * 60 // 100,
        scene.render.resolution_y * 60 // 100,
    )
    if tuple(clip.size) != expected:
        raise ValueError(f"Forventet videooppløsning {expected}, fant {tuple(clip.size)}.")
    if clip.frame_duration != 192 or abs(clip.fps - 24) > .001:
        raise ValueError(f"Forventet 192 bilder ved 24 fps, fant {clip.frame_duration} ved {clip.fps:g}.")
    print(f"MP4 kontrollert. {clip.size[0]} × {clip.size[1]}, {clip.frame_duration} bilder, {clip.fps:g} fps.")


def render_vinkler(scene, folder):
    folder.mkdir(parents=True, exist_ok=True)
    scene.cycles.device = "CPU"
    scene.cycles.samples = 8
    scene.cycles.use_denoising = True
    scene.render.resolution_percentage = 32
    scene.render.image_settings.media_type = "IMAGE"
    scene.render.image_settings.file_format = "PNG"
    for frame in (49, 97, 145):
        scene.frame_set(frame)
        output = (folder / f"vinkel-{frame}.png").resolve()
        if output.exists():
            raise FileExistsError(output)
        scene.render.filepath = str(output)
        bpy.ops.render.render(write_still=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--video", type=Path)
    parser.add_argument("--vinkler", type=Path, help="Lagre tre kameravinkler som PNG i denne mappen.")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    scene = bpy.context.scene
    kontroller(scene)
    print("Kamerarunde, snøfall og sløyfe kontrollert.")
    if args.video:
        kontroller_video(args.video, scene)
    if args.vinkler:
        render_vinkler(scene, args.vinkler)


if __name__ == "__main__":
    main()
