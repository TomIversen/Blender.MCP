"""Drake desk cradle. Local t runs up the screen, n points toward the viewer."""
import sys, time, math
from pathlib import Path
import bpy, bmesh
import numpy as np
from mathutils import Vector
start=time.perf_counter()
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here.parent/'ember-dragon'),str(here.parent)]
from scene_tools import Stage
import field as f
from field import oval,stroke,region,fuse

WIDTH,DEPTH,CAMERA,HEIGHT=84,13,15,168
ANGLE,LIP,PLUG=65,5,26
SIDE=WIDTH/2+1
GAP=DEPTH+2
C,S=math.cos(math.radians(ANGLE)),math.sin(math.radians(ANGLE))
def horn_mask(x,y,z):
    # Keep the rear wing and its raised ribs behind the horn paint.
    n=-(y+16)*S+(z-46)*C
    return np.maximum.reduce([96-z,abs(y-1)-10,abs(abs(x-70)-14)-7,50-x,np.minimum(3.5-n,70-x)])

if '--repair-wing' in sys.argv:
    s=bpy.context.scene
    assert s.cycles.device=='GPU'
    obj=s.objects['Drake | print only']
    layer=obj.data.color_attributes['Paint'].data
    coords=np.empty((len(layer),3),'f')
    obj.data.vertices.foreach_get('co',coords.ravel())
    x,y,z=coords.T
    old=np.maximum.reduce([96-z,abs(y-1)-10,abs(abs(x-70)-14)-7,50-x])
    new=horn_mask(x,y,z)
    changed=np.flatnonzero((old<.5/1.65)&(new>np.maximum(old,-.5/1.65)))
    assert len(changed)
    for i in changed:
        w=float(np.clip(.5-1.65*new[i],0,1))
        layer[int(i)].color=(*((1-w)*np.array([.037,.236,.207])+w*np.array([.86,.41,.095])),1)
    print('Updated wing vertices',len(changed),coords[changed].min(0),coords[changed].max(0))
    obj.data.update()
    path=Path(bpy.data.filepath).with_name('dragon-phone-stand-generated.blend')
    assert not path.exists()
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
    sys.exit(0)

def pt(x,t,n):
    return (x,-16+C*t-S*n,46+S*t+C*n)

f.step=.54
f.origin=np.array([-97.,-65.,-23.])
f.field=np.full((380,280,330),99.,'f')
def rounded(a,b,c,r):
    return np.sqrt(sum(np.maximum(v+r,0)**2 for v in (a,b,c)))+np.minimum(np.maximum(np.maximum(a,b),c)+r,0)-r

