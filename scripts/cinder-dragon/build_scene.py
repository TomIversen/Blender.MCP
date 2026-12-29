"""Cinder, a sleeping dragon for upright FDM printing. Dimensions in mm."""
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

f.step=.26
f.origin=np.array([-66.,-61.,-19.])
f.field=np.full((515,480,332),99.,np.float32)

# The back curves round the head. The broad low coil serves as the base.
oval((7,10,13),(34,27,22),3)
oval((-17,12,15),(24,25,21),3)
oval((24,1,11),(19,23,17),3)
# Tuck the far hind leg beneath the lowest folded wing tip.
oval((21,31,5),(13,13,12),2.5)
oval((24,40,3),(6.5,6.5,6),1.5)
oval((-4,-12,9),(30,16,15),2)
def arc(points,k=1,cut=False):
    """Catmull-Rom swept spheres, including a smoothly varying radius."""
    a=np.array([points[0],*points,points[-1]],float)
    path=[]
    for p,q,r,s in zip(a,a[1:],a[2:],a[3:]):
        for t in (0,.25,.5,.75):
            path.append(.5*(2*q+(-p+r)*t+(2*p-5*q+4*r-s)*t*t+(-p+3*q-3*r+s)*t**3))
    stroke([*path,a[-2]],k,cut)

tail=[(17,19,13,16),(33,15,12,14),(42,3,10,12),(42,-11,9,11),
      (34,-24,8,10),(19,-32,7,9),(3,-35,6,8),(-10,-38,5,6.6),
      (-21,-42,4,5),(-29,-41,3,3.8),(-35,-37,2,1.6)]
arc(tail,1.5)
# Tail scutes taper into a leaf-shaped tip.
for i,(x,y,z,r) in enumerate(tail[2:9]):
    dx,dy=np.subtract(tail[i+3][:2],(x,y))
    a=math.atan2(dy,dx)
    u,v=math.cos(a),math.sin(a)
    for offset in (0,.42):
        X,Y=x+offset*dx,y+offset*dy
        h=z+r-offset*2
        stroke([(X,Y,h-1,r*.42),(X+u*r*.32,Y+v*r*.32,h+4-i*.38,1.28)],.8)
        for sign in (-1,1):
            oval((X-sign*v*r*.61,Y+sign*u*r*.61,h-r*.24),(r*.27,r*.27,r*.19),.6)
arc([(-22,-41,5,3.8),(-29,-43,4,5.2),(-37,-40,3,3.3),(-41,-36,2,1.4)],.9)

# Folded wing mantle. Long ridges radiate from each wing's wrist.
for side in (1,-1):
    def pt(x,y,z,r):
        return (x,12+side*y,z,r)
    def rib(rows,k=.9):
        arc([pt(*row) for row in rows],k)
    rib([(-14,5,27,8),(-1,7,35,8),(12,9,37,6),(26,9,33,4.5),(38,9,24,1.6)],1.5)
    for i in range(4):
        rib([(-7,10,31,6),(2,13+i*2,34-i*1.5,6),
             (15,14+i*3.6,33-i*3,5),(28-i*2,13+i*4.7,28-i*3.7,4),
             (39-i*4.8,10+i*6.3,19-i*2.7,1.6)],1.5)
    for i in range(4):
        rib([(-6,10,36,3),(3,13+i*2.45,40.7-i*1.58,2.2),
             (15,14+i*4.3,38.5-i*3,2),(28-i*2,14+i*5.5,32.5-i*3.7,1.85),
             (38-i*4.8,10+i*7.2,21-i*2.7,1.35)],.62)
    rib([(-16,6,27,6),(-9,10,36,5),(-3,12,42,3.3),(-1,12,46,1.3)],1)
for x,h in [(-22,35),(-14,36),(-6,38),(2,40),(10,41),(18,39),(25,35),(31,30)]:
    stroke([(x,12,h-5,5),(x+3,12,h+4,1.4)],1.3)

# Head resting on two forepaws
cx=-22
for sign in (-1,1):
    x=cx+sign*16
    oval((x,-17,7),(10,13,10),1.8)
    for j in (-1,0,1):
        oval((x+j*4.9,-27+abs(j)*1.5,5),(3.5,6.7,5.5),.65)
        oval((x+j*4.9,-32+abs(j)*1.5,4),(2.1,3.1,3.2),.55)
