"""Render one of the reading room's three camera views."""

import argparse
import sys
from pathlib import Path

import bpy


VIEWS = {"cutaway": "Cutaway camera", "interior": "Interior camera", "desk": "Desk camera"}


def render_view(scene, view, output):
    output = output.resolve()
    if output.suffix.lower() != ".png":
        raise ValueError("Choose an output path ending in .png.")
    if output.exists():
        raise FileExistsError(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    scene.camera = scene.objects[VIEWS[view]]
    scene.render.filepath = str(output)
    if view != "cutaway":
        scene.render.resolution_y = 840
    result = bpy.ops.render.render(write_still=True)
    if "FINISHED" not in result or not output.is_file():
        raise RuntimeError("Blender did not save the camera view.")
    print(f"Saved {view} view: {output}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    parser.add_argument("--view",choices=VIEWS,default="cutaway")
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    render_view(bpy.context.scene,args.view,args.output)


if __name__=="__main__":
    main()
