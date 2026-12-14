"""Select a house view in the open project before calling render_scene.py."""
import os
import bpy

scene = bpy.context.scene
view = os.environ.get("HOME_VIEW","exterior")
house = scene.collection.children["Compact Home 70"]
inside = view in ("plan", "cutaway", "bath")
for collection in house.children:
    if collection.name.startswith(("03 ", "04 ", "12 ", "14 ", "20 ", "21 ", "22 ", "23 ")):
        collection.hide_viewport = collection.hide_render = inside
if inside:
    for part in house.children["22   Kitchen extractor"].objects:
        if part.name.startswith(("Kitchen infill","Grout","Glazed tile")):
            house.objects.link(part)
    # Show the side window and AC together in the roofless views.
    upper = next(c for c in house.children if c.name.startswith("03 "))
    for part in list(upper.objects):
        x, y, z = part.location
        if abs(x+.12)<.01:
            house.objects.link(part)
    if view == "cutaway":
        for obj in list(house.all_objects):
            if obj.parent and obj.parent.name in {
                "Curtains | Living front", "Curtains | Dining",
                "Curtains | Kitchen front", "Curtains | Kitchen sink"}:
                obj.hide_render = True
    for obj in list(house.all_objects):
        if obj.name.startswith(("Garden tree", "Canopy", "Branch", "Distant fir")):
            obj.hide_viewport = obj.hide_render = True
    for obj in scene.objects:
        if obj.type == "CAMERA" and obj.name.startswith("Plan"):
            obj.location.y = 1.04
            obj.data.ortho_scale = 17.45
        if obj.type == "CAMERA" and obj.name.startswith("Home"):
            obj.location.y = -13.47
            obj.data.ortho_scale = 19.5
    scene.render.resolution_y = 1440
if view in ("plan","bath","cutaway","deck"):
    prefix={"plan":"Plan ", "bath":"Plan ", "cutaway":"Home ", "deck":"Approach "}[view]
    scene.camera=next(ob for ob in scene.objects if ob.type=="CAMERA" and ob.name.startswith(prefix))
else:
    scene.camera=scene.objects["Tour | "+{"exterior":"garden","art":"kitchen"}.get(view,view)]
if view == "bath":
    house.children["09   Kitchen"].hide_render = True
    house.children["05   Bedrooms and hall"].hide_render = True
    for obj in list(house.all_objects):
        if abs(obj.location.x-7.95)<.075 and 3.74<obj.location.y<7.01:
            obj.hide_render = True
    from mathutils import Vector
    camera = scene.camera
    camera.location = (4.25, 4.15, 6.65)
    camera.rotation_euler = (Vector((9, 5.37, .92)) - camera.location).to_track_quat("-Z", "Y").to_euler()
    camera.data.ortho_scale = 4.62
    scene.render.resolution_x = 1200
    scene.render.resolution_y = 1200

if view=="art":
    from mathutils import Vector
    scene.camera.location=(7.54,.55,1.46)
    scene.camera.rotation_euler=(Vector((8.42,3.41,1.31))-scene.camera.location).to_track_quat("-Z","Y").to_euler()
    scene.camera.data.lens=29
if view=="stove":
    from mathutils import Vector
    scene.camera.location=(8.62,3.22,1.51)
    scene.camera.rotation_euler=(Vector((8.62,.28,1.44))-scene.camera.location).to_track_quat("-Z","Y").to_euler()
    scene.camera.data.lens=33
if view in ("exterior","deck","sofa","kitchen","dining","lounge","bath","cutaway","plan"):
    scene.cycles.samples=16
else:
    scene.render.resolution_x,scene.render.resolution_y=960,640
    scene.cycles.samples=10
