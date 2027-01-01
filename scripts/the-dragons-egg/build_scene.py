"""Pip, a hatching dragon for upright FDM printing. Dimensions in mm."""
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
from field import oval, stroke, mesh

def arc(points,k=1,cut=False):
    """Catmull-Rom swept spheres, including a smoothly varying radius."""
    a=np.array([points[0],*points,points[-1]],float)
    path=[]
    for p,q,r,s in zip(a,a[1:],a[2:],a[3:]):
        for t in (0,.25,.5,.75):
            path.append(.5*(2*q+(-p+r)*t+(2*p-5*q+4*r-s)*t*t+(-p+3*q-3*r+s)*t**3))
    stroke([*path,a[-2]],k,cut)


f.step=.25
f.origin=np.array([-48.,-56.,-3.])
f.field=np.full((385,410,452),99.,np.float32)
grid=f.field
# Build separate distance fields so the preview can show a painted finish.
def snapshot():
    global grid
    solid=grid
    f.field=grid=np.full_like(solid,99.)
    return solid

# A filled core sits back from the broken rim. No unsupported hollow roof.
oval((0,0,46),(33,32,31),2)
oval((0,-10,64),(26.7,23,23.3),2.6)
oval((0,-27,53),(15.5,14.5,8.6),1.5)
oval((0,-31,57),(16,13,9.2),1.8)
for side in (-1,1):
    def line(rows,k=.65,cut=False):
        arc([(side*x,y,z,r) for x,y,z,r in rows],k,cut)
    def ball(x,y,z,r,k=.8,cut=False,tilt=0):
        oval((side*x,y,z),r,k,cut,tilt*side)
    ball(16,-20,59,(9.4,9,8.5),2)
    ball(7.2,-39,59,(4.4,4.1,4.35),1)
    ball(7.5,-42.3,60.6,(2.25,2.7,2.32),.5,True)
    line([(0,-42.5,53.2,1.06),(6,-41.5,53.3,1.1),(12,-38,54,1.1),
          (15,-34,55.4,1.05),(16,-30,56.5,1.1)],.35,True)
    # Small outward pointing ears with curled rims
    line([(21,-8,63,7.2),(27,-7,70,5.6),(32,-3,77,3.1),(34,1,81,1.4)],1.4)
    line([(25,-13,68,2.1),(29,-10,73,1.95),(32,-6,77,1.18)],.5,True)
    # The near eye is open. The far eyelid is still scrunched shut.
    if side==1:
        ball(12,-28.2,69,(9,5.9,9.3),1.25,True)
        ball(12,-27,68.8,(7.7,7.4,8.1),.85)
        line([(5,-30.6,70,1.28),(8,-29,75,1.46),(14,-26.5,76.8,1.6),
              (19,-24,73,1.42),(20,-23.3,68,1.24)],.65)
        ball(11.2,-33.6,69,(4.65,1.7,5.7),.34)
        ball(10,-35,71.5,(1.46,1,1.6),.38)
    else:
        ball(12,-26.7,68,(8.3,5.8,6.8),1)
        line([(5,-30,68,.85),(9,-31.8,66.9,1),(13,-32.2,66.8,1.1),
              (17,-31,67.7,1.06),(20,-27,70,1)],.35,True)
    line([(5,-29.5,76,1.5),(10,-26,79.3,2.1),(16,-22,79,2),(21,-16,76,1.45)],1.2)
    for x,y,z,r in [(20,-28,61,1.52),(22,-26.3,59,1.4),(19,-28.5,58,1.35)]:
        ball(x,y,z,(r,r,r),.56)
    # Two three-toed paws curl over the broken shell.
    dz=1 if side>0 else -2
    line([(20,-17,47,7.4),(23,-26,49+dz,6),(23,-32,48+dz,5.8)],1.25)
    for j in (-1,0,1):
        x=23+j*4.1
        line([(23+j*3,-30+j*2,50+dz,3.1),(x,-34+j*2.45,48+dz,3.05),
              (x,-35+j*2.5,44+dz+abs(j),2.5)],.55)
for x,y,z,r in [(0,-32,72,2.3),(0,-29,76,2.65),(-4,-29,74,1.7),(4,-29,74,1.7)]:
    oval((x,y,z),(r,r*.78,r*1.05),.63)
