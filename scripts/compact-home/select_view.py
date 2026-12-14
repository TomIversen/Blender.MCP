"""Select a house view in the open project before calling render_scene.py."""
import os
import bpy

scene = bpy.context.scene
view = os.environ.get("HOME_VIEW","exterior")
house = scene.collection.children["Compact Home 70"]
inside = view in ("plan", "cutaway", "bath")
for collection in house.children:
    if collection.name.startswith(("03 ", "04 ", "12 ", "14 ")):
        collection.hide_viewport = collection.hide_render = inside
if inside:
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
            obj.location.y = 1.54
            obj.data.ortho_scale = 15.72
        if obj.type == "CAMERA" and obj.name.startswith("Home"):
            obj.location.y = -12.91
            obj.data.ortho_scale = 17.74
    scene.render.resolution_y = 1440
prefix = {"lounge":"Approach ", "kitchen":"Approach ", "bath":"Plan ", "plan":"Plan ", "cutaway":"Home ", "exterior":"Garden ", "deck":"Approach "}[view]
scene.camera = next(ob for ob in scene.objects if ob.type=="CAMERA" and ob.name.startswith(prefix))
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
if view == "kitchen":
    from mathutils import Vector
    camera = scene.camera
    camera.location = (5.75,3.37,1.67)
    camera.rotation_euler = (Vector((9.36,1.12,1.19))-camera.location).to_track_quat("-Z","Y").to_euler()
    camera.data.lens = 31
    camera.data.clip_start = .04
if view == "lounge":
    from mathutils import Vector
    camera = scene.camera
    camera.location = (4.63,3.13,1.58)
    camera.rotation_euler = (Vector((1.19,1.52,1.28))-camera.location).to_track_quat("-Z","Y").to_euler()
    camera.data.lens = 27
    camera.data.clip_start = .04
