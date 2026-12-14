import bpy
from math import pi
scene = bpy.context.scene
assert scene.name == "Scene" and bpy.context.mode == "OBJECT"
bath = scene.collection.children["Compact Home 70"].children["06   Bath and laundry"].objects
assert abs(bath["Washer"].location.x - 8.46) < .001
assert abs(bath["Shower tray"].location.x - 9.526) < .001
# Keep the shower fitting off the window and the machine facing open floor.
new_xy = {
    "Shower tray": (8.474, 6.526),
    "Drain": (8.49, 6.526),
    "Shower screen": (8.94, 6.585),
    "Channel": (8.94, 6.17),
    "Riser": (8.054, 6.526),
    "Rain arm": (8.229, 6.526),
    "Shower head": (8.42, 6.526),
}
laundry = ["Washer", "Porthole", "Porthole.001", "Laundry counter",
           "Bath linen", "Bath linen.001", "Bath linen.002"]
assert all(name in bath for name in list(new_xy) + laundry)
for name, xy in new_xy.items():
    bath[name].location.x, bath[name].location.y = xy
bath["Rain arm"].rotation_euler.z = pi/2
for name in laundry:
    bath[name].location.x += 1.03
bpy.context.view_layer.update()
counter = bath["Laundry counter"]
screen = bath["Shower screen"]
assert counter.location.x - counter.dimensions.x/2 > screen.location.x + .15
assert bath["Porthole"].location.y - .49 > bath["Toilet"].location.y + .22
for name in ["Shower tray", "Shower head", "Washer", "Basin", "Toilet"]:
    print(name, bath[name].location)
