"""Gale, a dragon braking on a basalt outcrop for upright FDM printing. Dimensions in mm."""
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


f.step=.36
f.origin=np.array([-97.,-67.,-7.])
f.field=np.full((540,340,430),99.,np.float32)

# Turned foot and uneven basalt columns lock both ankles onto the plinth.
g,(X,Y,Z)=f.region((-35,-35,-1),(35,35,8),.6)
radius=np.interp(Z.ravel(),[0,1,3,4,5,6.2,7],[32.6,33.6,33.6,32,32,32.5,31]).reshape(Z.shape)
f.fuse(g,np.maximum(np.hypot(X,Y)-radius,Z-7),.6)
for i in range(-2,3):
    for j in range(-2,3):
        x=10.4*i+5.2*(j%2)
        y=9*j
        if math.hypot(x,y)>25.5: continue
        h=12+2.6*math.sin(i*3+j*4)+2.3*math.cos(i*2-j)
        if abs(x)>6 and abs(x)<21 and -19<y<9:
            h=14 if x<0 else 11
        g,(X,Y,Z)=f.region((x-7,y-7,4),(x+7,y+7,19),.55)
        u,v=abs(X-x),abs(Y-y)
        d=np.maximum(u,.5*u+.866*v)-4.85
        f.fuse(g,np.maximum(np.maximum(d,5-Z),Z-h+.12*(X-x))-.53,.55)
np.maximum(f.field,-(f.origin[2]+f.step*np.arange(f.field.shape[2])),out=f.field)

# The tail is the third load path between pelvis and base.
arc([(0,5,43,10),(0,15,34,8),(-3,22,22,6.7),(3,25,12,5.5),
     (17,20,11,5),(26,11,14,4.6),(32,4,21,4),(37,1,31,3.35),
     (44,3,37,2.7),(52,8,39,1.55)],1.2)
stroke([(41,2,34,2.6),(46,4,38,4.4),(53,9,44,1.35)],1)
for x,y,z in [(3,29,14),(15,24,13),(25,16,17),(32,10,21),(37,6,29)]:
    stroke([(x,y-2,z,2.6),(x+2,y+2,z+3,1.18)],.8)

# Lifted sternum, flexed neck and overlapping ventral plates.
arc([(0,4,41,12.7),(0,2,53,12),(0,-2,65,15),(0,-6,74,11),
     (0,-10,81,9),(0,-19,85,9.3),(0,-25,85,10)],2.1)
for y,z,w in [(-8,42,7),(-9,47,8),(-11,52,8.5),(-13,57,9),
              (-15.5,62,10),(-16.5,67,10),(-16,72,8),(-17,77,7)]:
    oval((0,y,z),(w,3,4),.72)
for y,z,r in [(16,41,3),(15,49,3.3),(15,57,4),(13,65,4.3),(9,73,4),(4,80,3.6),(-2,86,3)]:
    stroke([(0,y-2,z,r),(0,y+4,z+6,1.35)],.9)

# Shallow, wind-filled membranes. Each ray follows the same curved surface.
outline=[(9,48),(13,66),(25,79),(35,104),(40,112),(50,117),(66,128),
         (80,137),(84,138),(77,125),(74,117),(74,112),(80,105),
         (70,102),(64,98),(61,92),(61,87),(65,82),
         (54,79),(49,76),(45,71),(44,67),(46,62),
         (36,61),(31,59),(27,55),(24,51),(23,46),(16,49)]
def sweep(x,z):
    return 10+.20*x-.24*(z-65)+4*np.sin((x-12)*.085)
def membrane(side):
    g,(X,Y,Z)=f.region((min(side*5,side*88),-6,39),(max(side*5,side*88),40,142),1.6)
    X=side*X
    d=1e6
    inside=False
    for (x,z),(a,b) in zip(outline,outline[1:]+outline[:1]):
        u,v=a-x,b-z
        t=np.clip(((X-x)*u+(Z-z)*v)/(u*u+v*v),0,1)
        d=np.minimum(d,(X-x-u*t)**2+(Z-z-v*t)**2)
        if v:
            inside=inside^(((Z>z)!=(Z>b)) & (X<x+u*(Z-z)/v))
    d=np.where(inside,-1.,1.)*np.sqrt(d)
    depth=abs(Y-sweep(X,Z))-.54
    sdf=np.hypot(np.maximum(d,0),np.maximum(depth,0))+np.minimum(np.maximum(d,depth),0)
    f.fuse(g,sdf-1.15,1.25)

