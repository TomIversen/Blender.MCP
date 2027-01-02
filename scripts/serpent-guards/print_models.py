"""Make a solid, millimetre-scale STL per guard from the saved Blender scene."""
from pathlib import Path
import sys,time
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

start=time.perf_counter()
project=Path(bpy.data.filepath)
s=bpy.context.scene
assert s.cycles.device=='GPU' and s.frame_start==s.frame_end==1
names=['first-prime','west-guard','east-guard','west-sentry','east-sentry']
folder=project.parent
tag='-generated' if project.stem.endswith('-generated') else ''
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
target=args[0] if args else 'all'
assert target in names+['all','check','preview']
bpy.ops.object.select_all(action='DESELECT')


def components(bm):
    parts=[]
    for v in bm.verts:
        if v.tag: continue
        v.tag=True
        part=[v]
        for u in part:
            for e in u.link_edges:
                w=e.other_vert(u)
                if not w.tag:
                    w.tag=True
                    part.append(w)
        parts.append(part)
    return sorted(parts,key=len,reverse=True)


def prepare(name):
    coll=bpy.data.collections[name]
    inv=s.objects[name].matrix_world.inverted()
    graph=bpy.context.evaluated_depsgraph_get()
    vertices,faces=[],[]
    for ob in coll.objects:
        if ob.type not in ('MESH','CURVE'): continue
        ev=ob.evaluated_get(graph)
        mesh=ev.to_mesh()
        mat=inv@ev.matrix_world
        offset=len(vertices)
        vertices.extend(mat@v.co for v in mesh.vertices)
        faces.extend([offset+i for i in p.vertices] for p in mesh.polygons)
        ev.to_mesh_clear()
    data=bpy.data.meshes.new(name+' | print')
    data.from_pydata(vertices,[],faces)
    data.update()
    figure=bpy.data.objects.new(name+' | print',data)
    s.collection.objects.link(figure)
    bm=bmesh.new()
    bm.from_mesh(data)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(data)
    bm.free()
    # The oval plinth intersects both soles and the shaft, including the
    # forward-leaning staff of the central figure.
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.mesh.primitive_cylinder_add(vertices=128,radius=1,depth=.262,location=(0,-.221,-.091))
    base=bpy.context.object
    base.scale=(2.23,1.535,1)
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    bevel=base.modifiers.new('Rolled rim','BEVEL')
    bevel.width=.065
    bevel.segments=3
    bpy.ops.object.modifier_apply(modifier=bevel.name)
    figure.select_set(True)
    bpy.context.view_layer.objects.active=figure
    bpy.ops.object.join()
    data=figure.data
    data.remesh_voxel_size=.017
    data.remesh_voxel_adaptivity=0
    data.use_remesh_preserve_volume=False
    bpy.ops.object.voxel_remesh()
    bm=bmesh.new()
    bm.from_mesh(data)
    parts=components(bm)
    print(name,'surface components',len(parts),[len(p) for p in parts[:8]],flush=True)
    # Retain the exterior. A disconnected hand, staff or head must fail.
    assert len(parts[0])>180000
    assert all(len(p)<6500 for p in parts[1:]),[(len(p),p[0].co) for p in parts[1:6]]
    bmesh.ops.delete(bm,geom=[v for p in parts[1:] for v in p],context='VERTS')
    for _ in range(5):
        bmesh.ops.smooth_vert(bm,verts=list(bm.verts),factor=.58,use_axis_x=True,use_axis_y=True,use_axis_z=True)
    for v in bm.verts:
        if v.co.z<-.189:
            v.co.z=-.189
    bm.to_mesh(data)
    bm.free()
    dec=figure.modifiers.new('Print resolution','DECIMATE')
    dec.ratio=min(1,215000/len(data.polygons)/2)
    bpy.ops.object.modifier_apply(modifier=dec.name)
    data=figure.data
    low=min(v.co.z for v in data.vertices)
    high=max(v.co.z for v in data.vertices)
    scale=150/(high-low)
    for v in data.vertices:
        v.co.z-=low
        v.co*=scale
        if v.co.z<.012: v.co.z=0
    data.update()
    bpy.context.view_layer.update()
    return figure