oval((cx,-9,22),(23,20,20),2.7)
oval((cx,-25,15),(15,14,10),2.3)
oval((cx,-30,17),(14,10,7.7),2.2)
for side in (-1,1):
    def line(rows,k=.65,cut=False):
        arc([(cx+side*x,y,z,r) for x,y,z,r in rows],k,cut)
    def scale(x,y,z,r,k=.8,cut=False,tilt=0):
        oval((cx+side*x,y,z),r,k,cut,tilt*side)
    scale(15,-18,20,(8,9,9),1.6)
    # Curved closed eyelids and fine engraved lash line.
    scale(12,-23,27,(7.6,5.4,6.4),1.1)
    line([(5,-25,32,1.65),(10,-23.5,34,2),(15,-20,34.5,2.1),(20,-14,33,1.3)],.85)
    line([(5,-26,27,.86),(8,-27.5,25.9,.95),(12,-28.2,25.3,1.08),
          (16,-27.4,25.9,1.04),(19,-24.6,27.4,.95),(21,-22,28,.65)],.32,True)
    scale(6.6,-36,20,(4.1,3.3,3.6),1)
    scale(6.7,-38.3,21.7,(1.85,2.2,2.3),.5,True)
    line([(0,-39,14,.95),(6,-38,14.1,1),(11,-35,14.6,1),
          (14,-30,15.2,1.05),(16,-26,16.7,1.1)],.4,True)
    # Short upswept ears and spiralling, fluted horns
    line([(17,-7,27,7),(23,-4,31,5.2),(27,1,37,1.55)],1.3)
    line([(21,-10,29,1.6),(24,-7,32,1.6),(26,-3,35,.95)],.5,True)
    line([(12,-5,36,6.9),(15,-2,43,5.7),(16,3,50,4.2),(14,8,56,2.8),(11,11,60,1.45)],1)
    for x,y,z,r in [(14,-3,41,6.5),(15.7,0,46,5.65),(15.8,3.5,51,4.6),(14,7,55,3.6)]:
        scale(x,y,z,(r,r,2.6),.55)
    for x,y,z,r in [(17,-26,21,1.55),(20,-24,22,1.38),(19,-24,19,1.18),(5,-19,39,2.6)]:
        scale(x,y,z,(r,r,r),.58)
for y,z,r in [(-23,35,2.6),(-17,39,3.6),(-10,41,4.3),(-3,41,4.2),(4,39,4)]:
    stroke([(cx,y,z-1,r),(cx,y+2.3,z+3,1.25)],1)

# Extend unsupported contours downwards. An upwind erosion of each upper
# slice limits outward growth while preserving ridges on the top surface.
grid=f.field
for i in range(grid.shape[2]-2,69,-1):
    layer=grid[:,:,i+1]
    p=layer[1:-1,1:-1]
    dx=np.maximum(np.maximum(layer[:-2,1:-1],layer[2:,1:-1])-p,0)
    dy=np.maximum(np.maximum(layer[1:-1,:-2],layer[1:-1,2:])-p,0)
    supported=p+.58*np.hypot(dx,dy)
    current=grid[1:-1,1:-1,i]
    np.minimum(current,supported,out=current)
np.maximum(grid,-(f.origin[2]+f.step*np.arange(grid.shape[2])),out=grid)
verts,faces=mesh()
print('Surface nets',len(verts),len(faces),flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
stage=Stage("Cinder | print in millimetres")
s=stage.scene
bpy.context.window.scene=s
s.unit_settings.system='METRIC'
s.unit_settings.scale_length=.001
s.unit_settings.length_unit='MILLIMETERS'
clay=stage.mat("Satin clay",(.54,.175,.064),.45,.14)
dragon=stage.mesh("Cinder | print only",verts.tolist(),faces.tolist(),clay)
bpy.context.view_layer.objects.active=dragon
dragon.select_set(True)
# Resolve ambiguous cell diagonals at joins and fill sealed air pockets.
dragon.data.remesh_voxel_size=.26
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
stage.mesh("Studio floor",[(-4000,-4000,-.06),(4000,-4000,-.06),(4000,4000,-.06),(-4000,4000,-.06)],[(0,1,2,3)],ground)
s.world=bpy.data.worlds.new('Sky')
s.world.color=(.2,.23,.29)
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
s.camera=stage.obj("Portrait",cam,location=(59,-219,187))
cam.lens=73
cam.clip_end=6000
aim(s.camera,(0,-2,19))
s.view_settings.look='AgX - Medium High Contrast'
stage.finish(here.parents[1]/'scenes/cinder-dragon/cinder-dragon-generated.blend',size=(1600,1600),samples=32)
print('Build seconds',round(time.perf_counter()-start,2))

