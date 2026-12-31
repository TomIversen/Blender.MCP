"""A lift-off timber longhouse. All coordinates in mm, ridge along X."""
from pathlib import Path
import math,sys,time,random
import bpy,bmesh
from mathutils import Vector
from math import sin,cos,pi,radians
start=time.perf_counter()
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent))
from scene_tools import Stage
bpy.ops.wm.read_factory_settings(use_empty=True)
art=Stage("Fjord hall")
s=art.scene
bpy.context.window.scene=s
s.unit_settings.system='METRIC'
s.unit_settings.scale_length=.001
s.unit_settings.length_unit='MILLIMETERS'
rng=random.Random(928)
def mat(name,c,metal=0):
    return art.mat(name,c,.42 if metal else .62,metal)
oak=mat("Honey oak",(.40,.167,.051))
heart=mat("Heartwood",(.18,.054,.021))
tar=mat("Tarred timber",(.069,.025,.015))
carve=mat("Carved ash",(.64,.32,.095))
brass=mat("Hammered brass",(.68,.35,.071),.67)
iron=mat("Forged iron",(.071,.081,.094),.66)
red=mat("Madder",(.51,.052,.023))
blue=mat("Woad",(.026,.135,.169))
coal=mat("Coals",(.028,.018,.017))
fire=mat("Embers",(.95,.16,.019))
wood=[mat("Split pine %d"%i,(.32*v,.131*v,.039*v)) for i,v in enumerate([.85,1,1.15,1.32])]
stone=[mat("Gneiss %d"%i,(.21*v,.197*v,.18*v)) for i,v in enumerate([.7,1,1.3])]
shakes=[mat("Weathered shakes %d"%i,(.052*v,.136*v,.144*v)) for i,v in enumerate([.7,.85,.95,1.05,1.22])]
def box(name,pos,size,m,b=.22,rot=(0,0,0)):
    return art.box(name,pos,size,m,b,parent=root,rot=rot)
def beam(name,a,b,w,d,m,edge=.17):
    u,v=Vector(a),Vector(b)
    ob=box(name,(u+v)*.5,(w,d,(v-u).length),m,edge)
    ob.rotation_euler=(v-u).to_track_quat('Z','Y').to_euler()
    return ob
def orb(name,pos,size,m):
    return art.oval(name,pos,size,m,parent=root,sides=16)
def cord(name,pts,r,m):
    return art.tube(name,pts,r,m,parent=root)