# Split plinth and arched supports under the two seats.
BASE_HEIGHT=12
g,(x,y,z)=region((-68,-52,-4),(90,75,BASE_HEIGHT+5),2)
# Raise the top only. Ease the top rear fillet around the cable exit
# so the rounded edge does not thin the roof at the back.
radius=5-2.5*np.clip((24-abs(x))/14,0,1)*np.clip((y-50)/12,0,1)*np.clip((z-3)/4,0,1)
d=rounded(abs(x-11)-78,abs(y-11)-62,abs(z-(BASE_HEIGHT-5)/2)-(BASE_HEIGHT+5)/2,radius)
fuse(g,d,1)
for side in (-1,1):
    g,(x,y,z)=region((-47,-46,1),(47,53,60),2)
    X=side*x
    fuse(g,rounded(abs(X-(SIDE+PLUG/2)/2)-(SIDE-PLUG/2)/2,
                   abs(y-3+.24*z)-(40-.20*z),abs(z-26)-24,4),1.8)
    g,(x,y,z)=region((-46,-43,26),(46,0,60),2)
    fuse(g,rounded(abs(x*side-28)-14.8,abs(y+22)-14,abs(z-42)-12,3),1.3)
    # Scalloped wing with a broad, flat bearing face.
    g,(x,y,z)=region((-78,-33,9),(78,68,147),2)
    X=side*x
    t=(y+16)*C+(z-46)*S
    n=-(y+16)*S+(z-46)*C
    edge=np.interp(X,[0,10,20,34,47,53,64,70],[0,51,70,78,94,100,77,54])
    hem=np.interp(X,[0,12,34,48,62,72],[0,-25,-27,-6,0,25])
    fuse(g,rounded(np.maximum(10-X,X-68),np.maximum(t-edge,hem-t),abs(n+6)-6,3),1.7)
    def rib(points,k=1.3):
        stroke([(*pt(side*a,b,c),r) for a,b,c,r in points],k)
    rib([(20,-14,-9,8),(35,25,-9,7),(45,62,-8,6),(53,94,-7,5),(58,105,-5,1.3)])
    for a,b in [(12,48),(14,9),(52,-1),(66,21)]:
        rib([(53,93,-10,4),(a*.49+26,(b+93)/2,-12,3.5),(a,b,-11,3)])
    rib([(53,94,-6,5),(66,65,-4,4),(67,27,-4,4),(55,2,-5,5)])
    # Raised outer wing fingers frame the screen.
    rib([(54,94,-4,3),(57,58,0,2.6),(54,28,1,2),(49,10,1,1.6)])
    rib([(54,94,-4,3),(62,58,0,2.4),(63,31,0,1.7)])
    # Guide at each outer edge, well below the buttons.
    rib([(SIDE+4,-5,-4,4),(SIDE+4,13,2,4),(SIDE+4,19,1,4)])
    stroke([(side*30,39,7,11),(side*32,29,39,9),(side*36,18,71,7),(side*40,15,84,5)],3)
    rib([(PLUG/2+5,LIP-5,GAP+4,5),(32,LIP-5,GAP+4,5),(43,-5,GAP+2,6)])
    stroke([(side*41,-30,43,7),(side*47,-29,27,9),(side*45,-17,12,12)],2)

    # Blend the wing strut into its seat without a closing slit.
    stroke([(side*31,11,30,9),(side*34,11,50,8),(side*35,12,64,6)],3)
    # Overlapping scale chevrons on the two tail supports.
    for z0 in (20,29,38):
        stroke([(side*16,-35,z0+4,2.5),(side*28,-37,z0,3.2),(side*40,-35,z0+4,2.5)],1.2)
# The tail curls up around the left shoulder.
stroke([(-22,24,10,11),(-47,19,17,13),(-55,-3,29,11),(-55,-19,46,9),
        (-56,-23,61,7),(-61,-20,72,5),(-60,-15,81,3),(-55,-12,87,1)],3)
for i in range(4):
    stroke([(-55,-18,38+i*8,5),(-66,-15,42+i*8,1)],1)
# Round the recess where the right haunch meets the inner wing support.
stroke([(48,-11,11,8),(48,-11,27,5),(49,-10,34,3)],2.5)
# Seated wyrm, tapering neck, breast plates and toes.
oval((63,13,22),(21,29,21),3)
stroke([(64,6,22,19),(66,-4,43,15),(69,-9,64,13),(70,-11,78,15)],3)
for i in range(5):
    oval((69,-18-i*1.1-.19*i*i,34+i*6),(11-i*.44,5,5),1.55)
for i in range(3):
    oval((57+i*9,-18,14),(6,12,7),1.5)
    stroke([(57+i*9,-25,14,4),(57+i*9,-33,10,1)],1)
for i in range(6):
    stroke([(70,11-i*1.9,38+i*8,5),(71,22-i*2,49+i*8,1)],1.2)
oval((70,-11,81),(20,19,20),3)
oval((70,-27,74),(16,15,11),3)
oval((70,-25,68),(14,12,7),2)
for sign in (-1,1):
    def line(points,k=1,cut=False):
        stroke([(70+sign*a,y,z,r) for a,y,z,r in points],k,cut)
    line([(11,-6,92,7),(14,-2,102,5),(15,4,111,3),(14,10,117,1)],2)
    line([(16,-7,82,6),(22,-1,88,4),(26,6,94,1)],1.5)
    oval((70+sign*10,-26,84),(5.7,5,6.6),.7)
    line([(4,-28,90,1.8),(10,-25,92,2.4),(17,-20,90,1.4)])
    oval((70+sign*7,-40,77),(2.3,3,2.1),.65,True)
    line([(0,-40,69,1),(9,-37,69,1),(14,-32,71,1),(16,-28,73,1.3)],.5,True)
