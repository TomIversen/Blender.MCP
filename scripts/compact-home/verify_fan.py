"""Check the dining fan and the opaque terrace covering."""
import bpy

home = bpy.context.scene.collection.children["Compact Home 70"]
assembly = home.children["18   Dining fan"]
hub = assembly.objects["Dining fan"]
table = home.all_objects["Dining table"]
assert abs(table.location.x-hub.location.x)<.001 and abs(table.location.y-hub.location.y)<.001
assert len([o for o in assembly.objects if o.name.startswith("Fan blade")]) == 3
roof = home.children["14   Terrace canopy"]
def panel_position(panel):
    return panel.location.x

sheets = sorted([o for o in roof.objects if o.name.startswith("Canopy panel")], key=panel_position)
assert len(sheets)==10
assert len([o for o in roof.objects if o.name.startswith("Canopy seam")])==11
for sheet in sheets:
    assert sheet.data.materials[0].name=="Deep bronze"
    assert sheet.data.materials[0].node_tree.nodes.get("Principled BSDF").inputs["Alpha"].default_value==1
    assert abs(sheet.dimensions.x-.8192)<.0001
for first, second in zip(sheets,sheets[1:]):
    assert abs(second.location.x-first.location.x-first.dimensions.x)<.0001
print("FAN_ROOF_OK",hub.location, len(sheets))