def prism(name,poly,a,b,axis,m,edge=.18):
    # Extrude a planar outline on the YZ or XZ plane.
    n=len(poly)
    vs=[(x,u,v) if axis==0 else (u,x,v) for x in (a,b) for u,v in poly]
    fs=[tuple(range(n)),tuple(range(n,n*2))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    ob=art.mesh(name,vs,fs,m,parent=root)
    bm=bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(ob.data)
    bm.free()
    return art.bevel(ob,edge,2)
def braid(fn,length,cycles,r=.49,amp=1.24):
    for direction in (-1,1):
        path=[]
        for i in range(cycles*20+1):
            t=i/(cycles*20)
            a=t*2*pi*cycles
            path.append(fn(t*length,direction*amp*sin(a),direction*.23*cos(a)))
        cord("Interlace",path,r,carve)
def disc(name,pos,r,depth,m,axis):
    ob=art.lathe(name,pos,[(r-.24,-depth/2),(r,-depth/2+.2),(r,depth/2-.2),(r-.24,depth/2)],m,32,parent=root)
    ob.rotation_euler=axis
    return ob

art.group("01 | Hall")
root=art.obj("Hall")
box("Stone foundation",(0,0,1.7),(153,79,3.4),tar,.55)
for i in range(12):
    box("Floor plank",(0,(i-5.5)*5.57,3.6),(143,5.48,1.2),rng.choice(wood),.14)
for side in (-1,1):
    # Continuous structural core behind the planking
    box("Side wall",(0,side*35,17),(148,4,27.4),heart)
    box("Gable wall",(side*72,0,17),(4,70,27.4),heart)
    for i in range(26):
        box("Stave",((i-12.5)*5.6,side*37,17),(5.48,1.45,25),rng.choice(wood))
    for j in range(12):
        box("End stave",(side*74,(j-5.5)*5.8,17),(1.4,5.68,25),rng.choice(wood))
    for z in [5.1,29.4]:
        box("Side rail",(0,side*35.8,z),(151,5.2,3.2),tar)
        box("End rail",(side*72.6,0,z),(5.2,75,3.2),tar)
    for x in [-72,-48,-24,0,24,48,72]:
        box("Wall upright",(x,side*36,17),(3.9,5.8,27.7),heart)
        box("Post cap",(x,side*36,26),(4.8,6.5,2),carve)
        for z in (8,23):
            orb("Peg",(x,side*38.8,z),(.68,.58,.68),brass)
    for i,x in enumerate(range(-60,61,24)):
        # Shallow relief shields, each attached through its entire back
        disc("Shield rim",(x,side*37.9,17.5),7.95,1.7,iron,(pi/2,0,0))
        disc("Dyed hide",(x,side*38.7,17.5),7.1,1.16,[red,blue,carve][i%3],(pi/2,0,0))
        for d in (-1,1):
            beam("Shield bands",(x-4.8,side*39.18,17.5-d*4.8),(x+4.8,side*39.18,17.5+d*4.8),1,.72,heart)
        orb("Shield boss",(x,side*39.3,17.5),(2.48,1.9,2.48),brass)
        for j in range(8):
            a=j*pi/4
            orb("Rivet",(x+6.35*cos(a),side*39.28,17.5+6.35*sin(a)),(.46,.44,.46),brass)
    # Locator tabs overlap the inner wall. Top 3 mm mate with the roof.
    for x in (-52,52):
        box("Side stop",(x,side*32,31.25),(14,2,5.5),carve,.18)
        prism("Stop foot",[(side*y,z) for y,z in [(34,24),(31.1,27),(31.1,29.7),(34,29.7)]],x-7,x+7,0,heart)
    for y in (-21,21):
        box("End stop",(side*69,y,31.25),(2,11,5.5),carve,.18)
        prism("Stop foot",[(side*x,z) for x,z in [(71,24),(68.1,27),(68.1,29.7),(71,29.7)]],y-5.5,y+5.5,1,heart)
    # Benches, free-standing paired roof posts and foot blocks
    for dx in (-28,28):
        prism("Bench base",[(side*25+y,z) for y,z in [(-3.2,3.5),(3.2,3.5),(3.2,7.4),(4.2,8.9),(4.2,9.5),(-4.2,9.5),(-4.2,8.9),(-3.2,7.4)]],dx-26.85,dx+26.85,0,heart)
        box("Bench seat",(dx,side*25,10),(54,8.6,2.35),oak)
    for x in (-56,-19,19,56):
        box("Foot stone",(x,side*18,5.6),(6.5,6.5,4),rng.choice(stone))
        box("Pillar",(x,side*18,18),(4.4,4.4,24),heart,.45)
        for z in (8,26):
            box("Carved collar",(x,side*18,z),(5.2,5.2,1.9),carve)
    for y in (-12,12):
        box("Portal jamb",(side*75.3,y,17),(3.7,5.2,27.5),heart,.35)
        braid(lambda z,u,v:(side*(77.12+v),y+u,z+6),21,3)
    for j in range(6):
        box("Door plank",(side*75,(j-2.5)*3.06,16),(2,2.95,23),oak,.15)
    for z in (9,22):
        box("Strap hinge",(side*76.15,0,z),(1.1,17.4,1.5),iron)
        for y in (-7,0,7):
            orb("Nail",(side*76.7,y,z),(.47,.52,.52),brass)
    disc("Latch plate",(side*76.4,4,16),1.95,1.4,iron,(0,pi/2,0))
    orb("Latch",(side*77,4,16),(1.1,1.32,1.32),brass)
    box("Lintel",(side*75.4,0,29),(4.6,31,4),heart)
    braid(lambda y,u,v:(side*(77.6+v),y-13,29+u),26,3,.49,1)
    box("Doorstep",(side*77.5,0,2.1),(7,29,4.2),stone[1],.48)
# Stone-lined fire trench and charred timber
box("Fire bed",(0,0,4.85),(56,13,2.8),coal,.45)
for side in (-1,1):
    for x in range(-25,26,5):
        box("Hearth stone",(x,side*6.1,5.9),(4.94,3.4,rng.uniform(4.4,5.4)),rng.choice(stone),.72)
    for y in (-3,1,4):
        box("Hearth stone",(side*27,y,5.8),(3.2,4,4.7),stone[1],.63)
for x in range(-21,22,7):
    beam("Split log",(x-3,-3,6.4),(x+3,3,7.35),2.8,2.1,heart)
    orb("Coal",(x,0,7.9),(1.7,1.9,2.1),fire)
    beam("Flame",(x,0,8),(x+1,0,rng.uniform(10,13)),1.6,2.2,fire,.55)

art.group("02 | Lift-off roof")
root=art.obj("Roof")
# End cheeks set the longitudinal clearance. The inside climbs at 45 degrees.
section=[(-42,0),(-42,2),(0,44),(42,2),(42,0),(33.5,0),(33.5,4),(0,37.5),(-33.5,4),(-33.5,0)]
prism("Roof shell",section,-79,79,0,tar,.12)
for side in (-1,1):
    prism("Gable",[(-41,0),(41,0),(41,2),(0,43),(-41,2)],side*70.5,side*79.2,0,heart,.12)
    for i in range(-7,8):
        y=i*4.85
        h=41.7-abs(y)
        box("Gable stave",(side*79.3,y,h/2+.7),(1.2,4.7,h),rng.choice(wood),.18)
    box("Gable tie",(side*79.7,0,2.15),(2.7,82,4.3),tar)
    for d in (-1,1):
        beam("Bargeboard",(side*80.1,0,44),(side*80.1,d*41.1,2.9),3.7,4.2,heart)
        braid(lambda t,u,v:(side*(81.94+v),d*(2+t+u*.707),42-t+u*.707),37,6,.5,1.04)
        beam("Fan brace",(side*80,0,5),(side*80,d*18,22),2.5,2.85,tar)
    disc("Gable roundel",(side*80.5,0,20),7.6,2.2,tar,(0,pi/2,0))
    disc("Sun disc",(side*81.55,0,20),6.7,1.2,red,(0,pi/2,0))
    for i in range(8):
        a=pi*i/4
        beam("Sun spoke",(side*82,0,20),(side*82,5.8*sin(a),20+5.8*cos(a)),.93,.95,brass)
    orb("Sun boss",(side*82,0,20),(1.3,2.35,2.35),brass)
    box("Eave fascia",(0,side*41.35,2.2),(160,3.3,4.4),heart)
    box("Eave trim",(0,side*42.95,2.65),(159,1.2,1.25),carve)
    # Offset each row by half a shake. Bottom edges stand proud of the plane.
    for row in range(8):
        y=39.3-row*5.06
        boundaries=[-78]+[x+5*(row%2) for x in range(-70,76,10) if x+5*(row%2)<77]+[78]
        for a,b in zip(boundaries,boundaries[1:]):
            box("Cedar shake",((a+b)*.5,side*y,44-y+.74),(b-a-.19,7.49,1.86),
                rng.choice(shakes),.22,(-side*.71,0,0))
    # A carved swan neck flares out from each end of the ridge.
    head=[(65,42),(74,48),(78,55),(77,61),(82,59),(85,63),(86,58),
          (91,57),(96,53),(95,50),(89,50),(86,49),(91,47.5),(94,47.5),
          (92,46),(86,45),(81,41),(77,40)]
    prism("Dragon finial",[(side*x,z) for x,z in head],-2.45,2.45,1,heart,.36)
    for d in (-1,1):
        cord("Dragon scroll",[(side*x,d*2.4,z) for x,z in [(71,44),(77,48),(80,54),(83,56),(88,55),(92,52),(95,52)]],.72,carve)
        cord("Jaw",[(side*x,d*2.35,z) for x,z in [(83,49),(86,47.3),(91,46.7)]],.52,carve)
        orb("Dragon eye",(side*86,d*2.65,53.4),(1.32,.8,1.32),brass)
        orb("Pupil",(side*86,d*3.24,53.4),(.58,.38,.69),iron)
        for x,z in [(77,46),(79,49),(80,52)]:
            orb("Neck scale",(side*x,d*2.4,z),(.84,.58,.93),carve)
box("Ridge beam",(0,0,44),(155,6.8,5.5),heart,.7)
for d in (-1,1):
    braid(lambda x,u,v:(x-72,d*(3.34+v),44+u),144,16,.58,1.38)
for x in range(-66,67,22):
    box("Ridge strap",(x,0,44.5),(2.25,7.55,5.3),iron,.35)
root.location.z=98
root["seated_z_mm"]=31.
root["lift_mm"]=67.
art.group("03 | Photography")
root=None
ground=mat("Midnight slate",(.027,.044,.066))
art.mesh("Studio floor",[(-2000,-2000,-.06),(2000,-2000,-.06),(2000,2000,-.06),(-2000,2000,-.06)],[(0,1,2,3)],ground)
s.world=bpy.data.worlds.new('Sky')
s.world.color=(.34,.38,.45)
def aim(o,at):
    o.rotation_euler=(Vector(at)-o.location).to_track_quat('-Z','Y').to_euler()
for name,loc,power,size,color in [
        ('Softbox',(150,-180,280),1250000,180,(1,.82,.64)),
        ('Fill',(-155,-90,125),450000,150,(.63,.83,1)),
        ('Amber rim',(-60,190,260),1650000,130,(1,.70,.39)),
        ('Door bounce',(240,70,100),490000,145,(1,.85,.67))]:
    lamp=bpy.data.lights.new(name,'AREA')
    lamp.energy=power
    lamp.shape='DISK'
    lamp.size=size
    lamp.color=color
    aim(art.obj(name,lamp,location=loc),(0,0,50))
for name,at,offset,scale in [('Lifted',(0,0,70),(240,-370,328),261),
                              ('Assembled',(0,0,39),(290,-350,173),234),
                              ('Interior',(0,0,14),(100,-270,490),212)]:
    cam=bpy.data.cameras.new(name)
    cam.type='ORTHO'
    cam.ortho_scale=scale
    cam.clip_end=4000
    ob=art.obj(name,cam,location=Vector(at)+Vector(offset))
    aim(ob,at)
s.camera=s.objects['Lifted']
s.view_settings.look='AgX - Medium High Contrast'
art.finish(here.parents[1]/'scenes/the-viking-longhouse/the-viking-longhouse-generated.blend',size=(1800,1800),samples=32)
print("Build seconds",round(time.perf_counter()-start,2))
