"""Verify topology and the binary STL from the reopened project."""
import bpy,bmesh,sys,struct
from pathlib import Path
from mathutils.bvhtree import BVHTree
s=bpy.context.scene
assert s.cycles.device=='GPU' and s.frame_end==s.frame_start
o=s.objects['Ember | print only']
path=Path(bpy.data.filepath).with_suffix('.stl')
def check(data):
    bm=bmesh.new()
    bm.from_mesh(data)
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bad=sum(not e.is_manifold or not e.is_contiguous for e in bm.edges)
    singular=sum(not v.is_manifold for v in bm.verts)
    tiny=sum(f.calc_area()<1e-8 for f in bm.faces)
    comp=[]
    for v in bm.verts:
        if v.tag: continue
        stack=[v];v.tag=True
        n=0
        while stack:
            u=stack.pop();n+=1
            for e in u.link_edges:
                w=e.other_vert(u)
                if not w.tag:
                    w.tag=True;stack.append(w)
        comp.append(n)
        print("component",n,v.co)
    volume=bm.calc_volume(signed=True)
    print('Components',len(comp),sorted(comp,reverse=True)[:12],'bad edges/vertices/tiny',bad,singular,tiny,'volume cm3',volume/1000,flush=True)
    print("defects", [tuple(round(x,1) for x in e.verts[0].co) for e in bm.edges if not e.is_manifold][:25])
    assert len(comp)==1 and not (bad or singular or tiny) and volume>0
    tree=BVHTree.FromBMesh(bm)
    pairs=tree.overlap(tree)
    bm.faces.ensure_lookup_table()
    intersections=sum(1 for a,b in pairs if a<b and not set(bm.faces[a].verts).intersection(bm.faces[b].verts))
    print('Self intersections',intersections,flush=True)
    assert not intersections
    assert abs(min(v.co.z for v in bm.verts))<1e-5
    assert sum(f.calc_area() for f in bm.faces if all(v.co.z<1e-5 for v in f.verts))>6400
    bm.free()
print('Size mm',tuple(o.dimensions))
check(o.data)
bpy.ops.object.select_all(action='DESELECT')
o.select_set(True)
bpy.context.view_layer.objects.active=o
if not path.exists():
    bpy.ops.wm.stl_export(filepath=str(path),export_selected_objects=True,use_scene_unit=False)
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.wm.stl_import(filepath=str(path),use_scene_unit=False)
copy=bpy.context.selected_objects[0]
assert (o.dimensions-copy.dimensions).length<.001
check(copy.data)
print('Verified',path,flush=True)