for i in range(3):
    oval((70,-29+i*2.4,88+i*4),(2+i*.4,2.3,2.5),.7)

# Trim the seat, side clearance and cable exit after all organic blends.
g,(x,y,z)=region((-54,-56,17),(54,62,144),1)
t=(y+16)*C+(z-46)*S
n=-(y+16)*S+(z-46)*C
slot=rounded(abs(x)-SIDE-.09,abs(t-65)-65.1,abs(n-GAP/2)-GAP/2-.1,.15)
for corner in (0,GAP):
    slot=np.minimum(slot,np.maximum(abs(x)-SIDE,np.hypot(n-corner,t)-1.35))
slot=np.minimum(slot,np.maximum(np.maximum(abs(x)-SIDE,LIP-t),-n))
fuse(g,slot,.45,True)
g,(x,y,z)=region((-26,-56,-6),(26,5,64),1)
fuse(g,np.maximum(abs(x)-PLUG/2,y+8),1,True)
# Grow the underside into the model below it. The upwind gradient limits
# lateral growth while preserving the wing faces and the 65-degree seat.
local=f.field
X,Y=np.ogrid[1:local.shape[0]-1,1:local.shape[1]-1]
jaw=np.clip((22-abs(f.origin[0]+X*f.step-70))/5,0,1)*np.clip((-14-f.origin[1]-Y*f.step)/6,0,1)
for i in range(local.shape[2]-2,0,-1):
    height=i*f.step+f.origin[2]
    slope=.49 if height<45 else .54
    # Allow a steeper rise only under the muzzle. Keep the tail and seat intact.
    if 40<height<79:
        slope=slope+.39*jaw
    above=local[:,:,i+1]
    inner=above[1:-1,1:-1]
    dx=np.maximum(np.maximum(above[:-2,1:-1],above[2:,1:-1])-inner,0)
    dy=np.maximum(np.maximum(above[1:-1,:-2],above[1:-1,2:])-inner,0)
    layer=local[1:-1,1:-1,i]
    np.minimum(layer,inner+slope*np.hypot(dx,dy),out=layer)

# Cut the raceway last. Inclined shoulders leave a short closing bridge.
g,(x,y,z)=region((-10,-15,-6),(10,81,12),1)
groove=np.maximum(np.maximum(abs(x)-3.5,z-6.3),abs(x)+.74*z-5.02)
fuse(g,groove,.85,True)
np.maximum(f.field,-(f.origin[2]+np.arange(f.field.shape[2])*f.step),out=f.field)
verts,faces=f.mesh()

bpy.ops.wm.read_factory_settings(use_empty=True)
stage=Stage("Drake | print in millimetres")
s=stage.scene
bpy.context.window.scene=s
s.unit_settings.system='METRIC'
s.unit_settings.scale_length=.001
s.unit_settings.length_unit='MILLIMETERS'
clay=stage.mat("Jade scales",(.037,.236,.207),.38,.26)
dragon=stage.mesh("Drake | print only",verts.tolist(),faces.tolist(),clay)
bpy.context.view_layer.objects.active=dragon
dragon.select_set(True)
# Resolve ambiguous cell diagonals at joins and fill sealed air pockets.
dragon.data.remesh_voxel_size=f.step
dragon.data.use_remesh_fix_poles=False
dragon.data.use_remesh_preserve_volume=False
bpy.ops.object.voxel_remesh()
bm=bmesh.new()
bm.from_mesh(dragon.data)
top=max(bm.verts,key=lambda v:v.co.z)
top.tag=True
stack=[top]
while stack:
    v=stack.pop()
    for e in v.link_edges:
        w=e.other_vert(v)
        if not w.tag:
            w.tag=True
            stack.append(w)
bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.tag],context='VERTS')
for _ in range(4):
    bmesh.ops.smooth_vert(bm,verts=list(bm.verts),factor=.63,use_axis_x=True,use_axis_y=True,use_axis_z=True)
for v in bm.verts:
    if v.co.z<.24: v.co.z=0
bmesh.ops.triangulate(bm,faces=list(bm.faces))
bm.to_mesh(dragon.data)
bm.free()
for p in dragon.data.polygons: p.use_smooth=True

# Accents in the painted preview, all a single solid in the STL.
p=np.empty(len(dragon.data.vertices)*3,'f')
dragon.data.vertices.foreach_get("co",p)
x,y,z=p.reshape(-1,3).T
u=abs(x-70)
rgb=np.tile([.037,.236,.207],(len(x),1))
def tint(d,color):
    w=np.clip(.5-1.65*d,0,1)[:,None]
    rgb[:]=rgb*(1-w)+np.array(color)*w
golden=(.86,.41,.095)
tint(abs(z-4)-1,golden)
tint(horn_mask(x,y,z),golden)
tint(np.maximum.reduce([u-12,y+18,-24-.43*(z-32)-y,31-z,z-59]),(.66,.35,.11))
eye=np.sqrt(((u-10)/5.7)**2+((y+26)/5)**2+((z-84)/6.6)**2)
border=np.maximum.reduce([(eye-1.07)*6,y+26.6,79.9-z])
tint(border,(.008,.032,.034))
tint(border+.45,golden)
tint(np.maximum(np.maximum(border+.06,81.5-z),(np.hypot((u-9.5)/3.3,(z-84.8)/3.45)-1)*3),(.003,.006,.012))
tint(np.maximum(y+29,np.hypot(u-8.5,z-86)-1.05),(.99,.98,.85))
colors=dragon.data.color_attributes.new(name='Paint',type='BYTE_COLOR',domain='POINT')
colors.data.foreach_set('color',np.column_stack([rgb,np.ones(len(x))]).astype('f').ravel())
color=clay.node_tree.nodes.new('ShaderNodeVertexColor')
color.layer_name='Paint'
color.location=(-420,160)
clay.node_tree.links.new(color.outputs['Color'],stage.shader(clay).inputs['Base Color'])
stage.group("Fit reference | hide for printing")
case=stage.mat("Graphite",(.032,.042,.062),.31,.65)
glass=stage.mat("Midnight",(.008,.014,.052),.29,.24)
white=stage.mat("Porcelain",(.83,.79,.67),.46)
gold=stage.mat("Apricot",(.99,.49,.135),.5,0,.64)
typeface=stage.mat("Warm white",(.99,.93,.82),.4,0,.75)
def panel(name,w,h,r,lo,hi,mat,mid=HEIGHT/2):
    contour=[]
    for i,(a,b) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
        for q in np.linspace(i*math.pi/2,(i+1)*math.pi/2,12):
            contour.append((a*(w/2-r)+r*math.cos(q),mid+b*(h/2-r)+r*math.sin(q)))
    l=len(contour)
    v=[pt(x,t,n) for n in (lo,hi) for x,t in contour]
    faces=[tuple(reversed(range(l))),tuple(range(l,2*l))]
    faces.extend((i,(i+1)%l,(i+1)%l+l,i+l) for i in range(l))
    return stage.bevel(stage.mesh(name,v,faces,mat),min(.7,(hi-lo)*.32),3)
