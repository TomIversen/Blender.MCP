"""Build print solids from the saved editable assembly and verify exported STLs."""
from pathlib import Path
import sys,time
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
s=bpy.context.scene
assert s.cycles.device=='GPU'
base=Path(bpy.data.filepath).with_suffix('')
roof=s.objects['Roof']
def output(key,ext):
    return str(base)+'-'+key+'.'+ext
if sys.argv[-1]=='preview':
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
    from render_scene import render_scene
    for name in ['Assembled','Interior']:
        roof.location.z=31 if name=='Assembled' else 400
        if name=='Interior':
            for ob in roof.children: ob.hide_render=True
        s.camera=s.objects[name]
        render_scene(s,Path(output(name.lower(),'png')),None,'CUDA')
    sys.exit(0)
roof.location.z=0
def select(ob):
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    bpy.context.view_layer.objects.active=ob

def join_part(key):
    objects=list(s.objects[key].children)
    select(objects[0])
    for o in objects: o.select_set(True)
    bpy.ops.object.convert(target='MESH')
    bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM')
    bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.remove_doubles(threshold=.0001)
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.object.join()
    target=bpy.context.object
    target.name=key+' solid'
    target.data.remesh_voxel_size=.22
    target.data.use_remesh_preserve_volume=False
    target.data.use_remesh_fix_poles=False
    bpy.ops.object.voxel_remesh()
    bm=bmesh.new()
    bm.from_mesh(target.data)
    # Keep the outer shell, rejecting any substantial disconnected geometry.
    start=min(bm.verts,key=lambda v:v.co.z)
    start.tag=True
    stack=[start]
    while stack:
        v=stack.pop()
        for e in v.link_edges:
            w=e.other_vert(v)
            if not w.tag: w.tag=True;stack.append(w)
    inside=[v for v in bm.verts if not v.tag]
    print(key,'inner vertices',len(inside),len(bm.verts),flush=True)
    assert len(inside)<len(bm.verts)*.02
    bmesh.ops.delete(bm,geom=inside,context='VERTS')
    for _ in range(2):
        bmesh.ops.smooth_vert(bm,verts=list(bm.verts),factor=.54,use_axis_x=True,use_axis_y=True,use_axis_z=True)
    for v in bm.verts:
        if v.co.z<.09: v.co.z=0
        if key=='Hall' and abs(v.co.z-31)<.055: v.co.z=31
    bm.to_mesh(target.data)
    bm.free()
    dec=target.modifiers.new('Reduce planar faces','DECIMATE')
    dec.ratio=.16
    bpy.ops.object.modifier_apply(modifier=dec.name)
    bpy.context.view_layer.update()
    print(key,'union',len(target.data.polygons),tuple(target.dimensions),flush=True)
    return target

def check(ob):
    bm=bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bm.normal_update()
    bad=sum(not e.is_manifold or not e.is_contiguous for e in bm.edges)
    tiny=sum(f.calc_area()<1e-9 for f in bm.faces)
    singular=sum(not v.is_manifold for v in bm.verts)
    parts=[]
    for v in bm.verts:
        if v.tag: continue
        stack=[v];v.tag=True
        count=0
        while stack:
            u=stack.pop();count+=1
            for e in u.link_edges:
                w=e.other_vert(u)
                if not w.tag: w.tag=True;stack.append(w)
        parts.append((count,tuple(round(c,2) for c in v.co)))
    print(ob.name,'parts',len(parts),sorted(parts,reverse=True)[:6],'bad edges/verts/tiny',bad,singular,tiny,'volume',bm.calc_volume(signed=True),flush=True)
    assert len(parts)==1 and not (bad or singular or tiny) and bm.calc_volume(signed=True)>0
    assert abs(min(v.co.z for v in bm.verts))<.002
    tree=BVHTree.FromBMesh(bm)
    bm.faces.ensure_lookup_table()
    intersections=sum(1 for a,b in tree.overlap(tree) if a<b and not set(bm.faces[a].verts).intersection(bm.faces[b].verts))
    print("Self intersections",intersections,flush=True)
    assert not intersections
    bm.free()

