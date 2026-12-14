"""One-time MCP edit for the original Compact Home 70 layout only."""
import bpy
from math import pi

scene = bpy.context.scene
assert bpy.app.version[:3] == (5, 3, 1)
assert scene.name == "Scene" and bpy.context.mode == "OBJECT"
items = scene.collection.children["Compact Home 70"].all_objects
assert abs(items["Front door"].location.y - 7.12) < .001
assert abs(items["Wall.007"].location.x - 3.765) < .001
assert abs(items["Wall.008"].location.x - 3.765) < .001
assert abs(items["Stem.070"].location.x - 3.774) < .001
lower = items["Wall.007"].users_collection[0]
upper = items["Wall.008"].users_collection[0]
flutes = [ob for ob in items if ob.name.startswith("Fluting")]
assert len(flutes) == 9


def resize_wall(obj, left, right, original):
    obj.location.x = (left+right)/2
    for v in obj.data.vertices:
        v.co.x *= (right-left)/original
    obj.data.update()


def duplicate(src, group, name):
    ob = src.copy()
    ob.data = src.data.copy()
    ob.name = name
    group.objects.link(ob)
    return ob


resize_wall(items["Wall.002"], 5.55, 7.22, .75)
for name, group in [("Wall.007",lower), ("Wall.008",upper)]:
    part = items[name]
    right = duplicate(part, group, "Window jamb")
    resize_wall(part,3.14,3.44,1.25)
    resize_wall(right,4.36,4.39,1.25)
lintel = items["Lintel.002"]
lintel.location = (3.9,-.12,2.36)
upper.objects.link(lintel)
lower.objects.unlink(lintel)
for name, x in [("Door lining",3.44),("Door lining.001",4.36)]:
    lining = items[name]
    header = duplicate(lining,upper,"Upper door lining")
    lining.location = (x,-.12,.265)
    header.location = (x,-.12,1.35)
    lining.scale.z = .53/2.17
    header.scale.z = 1.64/2.17
door = items["Front door"]
door.location = (3.49,.47,1.087)
door.rotation_euler.z = pi/2
for i, ob in enumerate(flutes):
    ob.location = (3.532,.12+i*.086,1.087)
    ob.rotation_euler.z = pi/2
pull = items["Pull"]
pull.location = (3.578,.77,1.07)
pull.rotation_euler.z = pi/2
pull.scale.y = .115/.043
for name in ["Floor lamp base","Stem.070","Pleated shade"]:
    ob = items[name]
    ob.location.x = .32
    ob.location.y = 1.51
for name,x,y,z,w,d,h,material,r in [
    ("Entry threshold",3.9,-.12,.004,.87,.258,.014,"Oiled oak",.003),
    ("Landing",3.9,-.57,-.216,1.42,.66,.396,"Travertine",.021),
    ("Doorstep",3.9,-1.056,-.318,1.42,.314,.192,"Travertine",.014),
    ("Coir mat",3.9,-.548,-.008,.81,.407,.019,"Woven flax",.008)]:
    ob = duplicate(door,lower,name)
    ob.rotation_euler.z = 0
    ob.location = (x,y,z)
    for v in ob.data.vertices:
        v.co.x *= w/.86
        v.co.y *= d/.069
        v.co.z *= h/2.15
    ob.data.update()
    ob.data.materials[0] = bpy.data.materials[material]
    ob.modifiers[0].width = r
items["Rug.002"].users_collection[0].name = "05   Bedrooms and hall"
print("Entry moved", door.location)