def validate(ob):
    bm=bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    parts=components(bm)
    bad=sum(not e.is_manifold or not e.is_contiguous for e in bm.edges)
    singular=sum(not v.is_manifold for v in bm.verts)
    tiny=sum(f.calc_area()<1e-9 for f in bm.faces)
    volume=bm.calc_volume(signed=True)
    foot=sum(f.calc_area() for f in bm.faces if all(v.co.z<.001 for v in f.verts))
    print(ob.name,'mm',tuple(round(x,2) for x in ob.dimensions),'faces',len(bm.faces),
          'shells',len(parts),'edges vertices tiny',bad,singular,tiny,'volume',round(volume/1000,2),
          'foot area',round(foot),flush=True)
    assert len(parts)==1 and not (bad or singular or tiny) and volume>0
    assert abs(min(v.co.z for v in bm.verts))<.001 and abs(ob.dimensions.z-150)<.003
    assert foot>2500
    bm.faces.index_update()
    tree=BVHTree.FromBMesh(bm)
    bm.faces.ensure_lookup_table()
    errors=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(bm.faces[i].verts).intersection(bm.faces[j].verts)]
    print('Intersections',len(errors),flush=True)
    if errors:
        print('Intersection samples',[(tuple(bm.faces[i].calc_center_median()),tuple(bm.faces[j].calc_center_median())) for i,j in errors[:3]])
    assert not errors,errors[:5]
    bm.free()


def read(path):
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.wm.stl_import(filepath=str(path),use_scene_unit=False)
    return bpy.context.selected_objects[0]


for name in names:
    if target not in ('all','check',name): continue
    path=folder/(name+tag+'.stl')
    if target!='check':
        assert not path.exists(),path
        model=prepare(name)
        validate(model)
        bpy.ops.object.select_all(action='DESELECT')
        model.select_set(True)
        bpy.ops.wm.stl_export(filepath=str(path),export_selected_objects=True,use_scene_unit=False)
        bpy.data.objects.remove(model,do_unlink=True)
    reimport=read(path)
    validate(reimport)
    bpy.data.objects.remove(reimport,do_unlink=True)
print('Print pass seconds',round(time.perf_counter()-start,2),flush=True)


if target=='preview':
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
    from scene_tools import Stage,configure_cycles
    from render_scene import render_scene
    a=Stage('Prints | reimported STL')
    studio=a.scene
    bpy.context.window.scene=studio
    configure_cycles(studio)
    studio.cycles.samples=20
    studio.render.resolution_x=2400
    studio.render.resolution_y=1180
    studio.render.resolution_percentage=100
    studio.view_settings.look='AgX - Medium High Contrast'
    porcelain=a.mat('Unpainted resin',(.61,.58,.49),.65)
    ground=a.mat('Slate',(.054,.08,.11),.58)
    for i,name in enumerate(names):
        ob=read(folder/(name+tag+'.stl'))
        ob.location=((0,-85,85,-170,170)[i],0,0)
        ob.rotation_euler.z=(.27,.05,-.19,.54,-.55)[i]
        ob.data.materials.append(porcelain)
    a.box('Floor',(0,0,-2),(2200,2200,4),ground,0)
    a.world((.19,.24,.34),.47)
    a.camera((0,-740,252),(0,0,74),ortho=447)
    a.light('Key',(-230,-205,405),(0,0,78),3400000,(1,.84,.67),190)
    a.light('Rim',(140,160,243),(0,0,69),2800000,(.62,.83,1),132)
    a.light('Fill',(278,-213,201),(0,0,79),1300000,(.86,.92,1),215)
    render_scene(studio,project.with_name(project.stem+'-prints.png'),None,'CUDA')