def export(ob,tag):
    select(ob)
    path=output(tag,'stl')
    bpy.ops.wm.stl_export(filepath=path,export_selected_objects=True,use_scene_unit=False)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.wm.stl_import(filepath=path,use_scene_unit=False)
    copy=bpy.context.selected_objects[0]
    check(copy)
    assert (copy.dimensions-ob.dimensions).length<.01
    return copy

def coupon(part,key):
    # Retain the same XY origin on both pieces for a virtual fit test.
    obj=part.copy()
    obj.data=part.data.copy()
    s.collection.objects.link(obj)
    low,high=(22,35) if key=='hall' else (-1,8)
    bpy.ops.mesh.primitive_cube_add(size=1,location=(64,31,(low+high)/2))
    tool=bpy.context.object
    tool.dimensions=(45,36,high-low)
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    select(obj)
    mod=obj.modifiers.new('Cut corner','BOOLEAN')
    mod.solver='MANIFOLD'
    mod.operation='INTERSECT'
    mod.object=tool
    bpy.ops.object.modifier_apply(modifier=mod.name)
    # The section also cuts through a free-standing interior column.
    bm=bmesh.new()
    bm.from_mesh(obj.data)
    tip=max(bm.verts,key=lambda v:v.co.x)
    tip.tag=True
    pending=[tip]
    while pending:
        v=pending.pop()
        for e in v.link_edges:
            w=e.other_vert(v)
            if not w.tag: w.tag=True;pending.append(w)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.tag],context='VERTS')
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bmesh.ops.dissolve_degenerate(bm,dist=.001,edges=list(bm.edges))
    bmesh.ops.dissolve_limit(bm,angle_limit=.0002,edges=list(bm.edges),verts=list(bm.verts))
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bmesh.ops.dissolve_degenerate(bm,dist=.001,edges=list(bm.edges))
    bm.to_mesh(obj.data)
    bm.free()
    if low>0:
        obj.location.z=-low
        bpy.ops.object.transform_apply(location=True,rotation=False,scale=False)
    bpy.context.view_layer.update()
    print('Corner',key,tuple(obj.dimensions),flush=True)
    assert 32<obj.dimensions.x<44 and 24<obj.dimensions.y<32
    return export(obj,'fit-'+key)

def fit(hall,lid,seat):
    def tree(ob,lift):
        bm=bmesh.new()
        bm.from_mesh(ob.data)
        bmesh.ops.translate(bm,vec=Vector((0,0,lift)),verts=list(bm.verts))
        t=BVHTree.FromBMesh(bm)
        bm.free()
        return t
    body=tree(hall,0)
    top=tree(lid,seat)
    gaps=[]
    signs=(1,-1) if seat==31 else (1,)
    for sx in signs:
        for sy in signs:
            for h in (.45,1.5,2.6):
                for a,d in [((70.25*sx,21*sy,seat+h),(sx,0,0)),
                            ((52*sx,33.25*sy,seat+h),(0,sy,0))]:
                    outer=top.ray_cast(Vector(a),Vector(d),1)[3]
                    inner=body.ray_cast(Vector(a),-Vector(d),1)[3]
                    assert outer is not None and inner is not None,(a,outer,inner)
                    gaps.append(outer+inner)
    print('Sampled tab gaps mm',min(gaps),max(gaps),flush=True)
    assert min(gaps)>.25 and max(gaps)<.8
    for dz in (.015,1.5,3.1):
        hits=body.overlap(tree(lid,seat+dz))
        print('Lift',dz,'collisions',len(hits),flush=True)
        assert not hits
    assert body.overlap(tree(lid,seat-.05)), 'Missing seating contact'

parts=[]
for key in ['Hall','Roof']:
    tag=key.lower()
    path=Path(output(tag,'stl'))
    if path.exists() and path.stat().st_mtime_ns>=base.with_suffix('.blend').stat().st_mtime_ns:
        bpy.ops.object.select_all(action='DESELECT')
        bpy.ops.wm.stl_import(filepath=str(path),use_scene_unit=False)
        part=bpy.context.selected_objects[0]
        check(part)
    else:
        ob=join_part(key)
        check(ob)
        part=export(ob,tag)
    parts.append(part)
fit(*parts,31)
fit(coupon(parts[0],'hall'),coupon(parts[1],'roof'),9)
