"""Verify that the room and SVG sketch match the shared layout."""

import argparse
import json
import math
import runpy
import sys
from pathlib import Path

import bpy
from mathutils import Vector


HERE = Path(__file__).resolve().parent


def verify(scene, sketch):
    plan = json.loads((HERE/"layout.json").read_text(encoding="utf-8-sig"))
    room = plan["room"]
    furniture = plan["furniture"]

    def bounds(obj,axis):
        values = [(obj.matrix_world @ Vector(corner))[axis] for corner in obj.bound_box]
        return min(values),max(values)

    def check(actual,expected,label,tolerance=.003):
        if not math.isclose(actual,expected,abs_tol=tolerance):
            raise ValueError(f"{label}: expected {expected:.3f}, got {actual:.3f}.")

    boards = [obj for obj in scene.objects if obj.name.startswith("Smoked oak floorboard")]
    if not boards:
        raise ValueError("The floorboards are missing.")
    for axis,size in ((0,room["width"]),(1,room["depth"])):
        extent = [bounds(obj,axis) for obj in boards]
        check(max(high for _,high in extent)-min(low for low,_ in extent),size,"Floor span",.035)

    win = plan["window"]
    check(bounds(scene.objects["Back wall • left of window"],0)[1],win["start"],"Window opening start")
    check(bounds(scene.objects["Back wall • right of window"],0)[0],win["end"],"Window opening end")
    check(bounds(scene.objects["Back wall • below window"],2)[1],win["sill"],"Window sill")
    check(bounds(scene.objects["Back wall • window header"],2)[0],win["head"],"Window header")

    door = plan["door"]
    check(bounds(scene.objects["Right wall • entrance return"],1)[1],door["start"],"Door opening start")
    check(bounds(scene.objects["Right wall • shelving side"],1)[0],door["end"],"Door opening end")
    check(bounds(scene.objects["Right wall • door header"],2)[0],door["height"],"Door opening height")
    check(scene.objects["Door • open leaf pivot"].rotation_euler.z,math.radians(door["open_degrees"]),"Door swing")

    for name,key in (
        ("Sofa • upholstered frame","sofa"),("Living rug • flax ground","rug"),
        ("Coffee table • rounded walnut top","coffee_table"),
        ("Writing desk • oak top","desk"),("Side table • round oak top","side_table"),
        ("Plant • ribbed terracotta pot","plant"),
    ):
        anchor=scene.objects[name].location
        for axis in (0,1):
            check(anchor[axis],furniture[key]["center"][axis],name)
    cameras={obj.name for obj in scene.objects if obj.type=="CAMERA"}
    if cameras!={"Cutaway camera","Interior camera","Desk camera"}:
        raise ValueError(f"Unexpected camera views: {cameras}")

    if sketch is not None:
        draw=runpy.run_path(str(HERE/"draw_floor_plan.py"))["draw_plan"]
        if sketch.read_text(encoding="utf-8-sig")!=draw(plan):
            raise ValueError("The SVG sketch is out of date with layout.json.")
    print(f"Verified {room['width']:.2f} × {room['depth']:.2f} m room, openings, furniture anchors, and three camera views.")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sketch",type=Path)
    args=parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    verify(bpy.context.scene,args.sketch)