for side in (-1,1):
    def line(rows,k=.68,cut=False):
        arc([(side*x,y,z,r) for x,y,z,r in rows],k,cut)
    def ball(x,y,z,r,k=.8,cut=False,tilt=0):
        oval((side*x,y,z),r,k,cut,tilt*side)
    # Staggered legs with pronounced hocks and gripping toes
    dz=3 if side<0 else 0
    dy=3 if side>0 else -1
    line([(8,4,44,8.6),(15,-3,35+dz,7),(17,3+dy,26+dz,5.5),
          (15,-4+dy,15+dz,5.3),(15,-11+dy,13+dz,5)],1.4)
    ball(15,-9+dy,13+dz,(7.7,8,4.6),1)
    for j in (-1,0,1):
        x=15+j*4.8
        line([(15+3*j,-11+dy,14+dz,3.3),(x,-17+dy+abs(j),14+dz,2.9),
              (x+j,-21+dy+abs(j),11+dz,1.45)],.55)
    for z,y in [(34,-9),(30,-6),(26,-3)]:
        ball(16,y+dy,z+dz,(4,2.4,3.2),1)
    # Forelegs reach forward, wrist curled, claws open
    lift=5 if side==1 else 0
    line([(10,-5,65,6.8),(18,-8,59,5.2),(23,-16,55+lift,4.4),
          (26,-25,53+lift,3.8),(28,-31,50+lift,4.4)],1.2)
    for j in (-1,0,1):
        line([(28+2*j,-31,50+lift,2.6),(28+4*j,-35+abs(j),48+lift,2.05),
              (27+4.7*j,-37+abs(j),44+lift+abs(j),1.15)],.58)
    line([(25,-31,51+lift,2.1),(22,-34,49+lift,1.45)],.8)
    line([(20,-10,57,3.2),(25,-6,59,1.35)],.8)
    # Braking wings and thumb hook
    membrane(side)
    line([(9,1,64,7),(19,10,70,6),(27,15,80,5),
          (34,11,98,4),(40,8,111,3.75),(39,5,118,2.4),(36,2,121,1.35)],1.4)
    line([(8,6,49,6),(14,13,55,5),(20,16,63,4)],1.3)
    for ray in [[(40,111),(52,118),(68,130),(84,138)],
                [(40,111),(55,112),(67,109),(80,105)],
                [(40,111),(50,102),(58,90),(65,82)],
                [(40,111),(42,94),(42,75),(46,62)],
                [(38,105),(32,84),(26,64),(23,46)]]:
        line([(x,sweep(x,z)-.75,z,3.25-.55*i) for i,(x,z) in enumerate(ray)],.8)

