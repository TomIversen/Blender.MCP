"""Ember, a seated hatchling. All sculpt coordinates are millimetres."""
import sys,time,math
from pathlib import Path
import bpy,bmesh
from mathutils import Vector
start=time.perf_counter()
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here),str(here.parent)]
from scene_tools import Stage
from field import oval,stroke,wing,pedestal,mesh

# Broad haunches and a curved neck
oval((0,4,30),(22,19,26),3)
stroke([(0,5,31,19),(0,4,46,16),(0,-3,59,14),(0,-8,67,15)],3)
for i,(y,z,w) in enumerate([(-10,17,14),(-13,23,14),(-14,29,13),(-14,35,12),(-13,41,11),(-12,47,10),(-13,53,9)]):
    oval((0,y,z),(w,4.7,5),.7)

# Round cranium, cheeks, lower jaw and broad muzzle
oval((0,-7,69),(23,20,20),3)
oval((0,-23,58),(14,11,6),2)
oval((0,-25,64),(15,12,7.7),2)
for side in (-1,1):
    def ball(x,y,z,r,k=1,cut=False,tilt=0):
        oval((side*x,y,z),r,k,cut,side*tilt)
    def line(points,k=.65,cut=False):
        stroke([(side*x,y,z,r) for x,y,z,r in points],k,cut)
    ball(14,-15,63,(8,9,8),2)
    # Layered brow, eye socket and raised almond eye
    ball(12,-24,72,(7.9,4.6,7.6),1.3,True)
    ball(12,-21,71.5,(6.5,6.4,6.7),1.15)
    line([(5,-24,77,1.9),(11,-22.2,79.5,2.5),(16,-18,79.8,2.3),(21,-12,78,1.3)],1)
    ball(11.4,-27.2,71.6,(2.1,1.7,4.4),.45,True)
    ball(10,-27.1,73.4,(1.25,1.2,1.3),.35)
    # Nostril rims and dimples
    ball(7,-33,66,(4.4,3.4,3.7),1)
    ball(7,-35.7,67.5,(2.2,2.4,2.1),.5,True)
    line([(0,-35,60.2,1),(6,-34.4,60.4,1.05),(11,-31,60.6,1.15),
          (14.6,-26,61.2,1.1),(15.8,-23,62.6,1.2)],.45,True)
    # Swept horns and smaller ear fins
    line([(13,-2,82,7),(16,1,89,5.5),(18,6,96,4),(18,12,102,2.8),(16,17,107,1.6)],1.25)
    for x,y,z,r in [(15,0,87,6.5),(17,3.5,92.5,5.3),(18,7.6,97.7,4.15)]:
        ball(x,y,z,(r,r,2.6),.6)
    line([(18,-5,71,6),(24,-2,74,4.8),(31,3,80,1.6)],1.6)
    line([(21,-9,71,2),(26,-5,75,1.7),(29,-1,78,1)],.55,True)
    for x,y,z,r in [(18,-20,65,1.6),(20,-18,67,1.45),(19,-18,62,1.25)]:
        ball(x,y,z,(r,r,r),.5)

    # Bent forelegs, heavy hind feet, and three rounded claws per paw
    ball(19,6,19,(12,14,15),2.4)
    for x,y,z in [(29,2,26),(30,6,23),(29,-1,22),(30,3,19)]:
        ball(x,y,z,(1.9,2.6,2.6),.85)
    ball(24,-3,11,(9,13,7),1.6)
    line([(14,-4,40,7.5),(17,-10,30,6.2),(13,-17,15,5.5)],2)
    ball(12,-19,11,(7.8,9,6.3),1.4)
    for j in (-1,0,1):
        ball(24+j*4.6,-13+abs(j),9,(2.85,5.1,3.5),.45)
        ball(12+j*4.3,-25+abs(j),9,(2.65,4.4,3.6),.45)

    # Bat wings with three arched bays and pronounced finger bones
    wing(side,[(12,26),(13,50),(25,66),(38,78),(45,75),(50,66),(54,50),
               (48,53),(44,53),(41,50),(39,38),(34,42),(30,42),(26,39),
               (23,28),(19,32),(16,31)])
    line([(11,9,39,7),(19,15,55,5),(28,20,68,4),(38,23,78,3.6),
          (44,26,75,3),(50,28,66,2.6),(54,29,50,1.8)],1)
    for pts in [[(39,78),(41,65),(40,51),(39,38)],[(38,76),(31,62),(26,47),(23,28)],
                [(37,76),(25,63),(16,47),(12,32)]]:
        line([(x,9.6+.34*x,z,2.6-i*.3) for i,(x,z) in enumerate(pts)],.8)
    line([(38,23,77,3.2),(39,23,84,1.45)],1)

# Crest of overlapping diamond scales and a ridge down the spine
for y,z,r in [(-15,86,4.4),(-6,89,4.8),(3,87,4.5),(10,81,4.1),(13,73,4),
              (13,65,3.8),(15,57,3.4),(19,49,3.6),(22,41,3.5),(24,33,3.3)]:
    stroke([(0,y,z-2,r),(0,y+4,z+4,r*.38)],1)
for x,y,z,r in [(0,-24,80,3.1),(-5,-21,82,2.5),(5,-21,82,2.5),(0,-20,85,2.7)]:
    oval((x,y,z),(r,r*.72,r*1.16),.6)

# Coil follows the rim, with a leaf-shaped tip
tail=[(0,13,19,12),(6,24,15,10),(18,29,12,8.6),(29,24,12,8),
      (36,13,11,7.3),(38,0,10,6.6),(35,-14,10,6),(28,-25,9,5.4),
      (17,-33,8.6,4.8),(5,-36,8,4.2),(-6,-36,8,3.5),(-14,-33,8,3)]
stroke(tail,1.8)
for x,y,z,r in tail[1:-2]:
    stroke([(x,y,z+r-1,r*.44),(x+1,y+1,z+r+3,r*.19+ .5)],.8)
oval((-15,-33,8.5),(8,5,4),.8)
stroke([(-16,-33,9,4),(-24,-29,10,1.7)],1)
pedestal()
verts,faces=mesh()
print('Surface nets',len(verts),len(faces),flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
stage=Stage("Ember | print in millimetres")
s=stage.scene
bpy.context.window.scene=s
s.unit_settings.system='METRIC'
s.unit_settings.scale_length=.001
s.unit_settings.length_unit='MILLIMETERS'
jade=stage.mat("Satin jade",(.095,.365,.305),.38,.17)
dragon=stage.mesh("Ember | print only",verts.tolist(),faces.tolist(),jade)
bpy.context.view_layer.objects.active=dragon
dragon.select_set(True)
# Resolve ambiguous cell diagonals at joins and fill sealed air pockets.
dragon.data.remesh_voxel_size=.32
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
s.camera=stage.obj("Portrait",cam,location=(76,-280,139))
cam.lens=72
cam.clip_end=6000
aim(s.camera,(0,0,51))
s.view_settings.look='AgX - Medium High Contrast'
stage.finish(here.parents[1]/'scenes/ember-dragon/ember-dragon-generated.blend',size=(1600,1600),samples=32)
print('Build seconds',round(time.perf_counter()-start,2))
