"""Render the coffee and garden focus views."""

import argparse
import sys
from pathlib import Path

import bpy


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder",type=Path)
    args=parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    folder=args.folder.resolve()
    folder.mkdir(parents=True,exist_ok=True)
    scene=bpy.context.scene
    for name,frame in (("winter-kitchen-window",1),("winter-kitchen-window-garden",48)):
        output=folder/(name+".png")
        if output.exists():
            raise FileExistsError(output)
        scene.frame_set(frame)
        scene.render.filepath=str(output)
        bpy.ops.render.render(write_still=True)
