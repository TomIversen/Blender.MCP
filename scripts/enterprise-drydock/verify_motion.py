"""Check framing and the actual searchlight path on the saved timeline."""
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
from mathutils.bvhtree import BVHTree

scene = bpy.context.scene
# Both markings must share edges with their panels, including across stepped tiles.
dorsal = next(o for o in bpy.data.collections['02   Dorsal mosaic'].objects
              if o.name.startswith('Pearlescent hull plating')).data
ink = {i for i,m in enumerate(dorsal.materials) if m.name == 'Carbon'}
assert ink
panel_edges = {e for face in dorsal.polygons if face.material_index not in ink for e in face.edge_keys}
for label, radius in [('U.S.S. ENTERPRISE',39),('NCC-1701',49)]:
    faces = [f for f in dorsal.polygons if f.material_index in ink
             and abs(f.center.xy.length / .05 - radius) < 4 and f.center.y < 0]
    shared = panel_edges.intersection(e for f in faces for e in f.edge_keys)
    assert shared, f'{label} is detached from the dorsal hull'
    print(f'{label} shares {len(shared)} edges with the hull panels')

pod = bpy.data.objects['Workbee • pilot control']
beam = bpy.data.objects['Scanning beam']
plates = next(o for o in bpy.data.collections['02   Ventral mosaic'].objects if o.name.startswith('Pearlescent hull plating'))
tree = BVHTree.FromObject(plates, bpy.context.evaluated_depsgraph_get())
assert scene.frame_current == scene.frame_start == 1
assert scene.frame_end == 288 and scene.render.fps / scene.render.fps_base == 24
assert beam.parent == pod and beam.data.type == 'SPOT'
hits = []
positions = []
margin = 1.0
for frame in range(1, 289):
    scene.frame_set(frame)
    positions.append(pod.matrix_world.translation.copy())
    for child in pod.children:
        if child.type != 'MESH':
            continue
        for corner in child.bound_box:
            x, y, z = world_to_camera_view(scene, scene.camera, child.matrix_world @ Vector(corner))
            assert z > 0
            margin = min(margin, x, y, 1-x, 1-y)
    matrix = plates.matrix_world.inverted() @ beam.matrix_world
    spot, _, _, _ = tree.ray_cast(matrix.translation, matrix.to_3x3() @ Vector((0,0,-1)))
    if spot is not None:
        hits.append(frame)
travel = sum((b-a).length for a,b in zip(positions,positions[1:]))
print(f'Pod travel {travel:.2f}, minimum frame margin {margin:.2%}')
print(f'Beam axis intersects the ventral plating on {len(hits)} frames')
assert margin > 0 and travel > 4 and len(hits) > 144
scene.frame_set(1)