skin=snapshot()
for side in (-1,1):
    dz=1 if side>0 else -2
    line([(15,-7,79,6.8),(18,-5,86,5.55),(19,-1,92,4),(18,4,98,2.65),(16,7,101,1.5)],.94)
    for x,y,z,r in [(17,-6,85,6.25),(18.8,-3,90,5.1),(18.9,1,95,3.8)]:
        ball(x,y,z,(r,r,2.22),.62)
    for j in (-1,0,1):
        x=23+j*4.1
        line([(x,-36+j*2.5,45+dz+abs(j),2.05),(x,-35.3+j*2.5,42+dz+abs(j),1.55),(x,-32+j*2.5,39+dz+abs(j),1.34)],.45)
horn=snapshot()

# Staggered angular fracture line around a tapered ovoid
def radius(z):
    return 39*np.sqrt(np.maximum(0,1-((z-37)/48)**2))*(1-.0045*(z-37))
angles=[-180,-159,-144,-129,-108,-94,-79,-63,-50,-40,-30,-22,-14,-3,8,16,24,36,48,55,67,80,89,110,124,139,155,170,180]
heights=[74,82,67,76,61,72,51,62,43,48,41,51,43,46,40,50,43,48,44,57,51,66,56,69,62,79,69,79,74]
X,Y,Z=np.ix_(*(np.arange(n,dtype='f')*f.step+p for n,p in zip(grid.shape,f.origin.tolist())))
angle=np.degrees(np.arctan2(X,-Y))
edge=np.interp(angle,angles,heights).astype('f')
rho=np.hypot(X,Y)
for i,z in enumerate(Z.ravel()):
    radial=rho-float(radius(z))
    limit=(z-edge)*.55
    grid[:,:,i]=((np.maximum(radial,limit))).squeeze()
    if z>85: grid[:,:,i]=99
# Crazing follows the shell surface. Tapering cuts leave the base continuous.
def crack(points):
    pts=[]
    for (a,z,r),(b,h,q) in zip(points,points[1:]):
        for t in np.arange(0.,1.,.2):
            theta=math.radians(a+(b-a)*t)
            v=z+(h-z)*t
            R=radius(v)-.16
            pts.append((R*math.sin(theta),-R*math.cos(theta),v,r+(q-r)*t))
    stroke(pts,.23,True)
crack([(8,42,1.36),(16,34,1.3),(9,31,1.22),(18,24,1.14),(12,20,1.1),(24,10,1),(20,1,.76)])
crack([(18,24,1.04),(29,26,.93),(33,21,.86),(43,19,.52)])
crack([(-50,46,1.26),(-42,36,1.15),(-51,31,1),(-45,23,.83),(-53,18,.53)])
crack([(67,54,1.34),(76,42,1.13),(68,39,.98),(79,29,.76),(76,20,.5)])
crack([(124,66,1.4),(132,56,1.15),(128,49,1.1),(146,33,.72)])
crack([(-144,69,1.36),(-130,58,1.18),(-137,49,1),(-124,38,.7)])
# A little tilted crown of shell, with a second zigzag edge.
g,(u,v,w)=f.region((-18,-30,74),(15,3,98),1)
u=u+2
v=v+13
theta=np.degrees(np.arctan2(u,-v))
lip=np.interp(theta,[-180,-140,-112,-85,-61,-35,-14,11,34,55,73,105,142,180],
              [84,87,82,85,81,86,81,85,80,84,82,86,81,84])
g[:]=np.minimum(g,np.maximum((np.sqrt((u/14.5)**2+(v/15)**2+((w-80-.2*u)/13.5)**2)-1)*13,.6*(lip+.2*u-w)))
for sign in (-1,1):
    # Round the lip beneath the innermost nail into the body of the egg.
    oval((sign*19,-32.4,38),(4.1,4.3,6),2.2)
