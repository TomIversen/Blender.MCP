"""Build the house inside the currently open Blender 5.3.1 scene through MCP."""
import ast
import asyncio
import re
import os
from pathlib import Path
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

PROMPT = "bruk MCP mot Blender 5.3.1 til å visualisere 3D-modell av huset"
if "--terrace-only" in sys.argv:
    PROMPT = "kan du legge til en terrasse utenfor og lage et forslag til hvordan dette vil se ut fra utsiden"
if "--roof-only" in sys.argv:
    PROMPT = "legg til et enkelt tak over terassen"
if "--climate-only" in sys.argv or "--check-climate" in sys.argv:
    PROMPT = "da mangler bare å flytte vinduet på badet, til over toalett, og tegne inn air-condition på soverom og stue"
if "--finish-only" in sys.argv or "--check-finishes" in sys.argv:
    PROMPT = "AC bør vel plasseres over vinduene på soverom og det minste vinduet på sstuen. Legg til et vindu til på kjøkkenet. Ute: legg til lave gjerde rundt terrassen, og behold åpning fra hagen fri.\nLegg til åpne gardiner på alle vinduer"
if "--fan-only" in sys.argv:
    PROMPT = "tegn inn takvifte over spisestue og tett tak over terrasse."
if "--village-only" in sys.argv:
    PROMPT = """kan du heve huset litt, slik at det blir 7 trappetrinn (i tilfelle mye regn/flom).
Legg til avtrekksvifte på kjøkken, over komfyr, og ta bort vindu om det blir nødvendig.
Legg til mer interiør (bilder etc) for å pynte litt.
Legg til flere kameraer, for å visualisere fra forskjellige vinkler i alle rom.
Huset skal være i en landsby i Thailand, så jeg vil justere utvendig slik at det ville passe inn der.
Bak sittegruppe på terasse, kan du legge til en "åpen vegg for klatreplanter"."""
if "--windows-only" in sys.argv:
    PROMPT = """kan du endre høyden på de små vinduene på kjøkken, så det er like høye som det andre kjøkkenvinduet. Legg ogå til et ekstre vindu på venstre side.
Ta også bort hyllene på kjøkkenveggen, de vil blokker e for åpning av skapdøren ved siden av. Sett heller inn et bilde på den veggen"""
if "--sofa-only" in sys.argv:
    PROMPT = "kunne hatt et kamera fra sittegruppen på terrassen"
PROJECT = Path(__file__).resolve().with_name("build_scene.py")


def climate_commands(model, end):
    """Replace only the rear and bathroom-side wall runs in the previous model."""
    setup = """
root = scene.collection.children["Compact Home 70"]
walls = root.children["02   Cutaway walls"]
upper = root.children["03   Upper walls • reveal for full height"]
facade = root.children["12   Larch cladding"]
assert "15   Air conditioning" not in root.children
assert abs(root.all_objects["Toilet"].location.y-5.471)<.001
old_parts = []
for group in [walls, upper]:
    for part in group.objects:
        if part.name.split(".")[0] in ["Wall","Window","Window sill","Apron","Frame","Lintel","Mullion"]:
            if abs(part.location.y-7.12)<.001 or abs(part.location.x-10.12)<.001:
                old_parts.append((group,part))
assert any(part.name.startswith("Window.") and abs(part.location.x-8.85)<.001 for group,part in old_parts)
for part in facade.objects:
    if part.name.split(".")[0] in ["Vertical larch","Batten","Reveal","Drip flashing"]:
        if part.location.y>7.25 or part.location.x>10.25:
            old_parts.append((facade,part))
ink = bpy.data.materials["Deep bronze"]
plaster = bpy.data.materials["Limewash"]
glass = bpy.data.materials["Glazing"]
oak = bpy.data.materials["Oiled oak"]
charcoal = bpy.data.materials["Graphite"]
cedar = [bpy.data.materials["Larch "+str(i)] for i in range(6)]
ext_rng = Random(107)
"""
    calls = model.splitlines()
    return [
        setup,
        model[model.index("def pos("):model.index("def oval(")],
        model[model.index("def wall("):model.index('wall("x",-.12')],
        *(line for line in calls if line.startswith(('wall("x",-.12', 'wall("y",10.12'))),
        model[model.index("def block("):model.index("def roundel(")],
        "t.collection = facade",
        model[model.index("def siding("):model.index('siding("front",-.263')],
        *(line for line in calls if line.startswith(('siding("front",7.263', 'siding("end",10.263'))),
        model[model.index("# Wall-mounted indoor units."):end],
        "for group,part in old_parts:\n    group.objects.unlink(part)",
        "bpy.context.view_layer.update()",
        "print('WINDOW_UPDATED',len(old_parts))",
    ]