panel('Case | 84 x 168 x 13',WIDTH,HEIGHT,12,0,DEPTH,case)
panel('Camera clearance | upper 60 mm',WIDTH-3,60,8,DEPTH-CAMERA,0,case,HEIGHT-30)
panel('Glass',WIDTH-5,HEIGHT-5,10,DEPTH,DEPTH+.3,glass)
panel('Sky',WIDTH-10,HEIGHT-10,8,DEPTH+.31,DEPTH+.4,stage.mat('Twilight',(.026,.041,.132),.55,0,.23))
panel('Sensor',25,5,2.5,DEPTH+.42,DEPTH+.6,glass,HEIGHT-11)
def disc(x,t,r,n,mat):
    v=[pt(x+r*math.cos(q),t+r*math.sin(q),n) for q in np.arange(48)*math.pi/24]
    stage.mesh('Orbit',v,[tuple(range(48))],mat)
disc(9,78,19,DEPTH+.45,gold)
rng=np.random.default_rng(17)
for i in range(64):
    x,t=rng.uniform(-34,34),rng.uniform(70,149)
    if (x-9)**2+(t-78)**2>410 and not 107<t<145:
        disc(x,t,rng.uniform(.08,.37),DEPTH+.46,typeface)
for i,(col,heights) in enumerate([
        ((.31,.13,.23),[64,71,68,80,70,72,62,69,76,66,74]),
        ((.107,.064,.19),[72,64,60,62,54,65,60,68,61,58,66]),
        ((.035,.038,.11),[52,55,50,44,45,55,51,49,59,56,52]),
        ((.009,.015,.05),[43,39,37,40,32,36,42,39,45,48,46])]):
    v=[pt(x,t,DEPTH+.5+i*.06) for x,t in zip(np.linspace(-37,37,11),heights)]
    v.extend(pt(x,t,DEPTH+.5+i*.06) for x,t in [(37,14),(34,9),(30,6),(-30,6),(-34,9),(-37,14)])
    stage.mesh("Dusk ridge",v,[tuple(reversed(range(len(v))))],stage.mat('Haze',col,.6,0,.4))
for text,t,size in [('19:42',123,23),('F R I D A Y    /    0 1',140,3.8)]:
    stage.text('Clock',text,pt(0,t,DEPTH+.6),size,typeface,angle=(math.radians(ANGLE),0,0))
panel('Home bar',24,1,.5,DEPTH+.8,DEPTH+.9,typeface,10)
stage.box('USB-C plug',pt(0,-11,DEPTH/2),(13,7,22),white,1.6,rot=(math.radians(ANGLE-90),0,0))
_,y0,z0=pt(0,-24,DEPTH/2)
# Turn back from the plug tangent and run flat through the underside.
R=(z0-2.1)/(1+C)
cord=[pt(0,-18,DEPTH/2)]+[(0,y0+R*(math.sin(a)+S),z0-R*(C+math.cos(a)))
                         for a in np.linspace(math.radians(ANGLE-180),0,80)]
cord.extend([(0,104,2.1),(0,260,2.1)])
stage.tube("Charging cable",cord,2,white)
stage.group("Photography")
stage.box("Backdrop",(0,900,599),(5000,5,1200),stage.mat("Night",(.014,.023,.039),.95),0)
stage.box("Slate",(0,0,-3.06),(30000,30000,6),stage.mat("Blue slate",(.042,.055,.081),.77),0)
stage.world((.18,.21,.31),.42)
for name,pos,power,col,size in [
 ('Key',(-230,-120,310),1950000,(1,.83,.67),220),
 ('Fill',(245,-140,170),970000,(.66,.83,1),165),
 ('Rim',(90,165,230),2100000,(1,.62,.31),140),
 ('Sky',(-170,120,190),1450000,(.46,.8,1),130)]:
    stage.light(name,pos,(10,0,72),power,col,size)
cam=bpy.data.cameras.new("Desk")
s.camera=stage.obj("Desk",cam,location=(189,-420,220))
cam.lens=66
cam.clip_end=24000
s.camera.rotation_euler=(Vector((9,4,97))-s.camera.location).to_track_quat('-Z','Y').to_euler()
s.view_settings.look='AgX - Medium High Contrast'
stage.finish(here.parents[1]/'scenes/dragon-phone-stand/dragon-phone-stand-generated.blend',size=(1600,1600),samples=32)
print('Build seconds',round(time.perf_counter()-start,2))

