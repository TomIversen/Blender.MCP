import bpy
from math import pi
scene = bpy.context.scene
assert scene.name == "Scene" and bpy.context.mode == "OBJECT"
bath = scene.collection.children["Compact Home 70"].children["06   Bath and laundry"].objects
assert abs(bath["Washer"].location.x - 9.677) < .001
assert abs(bath["Basin"].location.x - 8.28) < .001
positions = {
    "Vanity": (9.72, 4.21, .423),
    "Basin": (9.72, 4.21, .843),
    "Basin interior": (9.68, 4.21, .896),
    "Tap": (9.904, 4.21, .974),
    "Spout": (9.831, 4.21, 1.058),
    "Washer": (8.46, 6.667, .456),
    "Laundry counter": (8.46, 6.66, .936),
    "Porthole": (8.46, 6.337, .423),
    "Porthole.001": (8.46, 6.312, .423),
    "Bath linen": (8.485, 6.706, 1.003),
    "Bath linen.001": (8.485, 6.706, 1.067),
    "Bath linen.002": (8.485, 6.706, 1.131),
}
assert all(name in bath for name in positions)
for name, location in positions.items():
    obj = bath[name]
    obj.location = location
    if name.startswith("Porthole"):
        obj.rotation_euler = (pi/2, 0, 0)
    elif name.startswith(("Washer", "Laundry counter", "Bath linen")):
        obj.rotation_euler.z = pi/2
bpy.context.view_layer.update()
assert bath["Laundry counter"].location.x + bath["Laundry counter"].dimensions.x/2 < bath["Shower screen"].location.x - .01
assert bath["Basin"].location.x - bath["Basin"].dimensions.x/2 > 9.4
print("Bathroom updated", bath["Basin"].location, bath["Washer"].location)