def finish_commands(model, end):
    """Apply only the new window, AC locations, curtains and railing."""
    setup = """
root=scene.collection.children["Compact Home 70"]
assert "16   Open curtains" not in root.children and "17   Terrace railing" not in root.children
walls=root.children["02   Cutaway walls"]
upper=root.children["03   Upper walls • reveal for full height"]
facade=root.children["12   Larch cladding"]
air=root.children["15   Air conditioning"]
old_parts=[]
for group in [walls,upper]:
    for part in group.objects:
        if part.name.startswith("Wall.") and abs(part.location.x-8.54)<.001 and abs(part.location.y+.12)<.001:
            old_parts.append((group,part))
assert len(old_parts)==2
for part in facade.objects:
    if part.name.startswith(("Vertical larch","Batten")) and part.location.x>6.85 and -.3<part.location.y<-.25:
        old_parts.append((facade,part))
assert len(old_parts)==52
ink=bpy.data.materials["Deep bronze"]
plaster=bpy.data.materials["Limewash"]
glass=bpy.data.materials["Glazing"]
oak=bpy.data.materials["Oiled oak"]
charcoal=bpy.data.materials["Graphite"]
cedar=[bpy.data.materials["Larch "+str(i)] for i in range(6)]
ext_rng=Random(107)
# Match the board colours in the standalone project.
for i in range(48):
    ext_rng.choice(range(4))
prior_boards=sum(1 for part in facade.objects if part.name.startswith("Vertical larch")
                 and abs(part.location.y+.263)<.001 and part.location.x<6.84)
for i in range(prior_boards):
    ext_rng.choice(cedar)
"""
    return [
        setup,
        model[model.index("def pos("):model.index("def oval(")],
        model[model.index("def wall("):model.index('wall("x",-.12')],
        next(line for line in model.splitlines() if line.startswith('wall("x",7.12,6.84')),
        model[model.index("def block("):model.index("def roundel(")],
        "t.collection = facade",
        model[model.index("def siding("):model.index('siding("front",-.263')],
        'siding("front",-.263,[(7.88,9.42,1.4)],start=6.84)',
        model[model.index("# Open curtains."):end],
        """for room,xyz,rotation in [("Bedroom 1",(1.69,7,2.34),0),
                            ("Bedroom 2",(4.785,7,2.34),0),
                            ("Living room",(0,1.985,2.34),pi/2)]:
    unit=air.objects["AC | "+room]
    unit.location=xyz
    unit.rotation_euler.z=rotation
    unit.scale.z=.82
for group,part in old_parts:
    group.objects.unlink(part)
bpy.context.view_layer.update()
print("OPEN_CURTAINS",len(curtains.objects),len(fence.objects))""",
    ]


