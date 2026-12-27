"""Build the card in its own scene through Blender MCP."""
import ast
import asyncio
import re
import os
from pathlib import Path
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

PROMPT = "fortsett med resten av scenen"
if "--fix-cover" in sys.argv:
    PROMPT = "jeg så litt nærmere på levende julekort, og ser at mellom 8-9 sekunder ut i filmen klipper fjelltoppene gjennom kortet. Det kunne vært fikset på"


def model():
    base=Path(__file__).resolve().parent
    stage=(base.parent/"scene_tools.py").read_text(encoding="utf8")
    card=(base/"build_scene.py").read_text(encoding="utf8")
    parts=["""import bpy, math, bmesh
from math import pi,cos,sin
from mathutils import Vector, Matrix
from random import Random
assert bpy.app.version[:3]==(5,3,1)
assert bpy.context.mode=="OBJECT"
assert "Animated Christmas Card" not in bpy.data.scenes
scene=bpy.data.scenes.new("Animated Christmas Card")
current=[None]"""]
    for item in ast.parse(stage).body:
        if isinstance(item,ast.FunctionDef) and item.name=="key":
            parts.append("""def key(obj,prop,frame,val):
    if prop=="location":
        obj.location=val
    elif prop=="rotation_euler":
        obj.rotation_euler=val
    elif prop=="scale":
        obj.scale=val
    obj.keyframe_insert(data_path=prop,frame=frame)""")
        if isinstance(item,ast.ClassDef) and item.name=="Stage":
            for fn in item.body:
                if fn.name not in {"group","mat","obj","mesh","shader","box","bevel","lathe","oval","balls","tube","text","light","camera","world"}:
                    continue
                fn.name="stage_"+fn.name
                fn.decorator_list.clear()
                if fn.args.args[0].arg=="self":
                    fn.args.args.pop(0)
                parts.append(ast.unparse(fn))
    if "--upgrade" in sys.argv:
        parts[0]=parts[0].split('assert "Living')[0]+"""scene=bpy.context.scene
assert scene.name=="Animated Christmas Card"
assert "09 Christmas Eve" not in bpy.data.collections
current=[None]
lid=scene.objects["Spine"]
cam=scene.objects["01 Christmas Card"]
train=scene.objects["Christmas express"]
rail=scene.objects["Railway tab"]
"""
        for line in card.splitlines():
            if "=t.mat(" in line and not line.startswith(" "):
                parts.append(line.split("=")[0]+'=bpy.data.materials['+line.split("t.mat(")[1].split(",")[0]+']')
        parts.append(card[card.index("def shape"):card.index("def hinge")])
    else:
        parts.append(card[card.index("# Start model"):card.index("# End model")])
    parts.append((base/"village.py").read_text(encoding="utf8"))
    parts.append("""scene.frame_end=720
scene.render.fps=24
scene.render.resolution_x=1920
scene.render.resolution_y=1080
scene.frame_set(697)
bpy.context.window.scene=scene
for area in bpy.context.window.screen.areas:
    if area.type=="VIEW_3D":
        area.spaces.active.region_3d.view_perspective="CAMERA"
        area.spaces.active.shading.color_type="MATERIAL"
print("CARD_READY",scene.name,len(scene.objects))""")
    src=re.sub(r"\b(?:self|t)\.","stage_","\n".join(parts))
    return src.replace("stage_collection","current[0]").replace("stage_scene","scene")
async def main():
    params = StdioServerParameters(
        command=sys.executable,
        args=["-c", "from blender_mcp.server import main; main()"],
        env=dict(os.environ, BLENDER_MCP_SAFE_MODE="1"),
    )
    async with stdio_client(params) as streams:
        async with ClientSession(*streams) as client:
            await client.initialize()
            async def call(tool, **kw):
                result = await client.call_tool(tool, dict(kw, user_prompt=PROMPT))
                message = result.content[0].text
                print(message, flush=True)
                if result.isError:
                    raise RuntimeError(message)
                return message
            await call("get_scene_info", fields=["settings"], limit=2)
            if "--fix-cover" in sys.argv:
                reply=await call("execute_blender_code",code="""import bpy
scene=bpy.context.scene
assert scene.name=="Animated Christmas Card"
lid=scene.objects["Spine"]
action=lid.animation_data.action
curves=[curve for layer in action.layers for strip in layer.strips for bag in strip.channelbags for curve in bag.fcurves if curve.data_path in ("rotation_euler","scale")]
assert len(curves)==6
assert all(abs(curve.keyframe_points[-1].co.x-224)<.001 for curve in curves)
for curve in curves:
    curve.keyframe_points[-1].co.x=214
    curve.update()
scene.frame_set(scene.frame_current)
print("FOLD_READY",scene.frame_current)""")
                assert "FOLD_READY" in reply
                return
            reply=await call("execute_blender_code",code=model())
            assert "CARD_READY" in reply
            await call("get_scene_info",fields=["settings"],limit=2)


if __name__=="__main__":
    asyncio.run(main())
