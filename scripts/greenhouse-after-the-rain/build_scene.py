"""A seedling bends under a drop of rain in a greenhouse."""
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scene_tools import Stage, key

ROOT = Path(__file__).resolve().parents[2]
TAU = math.tau

s=Stage("A Greenhouse After the Rain")
r=random.Random(793)
mat=s.mat
soil=mat("Dark wet seed compost",(.082,.042,.023),.88,texture=49)
grit=mat("Fine grit and perlite",(.32,.29,.19),.87,texture=68)
clay=mat("Rain-darkened terracotta",(.36,.129,.067),.70,texture=33)
moss=mat("Moss on rim",(.158,.22,.053),.87,texture=34)
lead=mat("Oxidized greenhouse framing",(.102,.174,.144),.52,.31,texture=18)
pane=mat("Opal daylight at the greenhouse perimeter",(.218,.44,.46),.63,emission=.65)
leaf=mat("Fresh seedling leaf green",(.14,.37,.071),.37,texture=52)
vein=mat("Pale green leaf veins",(.28,.46,.106),.59)
stem=mat("Flexible seedling stem",(.137,.27,.048),.59,texture=22)
water=mat("Rainwater • clear 1.333 IOR",(.91,.98,1),.025)
bs=s.shader(water)
bs.inputs["IOR"].default_value=1.333
bs.inputs["Transmission Weight"].default_value=1
bs=s.shader(leaf)
bs.inputs["Subsurface Weight"].default_value=.17
bs.inputs["Subsurface Radius"].default_value=(.20,.54,.14)
bs.inputs["Subsurface Scale"].default_value=.12
bs.inputs["Coat Weight"].default_value=.19

s.group("Greenhouse windows and potting bench")
s.box("Potting bench",(0,1.6,-.15),(15,9,.26),lead,.05)
s.box("Diffused rain sky",(0,7.5,3.7),(20,.07,9),pane,.004)
for side in (-1,1):
    x=side*3.8
    for y in (0,2,4,6):
        s.beam("Greenhouse side frame",(x,y,0),(x,y,3.45),.12,.14,lead)
        s.beam("Greenhouse pitch frame",(x,y,3.45),(0,y,5.22),.155,.113,lead)
for z in (.55,1.65,2.88,4.03):
    s.box("Window horizontal glazing bars",(0,6.02,z),(8.6,.22,.088),lead,.013)
for j in range(-5,6):
    s.box("Window vertical glazing bars",(j*.84,6.02,2.31),(.076,.22,4.2),lead,.013)
for j in range(10):
    x=r.uniform(-3.3,3.3)
    y=r.uniform(2.4,5.6)
    z=r.uniform(.26,1.03)
    s.lathe("Background terracotta pot",(x,y,0),[(.16,0),(.24,.30),(.23,.35)],clay,24)
    for side in (-1,1):
        s.oval("Soft background foliage",(x+side*.10,y,z),(.24,.22,.38),leaf,
               rot=(.32,side*.55,.2),sides=14)
s.group("Wet pot, seedling and water drop")
s.lathe("Clay nursery pot",(0,0,0),[(.24,-.015),(.270,.017),(.352,.288),(.378,.315),
            (.376,.366),(.337,.371),(.326,.329)],clay,88,.009)
s.lathe("Damp granular potting soil",(0,0,.324),[(.326,-.008),(.333,.016),(.304,.024)],soil,84,.07)
stones=[]
for _ in range(91):
    a=r.uniform(0,TAU)
    rr=r.uniform(.01,.313)
    w=r.uniform(.008,.026)
    stones.append(((rr*math.cos(a),rr*math.sin(a),.353+r.uniform(-.011,.009)),(w,w*.77,w*.48)))
s.balls("Grit and clumps on the soil",stones,grit,sides=10)
for i in range(14):
    a=r.uniform(1.2,4.4)
    w=r.uniform(.007,.022)
    s.oval("Moss patch",(.353*math.cos(a),.353*math.sin(a),.360),(w,w*.58,w*.48),moss,sides=8)
curve=[(0,0,.348),(-.041,-.004,.49),(-.061,-.008,.65),(-.015,-.035,.82),(.051,-.06,.949),
       (.158,-.094,.986),(.274,-.128,.967),(.361,-.164,.902),(.405,-.178,.842)]
s.tube("Seedling curving toward the drop",curve,.0175,stem)

def blade(name,start,end,w,arch,roll):
    start,end=Vector(start),Vector(end)
    delta=end-start
    cross=Vector((-delta.y,delta.x,0)).normalized()
    vertices=[]
    spine=[]
    for j in range(24):
        t=j/23
        center=start.lerp(end,t)+Vector((0,0,arch*math.sin(math.pi*t)))
        spine.append(tuple(center+Vector((0,0,.0035))))
        envelope=(.012+math.sin(math.pi*t)**.85)*(1-.27*t)
        for k in range(7):
            u=k/3-1
            v=center+cross*(w*envelope*u)
            v.z+=w*envelope*(-.36*u*u+roll*u+.09*abs(u)*math.sin(t*TAU*4))
            vertices.append(v)
    faces=[(j*7+k,j*7+k+1,(j+1)*7+k+1,(j+1)*7+k) for j in range(23) for k in range(6)]
    ob=s.mesh(name,vertices,faces,leaf)
    for p in ob.data.polygons:
        p.use_smooth=True
    ob.modifiers.new("Leaf thickness","SOLIDIFY").thickness=.004
    s.tube("Central leaf vein",spine,.0055,vein)
    for j in (7,10,13,16,19):
        for side in (-1,1):
            tip_col=5 if side==1 else 1
            a=vertices[j*7+3].copy()
            b=vertices[(j+3)*7+tip_col].copy()
            a.z+=.003
            b.z+=.004
            s.tube("Branching leaf vein",[a,(a+b)*.5+Vector((0,0,.008)),b],.0018,vein)
blade("Leaf bending under the rain drop",(.055,-.063,.950),(.627,-.222,.810),.152,.118,.16)
blade("Backlit cotyledon",(-.033,-.019,.741),(-.557,.16,.935),.134,.091,-.29)
blade("Young upper leaf",(-.012,-.029,.816),(.28,.39,1.208),.106,.115,.12)
s.lathe("Hanging rain drop",(.624,-.223,.798),[(.005,-.237),(.054,-.225),(.086,-.192),
        (.094,-.147),(.085,-.104),(.060,-.068),(.028,-.037),(.014,-.001)],water,86)
for x,y,z,a in ((.382,-.113,1.004,.031),(.253,-.108,1.025,.023),(-.258,.075,.931,.020)):
    s.oval("Small rain bead",(x,y,z),(a,a*.72,a*.61),water,sides=36)
s.world((.40,.59,.62),.39)
s.light("Large washed window",(2.6,2.7,4.2),(0,0,.75),640,(.71,.91,1),3.7)
s.light("Low warm light from the doors",(-2.0,-3,2.2),(.1,0,.70),158,(1,.77,.46),2.2)
s.light("Bright reflection strip for the water",(1.4,.30,1.9),(.62,-.22,.68),58,(.84,1,.93),.82)
s.camera((1.28,-3.01,1.58),(.06,-.01,.72),lens=65,focus=(.54,-.21,.72),fstop=1.45)
s.finish(ROOT/"scenes/greenhouse-after-the-rain/greenhouse-after-the-rain-generated.blend",samples=62)