# Angular skull, heavy orbital ridges and a downturned snout
oval((0,-27,88),(15.6,15.5,13.8),2.2)
oval((0,-39,81),(10,12,5.9),1.5)
arc([(0,-32,87,9),(0,-41,84,7.8),(0,-48,82,6.8)],1.2)
for side in (-1,1):
    ball(10,-32,84,(6.8,9,6.9),1.1)
    ball(9,-39.6,90,(6.3,4.6,5.3),1,True,.25)
    ball(9,-38,89.9,(4.85,4.3,3.95),1,False,.25)
    ball(8.45,-42,90,(1.32,1.4,3),.36,True)
    line([(3,-41,92,2),(8,-39,94,2.55),(14,-34,95,2.6),(18,-26,98,1.35)],.9)
    line([(6,-40,86,1.45),(12,-38,86,1.65),(16,-33,88,1.35)],.65)
    ball(5,-49,83,(4.7,5,4.9),1)
    ball(5,-52.5,85,(2,2,1.95),.5,True)
    line([(0,-54,79,1.02),(6,-51.8,79,1.18),(9,-46,79.8,1.12),
          (11,-40.5,81,1.12),(15,-38.5,83,.98)],.45,True)
    # Stout swept horns and paired cheek spines
    line([(9,-24,96,5.4),(13,-19,102,4.5),(15,-12,108,3.5),
          (15,-5,111,2.45),(13,2,116,1.3)],1.1)
    for x,y,z,r in [(12,-20,101,5.25),(14,-16,105,4.55),(15,-11,109,3.65)]:
        ball(x,y,z,(r,r,2.55),.65)
    for i in range(3):
        line([(12,-28,90-i*4,4),(17,-23,92-i*4.3,3.1),
              (21-i,-16,97-i*5.4,1.25)],.9)
    for x,y,z in [(13,-35,85),(14,-33,83),(15,-31,86),(13,-35,88)]:
        ball(x,y,z,(1.6,1.6,1.6),.42)
for y,z,r in [(-42,90,2.3),(-37,96,2.8),(-31,99,3.3),(-24,100,3.5),(-17,98,3)]:
    stroke([(0,y,z-1,r),(0,y+3,z+4,1.2)],.72)
verts,faces=mesh()
# Lean into the landing, leaving the feet and plinth in their print plane.
verts[:,1]-=.24*np.clip(verts[:,2]-29,0,57)
print('Surface nets',len(verts),len(faces),flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
stage=Stage("Gale | print in millimetres")
s=stage.scene
bpy.context.window.scene=s
s.unit_settings.system='METRIC'
s.unit_settings.scale_length=.001
s.unit_settings.length_unit='MILLIMETERS'
bronze=stage.mat("Satin bronze",(.41,.215,.084),.36,.53)
dragon=stage.mesh("Gale | print only",verts.tolist(),faces.tolist(),bronze)
bpy.context.view_layer.objects.active=dragon
dragon.select_set(True)
# Resolve ambiguous cell diagonals at joins and fill sealed air pockets.
dragon.data.remesh_voxel_size=.36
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
stage.group("Photography | excluded from STL")
ground=stage.mat("Slate",(.028,.041,.062),.8)
profile=[(-1500,-.06)]+[(260+240*math.sin(t),239.94-240*math.cos(t))
                        for t in np.linspace(0,math.pi/2,40)]+[(500,1400)]
wall=stage.mesh("Studio sweep",[(x,y,z) for y,z in profile for x in (-2000,2000)],
                [(i,i+1,i+3,i+2) for i in range(0,2*len(profile)-2,2)],ground)
for face in wall.data.polygons: face.use_smooth=True
s.world=bpy.data.worlds.new('Sky')
s.world.color=(.2,.23,.29)
def aim(o,at=(0,0,49)):
    o.rotation_euler=(Vector(at)-o.location).to_track_quat('-Z','Y').to_euler()
for name,loc,power,size,color in [
        ('Softbox',(-110,-130,210),690000,110,(1,.83,.63)),
        ('Fill',(110,-80,95),360000,85,(.58,.81,1)),
        ('Amber edge',(70,110,190),800000,76,(1,.61,.31)),
        ('Back wash',(-100,90,100),240000,88,(.47,.78,1))]:
    lamp=bpy.data.lights.new(name,'AREA')
    lamp.energy=power
    lamp.shape='DISK'
    lamp.size=size
    lamp.color=color
    aim(stage.obj(name,lamp,location=loc))
cam=bpy.data.cameras.new("Portrait")
s.camera=stage.obj("Portrait",cam,location=(155,-385,156))
cam.lens=74
cam.clip_end=30000
aim(s.camera,(7,-11,68))
s.view_settings.look='AgX - Medium High Contrast'
stage.finish(here.parents[1]/'scenes/gale-dragon/gale-dragon-generated.blend',size=(1800,1600),samples=32)
print('Build seconds',round(time.perf_counter()-start,2))
