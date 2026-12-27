"""Reopen the card and check the animation without rendering a movie."""
import bpy
import sys
from mathutils import Vector
from pathlib import Path

s=bpy.context.scene
assert s.cycles.device=='GPU' and s.render.engine=='CYCLES'
assert s.frame_current==601 and s.frame_end==720 and s.render.fps==24
assert s.objects['Greeting'].data.body=='Happy New Year 2027'
greeting=s.objects['Greeting']
assert greeting.data.font.packed_file
for corner in greeting.bound_box:
    x,y,z=greeting.matrix_world @ Vector(corner)
    assert abs(x)<5.86 and -5.8<y<-3.8, (x,y)
print(len(s.objects),'objects',s.cycles.device,s.frame_current)
cover,back,front,bank=[s.objects[n] for n in ('Cover hinge','Ridge 0','Ridge 1','Quayside fold')]
rest,point=[s.objects[n] for n in ('Resting sleeve','Pointing sleeve')]
assert rest.parent == point.parent == s.objects['Child']
assert rest.location.x < 0 < point.location.x

# Project each leaf's outermost corners onto the preceding leaf's normal.
# In local space the underside of the cover is at y = -0.0565.
layers=[]
for upper,lower,thickness in [(cover,back,.0565),(back,front,.0255),(front,bank,.0255)]:
    corners=[c for o in lower.children if o.type=='MESH' for c in o.bound_box]
    bounds=[Vector((0,y,z)) for y in (min(c[1] for c in corners),max(c[1] for c in corners))
            for z in (min(c[2] for c in corners),max(c[2] for c in corners))]
    layers.append((upper,lower,thickness,bounds))
gaps=[100.]*3
roof=s.objects['Fixed spire']
assert roof.animation_data is None and s.objects['Copper spire'].parent==roof
assert abs(s.objects['Clock tower'].dimensions.x-s.objects['Copper spire'].dimensions.x)<.0001
tower=s.objects['Harbor clock']
assert tower.parent==bank and roof.parent==tower and s.objects['Harbor dial'].parent==tower
parts=[o for o in tower.children_recursive if o.type in {'MESH','FONT'}]
clock_bounds=[(o,[Vector(c) for c in o.bound_box]) for o in parts]
clock_gap=100
for step in range(144,387):
    s.frame_set(step//2,subframe=(step%2)*.5)
    inverse=front.matrix_world.inverted()
    for part,corners in clock_bounds:
        transform=inverse @ part.matrix_world
        gap=-.0255-max((transform @ c).y for c in corners)
        assert gap>0, (step/2,part.name,gap)
        clock_gap=min(clock_gap,gap)
    for i,(upper,lower,thickness,bounds) in enumerate(layers):
        transform=upper.matrix_world.inverted() @ lower.matrix_world
        gap=-thickness-max((transform @ c).y for c in bounds)
        assert gap>0, (step/2, lower.name, gap)
        gaps[i]=min(gaps[i],gap)
print('Minimum gaps in mm (cover, ridges, waterfront)', [round(x*25,3) for x in gaps])
print('Tower clearance from near ridge in mm',round(clock_gap*25,3))
for f in range(241,322):
    s.frame_set(f)
    if f<=300:
        assert abs(point.rotation_euler.x-1.24)<1e-5
    else:
        assert point.rotation_euler.x<1.24
    if f==300:
        assert s.objects['Ruby peony'].scale.x>.6
def check_arms(wearer,shoulders):
    for part in (wearer+' sleeve mesh',wearer+' mitten'):
        lengths=[]
        for shoulder in shoulders:
            mesh=next(o for o in shoulder.children if o.name.startswith(part))
            lengths.append(sorted((mesh.matrix_world @ v.co - shoulder.matrix_world.translation).length
                                  for v in mesh.data.vertices))
        assert len(lengths[0])==len(lengths[1])
        assert max(abs(a-b) for a,b in zip(*lengths))<1e-5, (f,part)
keeper=s.objects['Keeper sleeve'],s.objects['Lantern arm']
assert keeper[0].location.x>0>keeper[1].location.x
for f in (241,300,311,321,601):
    s.frame_set(f)
    check_arms('Boy',(rest,point))
    check_arms('Keeper',keeper)
    mitten=next(o for o in keeper[1].children if o.name.startswith('Keeper mitten'))
    center=sum((mitten.matrix_world @ v.co for v in mitten.data.vertices),Vector())/len(mitten.data.vertices)
    assert (center-s.objects['Lantern grip'].matrix_world.translation).length<1e-5
    for sleeve,sign in [(point,1),(rest,-1)]:
        for child in sleeve.children:
            transform=sleeve.matrix_local @ child.matrix_local
            assert all(sign*(transform @ v.co).x>0 for v in child.data.vertices)
    if f<=300:
        assert point.rotation_euler.x==rest.rotation_euler.x
    if f>=321:
        assert point.rotation_euler.x<0
print('Matched sleeve and mitten dimensions through the pointing gesture')
for f in (1,73,139,193,241,264,265,321,414,601,664,720):
    s.frame_set(f)
    hinge=s.objects['Cover hinge']
    if f<=73: assert hinge.rotation_euler.x>1.57
    if f>=193: assert abs(hinge.rotation_euler.x)<.001
    if f<=264:
        for o in bpy.data.collections['08  •  Midnight fireworks'].objects:
            if not o.parent:
                assert o.data.energy==0 if o.type=='LIGHT' else o.scale.x==0, o.name
    if f==601: assert s.objects['Gold willow'].scale.x>=1
print('Verified cover, greeting, clock timeline and firework cues')
if sys.argv[-1]=='preview':
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
    from render_scene import configure_device
    configure_device(s,'CUDA')
    s.cycles.samples=5
    s.render.resolution_percentage=23
    for f in [601,133,161,241,287,300,311,321]:
        s.frame_set(f)
        s.render.filepath=str(Path(bpy.data.filepath).parent/f'preview-{f}.png')
        bpy.ops.render.render(write_still=True)
    from flight_tools import aim
    s.camera.data.dof.use_dof=False
    s.camera.data.type='ORTHO'
    s.camera.data.ortho_scale=18
    s.camera.animation_data_clear()
    aim(s.camera,(24,-1,4.5),(0,-1,4.5))
    for f in [133,161,186]:
        s.frame_set(f)
        s.render.filepath=str(Path(bpy.data.filepath).parent/f'preview-side-{f}.png')
        bpy.ops.render.render(write_still=True)

