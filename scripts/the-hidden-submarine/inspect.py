"""Inspect the saved shot without rendering or updating the project on disk."""
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils.bvhtree import BVHTree

s=bpy.context.scene
assert s.cycles.device=='GPU'
assert (s.frame_start,s.frame_end,s.frame_current,s.render.fps)==(1,720,601,24)
sub=s.objects['FINCH | hull motion']
dome=s.objects['Observation dome']
rig=s.objects['Gimballed searchlights']
lights=[o for o in s.objects if o.parent==rig and o.type=='LIGHT']
beams=[o for o in s.objects if o.parent==rig and o.type=='MESH' and o.name.startswith('Suspended light')]
assert len(beams)==len(lights)==2 and rig.parent==sub
for lamp in lights:
    assert any(lamp.matrix_local==beam.matrix_local for beam in beams)
# Store local strip vertices in advance. Transform only those within reach.
leaves=[]
for o in s.objects:
    if not o.name.startswith('Ribbon kelp'):
        continue
    vertices=[v.co.copy() for v in o.data.vertices]
    leaves.append((o,vertices,[tuple(p.vertices) for p in o.data.polygons],
                   max(v.length for v in vertices)+1.1))
cap=[v.co.copy() for v in dome.data.vertices]
faces=[tuple(f.vertices) for f in dome.data.polygons]
ranges=[]
touch=[]
for frame in range(1,721):
    s.frame_set(frame)
    p=world_to_camera_view(s,s.camera,sub.matrix_world.translation)
    ranges.append((p.x,p.y))
    assert 0<p.x<1 and 0<p.y<1 and p.z>0,frame
    center=dome.matrix_world.translation
    tree=None
    for obj,verts,polys,radius in leaves:
        if (obj.parent.location-center).length>radius:
            continue
        if tree is None:
            tree=BVHTree.FromPolygons([dome.matrix_world@v for v in cap],faces)
        matrix=obj.matrix_world
        leaf=BVHTree.FromPolygons([matrix@v for v in verts],polys)
        if tree.overlap(leaf):
            touch.append((frame,obj.name))
print('Hull centre X and Y extents',[(min(values),max(values)) for values in zip(*ranges)])
print('Dome / leaf contacts',len(touch),touch[:10])
assert not touch
print('Verified 720 poses, both searchlight mounts and',len(leaves),'fronds')