shell=grid.copy()
np.minimum(grid,skin,out=grid)
np.minimum(grid,horn,out=grid)
def painted_surface(dragon,skin,shell,horn):
    # The continuous paint layer follows the sculpt. The STL is colourless.
    coords=np.empty(len(dragon.data.vertices)*3,dtype='f')
    dragon.data.vertices.foreach_get('co',coords)
    xyz=coords.reshape(-1,3)
    x,y,z=xyz.T
    def sample(volume):
        p=(xyz-f.origin)/f.step
        pos=p.astype(int)
        frac=p-pos
        values=np.zeros(len(x))
        for offset in np.ndindex(2,2,2):
            w=np.prod(np.where(offset,frac,1-frac),axis=1)
            values+=volume[tuple((pos+offset).T)]*w
        return values
    dist=np.stack([sample(skin),sample(shell),sample(horn)],axis=1)
    weights=np.exp(-8*(dist-dist.min(axis=1)[:,None]))
    rgb=weights@np.array([[.024,.275,.239],[.88,.66,.39],[.79,.29,.045]])/weights.sum(axis=1)[:,None]
    def paint(d,c):
        w=np.clip(.5-d*12,0,1)[:,None]
        rgb[:]=rgb*(1-w)+np.array(c)*w
    # Paint the eye in 3D. A projected ellipse also hits the muzzle below it.
    eye=((x-12)/7.7)**2+((y+27)/7.4)**2+((z-68.8)/8.1)**2
    pupil=((x-11.2)/4.65)**2+((y+33.6)/1.7)**2+((z-69)/5.7)**2
    glint=((x-10)/1.46)**2+((y+35)/1.)**2+((z-71.5)/1.6)**2
    iris=np.maximum.reduce([(eye-1.06)*3,y+27.6,63.1-z])
    # Keep the sclera and glint within the raised eye, away from the muzzle.
    iris=np.minimum(iris,np.maximum.reduce([((x-12)/7.22)**2+((z-69.4)/6.64)**2-1,
                                           y+27.9,-y-33.25,63.5-z]))
    paint(iris-.12,(.047,.017,.009))
    paint(iris,(.68,.242,.029))
    paint(np.minimum(np.maximum(pupil-1.08,y+31.8),glint-1.72),(.005,.009,.016))
    paint(glint-1.11,(.99,.96,.84))
    # Nail beds end on each individual toe. Fade the structural roots into
    # the shell instead of painting the complete buried sweep gold.
    u=np.abs(x)
    dz=np.where(x>0,1,-2)
    nails=(z<54)&(u>15)&(u<31)&(y<-25)
    j=np.clip(np.rint((u-23)/4.1),-1,1)
    a=u-23-4.1*j
    b=z-45-dz-np.abs(j)
    tip=(a/np.clip(1.59+.23*(b+1),.36,1.68))**2+((b+1.0)/3.43)**2
    toe=np.maximum.reduce([tip-1,y+36.3-2.5*j,-b-4.4])
    w=np.clip(.5-toe*5,0,1)[:,None]
    ratio=np.clip(.5+(dist[:,1]-dist[:,0])*1.4,0,1)[:,None]
    base=ratio*np.array([.024,.275,.239])+(1-ratio)*np.array([.88,.66,.39])
    rgb[nails]=(base*(1-w)+w*np.array([.85,.52,.235]))[nails]
    if '--short-claws' in sys.argv:
        # Wrap the colour around the end of each digit, following its tilt.
        depth=y+35-2.5*j
        rim=np.maximum(b+.78+.22*depth+.46*a*a,np.abs(a)-1.45-.16*b)
        cap=np.clip(.5-1.65*rim,0,1)[:,None]*ratio
        rgb[nails]=(base+cap*(np.array([.97,.61,.295])-base))[nails]
    return np.column_stack([rgb,np.ones(len(x))]).astype('f').ravel(), np.where((iris<.03)|(pupil<1.1)|(glint<1.12),.21,.48).astype('f')

if '--repaint' in sys.argv:
    # Change only the two point attributes in an existing saved scene.
    dragon=bpy.context.scene.objects['Pip | print only']
    paint,finish=painted_surface(dragon,skin,shell,horn)
    dragon.data.color_attributes['Paint'].data.foreach_set('color',paint)
    dragon.data.attributes['Finish'].data.foreach_set('value',finish)
    dragon.data.update()
    path=Path(bpy.data.filepath).with_name('the-dragons-egg-generated.blend')
    assert not path.exists()
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
    print('Repaint seconds',round(time.perf_counter()-start,2))
    sys.exit(0)

