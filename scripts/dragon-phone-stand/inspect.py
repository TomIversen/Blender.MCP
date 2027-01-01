"""Verify topology and the binary STL from the reopened project."""
import bpy,bmesh,sys
from pathlib import Path
from mathutils.bvhtree import BVHTree
s=bpy.context.scene
assert s.cycles.device=='GPU' and s.frame_end==s.frame_start
o=s.objects['Drake | print only']
path=Path(bpy.data.filepath).with_suffix('.stl')
if sys.argv[-1]=="preview":
    # Show the reimported print geometry with a single material.
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
    from render_scene import render_scene
    bpy.ops.object.select_all(action="DESELECT")
    bpy.ops.wm.stl_import(filepath=str(path),use_scene_unit=False)
    print_mesh=bpy.context.selected_objects[0]
    o.hide_render=True
    bpy.data.collections["Fit reference | hide for printing"].hide_render=True
    from mathutils import Vector
    s.camera.location=(-163,-316,193)
    s.camera.rotation_euler=(Vector((10,0,62))-s.camera.location).to_track_quat("-Z","Y").to_euler()
    ceramic=bpy.data.materials.new("Unglazed porcelain")
    ceramic.use_nodes=True
    shader=ceramic.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value=(.61,.54,.43,1)
    shader.inputs["Roughness"].default_value=.62
    print_mesh.data.materials.clear()
    print_mesh.data.materials.append(ceramic)
    render_scene(s,path.with_name(path.stem+"-single.png"),None,"CUDA")
    # Look up at the cable in its channel without the desk obscuring it.
    print_mesh.hide_render=True
    o.hide_render=False
    s.objects['Slate'].hide_render=True
    ref=bpy.data.collections["Fit reference | hide for printing"]
    ref.hide_render=False
    for item in ref.objects:
        item.hide_render=item.name not in ('Charging cable','USB-C plug')
    s.objects['Backdrop'].hide_render=True
    s.camera.location=(59,-126,-390)
    s.camera.rotation_euler=(Vector((8,10,0))-s.camera.location).to_track_quat("-Z","Y").to_euler()
    lamp=s.objects['Key']
    lamp.location=(-155,-80,-165)
    lamp.rotation_euler=(-lamp.location).to_track_quat("-Z","Y").to_euler()
    render_scene(s,path.with_name(path.stem+"-underside.png"),None,"CUDA")
    sys.exit(0)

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
    assert sum(f.calc_area() for f in bm.faces if all(v.co.z<1e-5 for v in f.verts))>1800
    bm.normal_update()
    lows=[v for v in bm.verts if v.normal.z<0 and v.co.z>.2 and all(e.other_vert(v).co.z>=v.co.z for e in v.link_edges)]
    print("Downward local minima above 0.2 mm",len(lows),[tuple(round(x,2) for x in v.co) for v in lows[:8]])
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



import numpy as np
def overhang(filename):
    # STL facets, independently evaluated in the flat print orientation.
    triangles=np.fromfile(filename,dtype=[('normal','<f4',(3,)),('v','<f4',(3,3)),('attr','<u2')],offset=84)['v']
    a,b,c=triangles.transpose(1,0,2)
    cross=np.cross(b-a,c-a)
    area=.5*np.linalg.norm(cross,axis=1)
    z=triangles[:,:,2].mean(axis=1)
    print(filename.name,'flat area',round(float(area[z<.001].sum()),1))
    for angle in (45,50,60):
        mask=(z>.2)&(-cross[:,2]>2*area*np.sin(np.deg2rad(angle)))
        print(angle,'overhang mm2',round(float(area[mask].sum()),2),'projected',round(float(-cross[mask,2].sum()/2),2))
overhang(path)

