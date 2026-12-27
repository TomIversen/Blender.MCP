"""Check both skaters against the wooden bridge in their shared parent space."""
import bpy
from mathutils import Vector

scene = bpy.context.scene
square = scene.objects["Village life"]
bridge = [o for o in square.children if o.name.startswith(("Bridge board", "Bridge rail", "Post.")) or o.name == "Post"]
skaters = [o for o in square.children if o.name.startswith("Skater")]
assert len(skaters) == 2
assert len(bridge) == 12, [o.name for o in bridge]


def corners(obj):
    for point in obj.bound_box:
        yield obj.matrix_local @ Vector(point)


edge = max(v.x for part in bridge for v in corners(part))
for skater in skaters:
    # A disc around all child bounds covers every turn, including the mittens.
    radius = max(v.xy.length for part in skater.children for v in corners(part))
    radius *= max(skater.scale)
    action = skater.animation_data.action
    x_curve = next(c for layer in action.layers for strip in layer.strips
                   for bag in strip.channelbags for c in bag.fcurves
                   if c.data_path == "location" and c.array_index == 0)
    gap, frame = min((x_curve.evaluate(i / 2) - radius - edge, i / 2)
                     for i in range(scene.frame_start * 2, scene.frame_end * 2 + 1))
    print(skater.name, "minimum horizontal margin at full scale (mm)",
          round(gap * scene.unit_settings.scale_length * 1000, 2), "frame", frame)
    assert gap > 0, skater.name