# Extend unsupported contours downwards. An upwind erosion of each upper
# slice limits outward growth while preserving ridges on the top surface.
grid=f.field
for i in range(grid.shape[2]-2,8,-1):
    layer=grid[:,:,i+1]
    p=layer[1:-1,1:-1]
    dx=np.maximum(np.maximum(layer[:-2,1:-1],layer[2:,1:-1])-p,0)
    dy=np.maximum(np.maximum(layer[1:-1,:-2],layer[1:-1,2:])-p,0)
    supported=p+.49*np.hypot(dx,dy)
    current=grid[1:-1,1:-1,i]
    np.minimum(current,supported,out=current)
np.maximum(grid,-(f.origin[2]+f.step*np.arange(grid.shape[2])),out=grid)
verts,faces=mesh()
print('Surface nets',len(verts),len(faces),flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
stage=Stage("Pip | print in millimetres")
s=stage.scene
bpy.context.window.scene=s
s.unit_settings.system='METRIC'
s.unit_settings.scale_length=.001
s.unit_settings.length_unit='MILLIMETERS'
clay=stage.mat("Jade scales",(.033,.30,.264),.46,.06)
dragon=stage.mesh("Pip | print only",verts.tolist(),faces.tolist(),clay)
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
    if v.co.z<.12: v.co.z=0
bmesh.ops.triangulate(bm,faces=list(bm.faces))
bm.to_mesh(dragon.data)
bm.free()
for p in dragon.data.polygons: p.use_smooth=True
paint,finish=painted_surface(dragon,skin,shell,horn)
colors=dragon.data.color_attributes.new(name='Paint',type='BYTE_COLOR',domain='POINT')
colors.data.foreach_set('color',paint)
nodes=clay.node_tree.nodes
color=nodes.new('ShaderNodeVertexColor')
color.layer_name='Paint'
color.location=(-420,160)
clay.node_tree.links.new(color.outputs['Color'],stage.shader(clay).inputs['Base Color'])
gloss=dragon.data.attributes.new('Finish','FLOAT','POINT')
gloss.data.foreach_set('value',finish)
rough=nodes.new('ShaderNodeAttribute')
rough.attribute_name='Finish'
rough.location=(-420,-80)
clay.node_tree.links.new(rough.outputs['Fac'],stage.shader(clay).inputs['Roughness'])
stage.group("Photography | excluded from STL")
ground=stage.mat("Slate",(.028,.041,.062),.8)
profile=[(-1200,-.06)]+[(100+160*math.sin(t),159.94-160*math.cos(t))
                       for t in np.linspace(0,math.pi/2,36)]+[(260,1200)]
wall=stage.mesh("Studio sweep",[(x,y,z) for y,z in profile for x in (-1600,1600)],
                [(i,i+1,i+3,i+2) for i in range(0,2*len(profile)-2,2)],ground)
for face in wall.data.polygons: face.use_smooth=True
s.world=bpy.data.worlds.new('Sky')
s.world.color=(.009,.013,.021)
def aim(o,at=(0,0,49)):
    o.rotation_euler=(Vector(at)-o.location).to_track_quat('-Z','Y').to_euler()
for name,loc,power,size,color in [
        ('Softbox',(-90,-120,178),480000,110,(1,.83,.63)),
        ('Fill',(110,-80,95),170000,85,(.58,.81,1)),
        ('Amber edge',(60,85,145),640000,76,(1,.61,.31)),
        ('Back wash',(-100,90,100),240000,88,(.47,.78,1))]:
    lamp=bpy.data.lights.new(name,'AREA')
    lamp.energy=power
    lamp.shape='DISK'
    lamp.size=size
    lamp.color=color
    aim(stage.obj(name,lamp,location=loc))
cam=bpy.data.cameras.new("Portrait")
s.camera=stage.obj("Portrait",cam,location=(42,-239,73))
cam.lens=66
cam.clip_end=20000
aim(s.camera,(0,-3,50))
s.view_settings.look='AgX - Medium High Contrast'
stage.finish(here.parents[1]/'scenes/the-dragons-egg/the-dragons-egg-generated.blend',size=(1600,1600),samples=32)
print('Build seconds',round(time.perf_counter()-start,2))