def modeling_commands(terrace_only=False, roof_only=False, climate_only=False, finish_only=False, fan_only=False, village_only=False):
    """Use just the primitive functions needed for this model, with no class registration."""
    tools = (PROJECT.parents[1] / "scene_tools.py").read_text(encoding="utf-8")
    model = PROJECT.read_text(encoding="utf-8")
    commands = ["import math, bmesh", "from mathutils import Matrix, Vector",
                "from math import pi, cos, sin, atan", "from random import Random",
                "scene = bpy.context.scene", "current = [None]"]
    used = {"group", "obj", "mat", "shader", "mesh", "bevel", "box", "tube", "balls",
            "text", "oval", "lathe", "light", "world", "camera"}
    for source in (tools, model):
        for node in ast.parse(source).body:
            if isinstance(node, ast.FunctionDef) and node.name == "configure_cycles":
                commands.append(ast.unparse(node))
            if not isinstance(node, ast.ClassDef):
                continue
            for fn in node.body:
                if not isinstance(fn, ast.FunctionDef) or fn.name not in used:
                    continue
                fn.name = "stage_" + fn.name
                fn.decorator_list.clear()
                if fn.args.args[0].arg == "self":
                    fn.args.args.pop(0)
                commands.append(ast.unparse(fn))
    end = model.index("# Village extension.")
    village = PROJECT.with_name("village.py").read_text(encoding="utf-8-sig")
    checks = PROJECT.with_name("verify_village.py").read_text(encoding="utf-8-sig")
    windows = PROJECT.with_name("kitchen_windows.py").read_text(encoding="utf-8-sig")
    fan_start = model.index("# Dining ceiling fan.")
    if village_only and "--resume-kitchen" in sys.argv:
        village = (village[:village.index("t.group(")].replace('assert "19   Raised floor" not in bpy.data.collections','assert "21   Village" in home.children') +
                   'assert "Kitchen infill" not in home.all_objects\ncurrent[0]=home.children["22   Kitchen extractor"]\n' +
                   village[village.index("# Retain the retired"):])
    if "--sofa-only" in sys.argv:
        entry = next(line for line in village.splitlines() if line.startswith(' ("sofa",'))
        commands += ['root = scene.collection.children["Compact Home 70"]',
                     'current[0] = root.children["24   Room cameras"]',
                     'assert "Tour | sofa" not in bpy.data.objects',
                     'old_camera = scene.camera',
                     'views = [' + entry + ']',
                     village[village.index("for label,eye_pos,aim,lens in views:"):],
                     'assert scene.camera == old_camera', checks]
    elif "--windows-only" in sys.argv:
        commands += ['root = scene.collection.children["Compact Home 70"]',
                     village[village.index("def print_panel("):village.index("for i in range(3):\n    print_panel")], windows, checks]
    elif village_only:
        commands += ['root = scene.collection.children["Compact Home 70"]', village, windows, checks]
    elif fan_only:
        commands += [
            """root=scene.collection.children["Compact Home 70"]
canopy=root.children["14   Terrace canopy"]
panels=[o for o in canopy.objects if o.name.startswith("Canopy panel")]
caps=[o for o in canopy.objects if o.name.startswith("Glazing cap")]
assert len(panels)==10 and len(caps)==11
assert "18   Dining fan" not in bpy.data.collections
for panel in panels:
    assert abs(panel.dimensions.x-.8072)<.0001
    assert panel.data.materials[0].name=="Canopy • light smoke"
for panel in panels:
    panel.data.materials[0]=bpy.data.materials["Deep bronze"]
    for vertex in panel.data.vertices:
        vertex.co.x*=.8192/.8072
        vertex.co.z*=.027/.021
    panel.data.update()
for cap in caps:
    cap.name="Canopy seam"
""",
            model[fan_start:end],
            "bpy.context.view_layer.update()",
            PROJECT.with_name("verify_fan.py").read_text(encoding="utf-8-sig"),
        ]
    elif finish_only:
        commands += finish_commands(model, fan_start)
    elif climate_only:
        commands += climate_commands(model, model.index("# Open curtains."))
    elif roof_only:
        commands += [
            'root = scene.collection.children["Compact Home 70"]',
            model[model.index("def block("):model.index("def roundel(")],
            model[model.index("# Terrace canopy."):model.index("# Wall-mounted indoor units.")],
        ]
    elif terrace_only:
        commands += [
            'root = scene.collection.children["Compact Home 70"]',
            'assert abs(root.all_objects["Front door"].location.x - 3.49) < .01',
            'assert "11   Terrace" not in bpy.data.collections',
            'rand = Random(714)',
            model[model.index("def pos("):model.index("def carpet(")]
        ]
        for var, name in {"ink":"Deep bronze", "oak":"Oiled oak", "walnut":"Walnut",
                          "clay":"Terracotta", "teal":"Spruce velvet", "linen":"Natural linen",
                          "rug":"Woven flax", "leaf":"Laurel", "lime":"New growth"}.items():
            commands.append(f"{var} = bpy.data.materials[{name!r}]")
        commands.append(model[model.index("# Terrace and exterior"):model.index("# Wall-mounted indoor units.")])
    else:
        commands += ['root = bpy.data.collections.new("Compact Home 70")',
                     'scene.collection.children.link(root)',
                     model[model.index("rand = Random"):end], village, windows, checks]
    code = re.sub(r"\b(?:self|t)\.", "stage_", "\n".join(commands))
    code = code.replace("M(", "stage_mat(").replace("U(", "rand.uniform(")
    return code.replace("stage_collection", "current[0]").replace("stage_root", "root").replace("stage_scene", "scene")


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
            if "--check-finishes" in sys.argv:
                code = PROJECT.with_name("verify_finishes.py").read_text(encoding="utf-8")
                result = await call("execute_blender_code", code=code)
                assert "FINISHES_OK" in result
                return
            if "--check-climate" in sys.argv:
                code = PROJECT.with_name("verify_climate.py").read_text(encoding="utf-8")
                result = await call("execute_blender_code", code=code)
                assert "AC | Living room" in result
                return
            if "--inspect" in sys.argv:
                print([t.name for t in (await client.list_tools()).tools])
                return
            assert PROJECT.is_file()
            updating = any(arg in sys.argv for arg in ("--terrace-only","--roof-only","--climate-only","--finish-only","--fan-only","--village-only","--windows-only","--sofa-only"))
            source = modeling_commands("--terrace-only" in sys.argv, "--roof-only" in sys.argv, "--climate-only" in sys.argv, "--finish-only" in sys.argv, "--fan-only" in sys.argv, "--village-only" in sys.argv)
            reply = await call("execute_blender_code", code=f"""
import bpy
assert bpy.app.version[:3] == (5, 3, 1)
assert bpy.context.mode == 'OBJECT'
active = bpy.context.scene
assert active.name == 'Scene'
if not {updating}:
    assert 'Compact Home 70' not in bpy.data.collections
    assert set(active.objects.keys()) == {{'Camera', 'Light'}}, "Review changed scene before adding the house."
{source}
assert bpy.context.scene == active
if not {updating}:
    active.objects['Light'].hide_render = True
print('HOUSE_READY', active.name, len(active.objects), active.camera.name)
""")
            assert "HOUSE_READY" in reply
            info = await call("get_scene_info", fields=["settings"], limit=3)
            if "--sofa-only" in sys.argv:
                assert "VILLAGE_OK" in reply
                camera = await call("get_scene_info", query="Tour | sofa", fields=["location"])
                assert camera.count("Tour | sofa") == 1
            elif "--windows-only" in sys.argv:
                assert "WINDOWS_OK" in reply
                panes = await call("get_scene_info", query="Hood side glass", fields=["location","size"])
                assert panes.count("Hood side glass")==3
            elif "--village-only" in sys.argv:
                assert "VILLAGE_OK" in reply
                cameras = await call("get_scene_info", query="Tour |", fields=["location"])
                assert cameras.count("Tour |") == 18
            elif "--fan-only" in sys.argv:
                assert "FAN_ROOF_OK" in reply
                blades = await call("get_scene_info", query="Fan blade", fields=["location"])
                assert blades.count("Fan blade") == 3
            elif "--finish-only" in sys.argv:
                panels = await call("get_scene_info", query="Curtains |", fields=["location"])
                assert panels.count("Curtains |") == 8
            elif "--climate-only" in sys.argv:
                heads = await call("get_scene_info", query="AC |", fields=["location"])
                assert heads.count("AC |") == 3
            elif "--roof-only" in sys.argv:
                posts = await call("get_scene_info", query="Canopy post", fields=["location","size"])
                assert posts.count("Canopy post") == 4
            else:
                assert "terrace" in info


if __name__ == "__main__":
    asyncio.run(main())
