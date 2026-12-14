"""Validate the updated window, indoor units, open curtains and clear terrace steps."""
import bpy

scene = bpy.context.scene
house = scene.collection.children["Compact Home 70"]
objects = house.all_objects
bpy.context.view_layer.update()
sills = [o for o in objects if o.name.startswith("Window sill") and not o.hide_render]
curtains = house.children["16   Open curtains"]
has_hood = "22   Kitchen extractor" in house.children
has_pair = "25   Kitchen windows" in house.children
assert len(sills) == (10 if has_pair else 7 if has_hood else 8)
for sill in sills:
    if has_pair and sill.name in house.children["25   Kitchen windows"].objects:
        assert len([o for o in house.children["25   Kitchen windows"].objects
                    if o.name.startswith("Folded shade") and abs(o.location.x-sill.location.x)<.001])==3
        continue
    matches = [o for o in curtains.objects if o.type == "EMPTY" and not o.hide_render
               and (o.location.xy - sill.location.xy).length < .08]
    assert len(matches) == 1, sill.name
    pair = [p for p in matches[0].children if p.name.startswith("Open panel")]
    assert len(pair) == 2
    for panel in pair:
        assert min(abs(v.co.x) for v in panel.data.vertices) > .19

for label, x, y in [("Bedroom 1",1.69,7), ("Bedroom 2",4.785,7), ("Living room",0,1.985)]:
    unit = objects["AC | " + label]
    assert abs(unit.location.x-x) < .001 and abs(unit.location.y-y) < .001
    assert min((o.location.xy-unit.location.xy).length for o in sills) < .121
    heights = [(child.matrix_world @ v.co).z for child in unit.children for v in child.data.vertices]
    assert min(heights)>2.17 and max(heights)<2.55
    print(label, "gap to ceiling", round(2.55-max(heights),3))

assert any(abs(o.location.x-8.65)<.001 and abs(o.location.y+.12)<.001 for o in sills) != has_hood
for obj in house.children["12   Larch cladding"].objects:
    if obj.name.startswith(("Vertical larch","Batten")) and obj.location.y<0 and 7.89<obj.location.x<9.41:
        assert obj.location.z+obj.dimensions.z/2<1.401 or obj.location.z-obj.dimensions.z/2>2.169

rails = house.children["17   Terrace railing"]
assert len([o for o in rails.objects if o.name.startswith("Rail |")]) == 4
posts = sorted(o.location.x for o in objects if o.name.startswith("Canopy post"))
assert len(posts)==4
for ob in rails.objects:
    if ob.type=="MESH":
        xs = [(ob.matrix_world @ v.co).x for v in ob.data.vertices]
        assert max(xs)<2.86 or min(xs)>4.94
print("FINISHES_OK", len(sills), "windows. Opening between post shoes", round(posts[2]-posts[1]-.127,3))
