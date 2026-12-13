"""A cutaway grain mill with an animated wheel, gear train and flour sack."""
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

s=Stage("An Old Mill Under the Floorboards")
rng=random.Random(430)
mat=s.mat
wood=mat("Honey oak machinery",(.36,.147,.042),.66,texture=28,stretch=(.35,4,.8))
dark=mat("Old structural timber",(.15,.063,.035),.72,texture=23,stretch=(.34,3,1.0))
plank=mat("Rough-cut wall boards",(.46,.262,.126),.70,texture=21,stretch=(.72,3,.4))
earth=mat("River bank soil",(.165,.108,.064),.79,texture=17)
moss=mat("Soft riverbank moss",(.154,.234,.099),.90,texture=21)
rock=mat("Wet river stone",(.26,.276,.268),.49,texture=27)
iron=mat("Blackened iron fasteners",(.075,.086,.083),.43,.61)
stone=mat("Gritty millstone granite",(.393,.365,.31),.87,texture=38)
cloth=mat("Coarse flour sack",(.60,.423,.239),.81,texture=58)
flour=mat("Fresh pale flour",(.89,.78,.59),.91)
water=mat("Cold millstream",(.038,.22,.263),.25,.25,texture=23,stretch=(.45,2.5,1))
foam=mat("Creamy shallow stream foam",(.60,.79,.75),.68,emission=.15)
s.group("Riverbank, stone base and timber enclosure")
s.box("Diorama base",(0,.0,.07),(8.53,4.64,.21),earth,.15)
s.patch("Stream on the left",(-4.26,-.57),(-2.28,2.30),(50,48),
        lambda x,y:.25+.033*math.sin(y*8+x*2)+.029*math.cos(y*2-x*7),water)
for j in range(44):
    x=rng.uniform(-4.07,-.71)
    y=rng.uniform(-2.15,2.2)
    if j%2 or x < -3.62 or x > -.94:
        a=rng.uniform(.062,.225)
        s.oval("Rounded bank cobble",(x,y,.31),(a,a*rng.uniform(.50,1.4),a*.50),rock,sides=11)
for x in (-4.03,-.56):
    s.box("Grassy bank ledge",(x,.11,.30),(.49,4.37,.22),moss,.087)
s.box("Mill foundation",(1.54,.15,.40),(4.30,4.0,.46),rock,.075)
for i in range(11):
    for j in range(3):
        x=-.44+i*.393+(j%2)*.12
        s.box("Cut stone foundation facing",(x,-1.86,.30+j*.097),(.36,.14,.085),rock,.018)
s.box("Lower timber floor",(1.54,.14,.661),(4.16,3.86,.15),dark,.031)
for j in range(11):
    s.box("Lower floorboard",(-.37+j*.38,.16,.748),(.37,3.70,.07),plank,.017)
for x in (-.49,3.56):
    for y in (-1.69,1.77):
        s.box("Corner timber", (x,y,2.29),(.17,.17,3.1),dark,.021)
for i in range(13):
    x=-.43+i*.327
    s.box("Upright rear cladding",(x,1.78,2.21),(.316,.11,2.94),plank,.013)
for y,z in ((1.69,.99),(1.69,2.17),(1.69,3.53),(-1.69,3.64)):
    s.box("Crossbeam",(1.56,y,z),(4.30,.19,.17),dark,.025)
for j in range(7):
    s.box("Headframe floorboards left exposed",(-.16+j*.537,.89,2.58),(.50,1.55,.12),plank,.018)
for x in (-.49,3.56):
    s.beam("Rafter at the cutaway", (x,-1.81,3.56),(x,0,4.51),.17,.16,dark)
    s.beam("Rear continuation of the roof",(x,0,4.51),(x,1.91,3.55),.17,.16,dark)
for j in range(8):
    y=.17+j*.23
    z=4.50-y*.51
    s.box("Shingled rear roof strip",(1.54,y,z),(4.45,.30,.108),dark,.024,rot=(-.47,0,0))

s.group("Waterwheel with iron hub")
wheel=s.obj("Waterwheel rotation",location=(-2.55,-.74,1.56))
for y in (-.35,.35):
    for rad in (1.02,1.22):
        s.tube("Bent wooden rim",[(rad*math.cos(j*TAU/96),y,rad*math.sin(j*TAU/96))
                                  for j in range(97)],.080 if rad>1.1 else .046,wood,wheel)
    for i in range(8):
        a=i*TAU/8
        s.beam("Waterwheel spoke",(0,y,0),(1.18*math.cos(a),y,1.18*math.sin(a)),.098,.12,dark,wheel)
for i in range(13):
    a=i*TAU/13
    s.box("Broad waterwheel paddle",(1.13*math.cos(a),0,1.13*math.sin(a)),(.28,.82,.095),
          wood,.017,wheel,rot=(0,-a,0))
s.beam("Iron axle",(0,-.60,0),(0,1.35,0),.16,.18,iron,wheel)
for f,a in ((1,0),(24,-1.51),(48,-3.08),(72,-4.65),(97,-TAU)):
    key(wheel,"rotation_euler",f,(0,a,0))
for i in range(23):
    phase=rng.random()
    x=rng.uniform(-3.61,-1.63)
    runner=s.obj("Moving stream foam fragment", location=(x,0,0))
    s.oval("Foam fleck",(0,0,0),(.06,rng.uniform(.08,.19),.013),foam,runner,sides=9)
    for f in (1,25,49,73,97):
        u=(phase+(f-1)/96*.73)%1
        key(runner,"location",f,(x,-2.13+4.35*u,.27+.028*math.sin(u*10)))

s.group("Exposed wooden gearing and millstones")
def gear(name,pos,r,teeth,sign):
    root=s.obj(name,location=pos)
    for y in (-.10,.10):
        s.tube("Segmented gear rim",[(r*.89*math.cos(j*TAU/80),y,r*.89*math.sin(j*TAU/80))
                                    for j in range(81)],r*.109,wood,root)
    for j in range(6):
        a=j*TAU/6
        s.beam("Oak gear spoke",(0,0,0),(r*.88*math.cos(a),0,r*.88*math.sin(a)),.12,.15,dark,root)
    for j in range(teeth):
        a=j*TAU/teeth
        s.box("Replaceable wooden cog",(r*math.cos(a),0,r*math.sin(a)),(.18,.19,r*.18),
              wood,.013,root,rot=(0,-a,0))
    s.beam("Axle through center",(0,-.27,0),(0,.63,0),.14,.16,iron,root)
    for f in (1,25,49,73,97):
        key(root,"rotation_euler",f,(0,sign*TAU*(f-1)/96,0))
gear("Large wooden driving gear",(.44,-.06,1.65),.66,19,-1)
gear("Small pinion", (1.41,-.06,1.73),.34,10,1.9)
gear("Transfer gear behind the millstone",(2.13,.20,2.28),.44,15,-1.25)
s.beam("Bracket to side axle",(-2.55,.43,1.56),(.47,.43,1.56),.11,.12,iron)
s.box("Stone housing and bench",(2.55,.28,1.34),(1.56,1.34,1.13),dark,.061)
for x in (1.88,3.19):
    for y in (-.41,.92):
        s.box("Millstone support post",(x,y,1.43),(.14,.13,1.32),wood,.016)
s.lathe("Stationary lower millstone",(2.54,.20,1.93),[(.74,0),(.75,.05),(.73,.225)],stone,64,.028)
upper=s.obj("Rotating upper millstone",location=(2.54,.20,2.15))
s.lathe("Greased upper millstone",(0,0,0),[(.715,0),(.74,.058),(.72,.25),(.68,.282)],stone,64,.023,upper)
for i in range(12):
    a=i*TAU/12
    s.tube("Carved dressing line",[(.16*math.cos(a),.16*math.sin(a),.282),
            (.61*math.cos(a+.28),.61*math.sin(a+.28),.285)],.012,dark,upper)
for f in (1,25,49,73,97):
    key(upper,"rotation_euler",f,(0,0,TAU*(f-1)/96))
s.lathe("Feed hopper",(2.54,.20,2.40),[(.122,0),(.15,.24),(.37,.57),(.378,.63),(.295,.63)],
        plank,34,.018)
s.beam("Flour chute", (2.56,-.40,1.84),(2.61,-1.14,1.44),.28,.21,wood)
s.lathe("Open flour sack",(2.62,-1.22,.78),[(.26,0),(.34,.10),(.32,.39),(.267,.47),(.288,.49),(.227,.45)],
        cloth,51,.12)
s.lathe("Flour heaped inside the sack",(2.62,-1.22,1.18),[(.226,0),(.195,.045),(.084,.08),(.010,.10)],
        flour,32,.049)
for i in range(17):
    bit=s.obj("Falling flour")
    a=rng.uniform(.009,.027)
    s.oval("Flour grain",(0,0,0),(a,a,a*1.7),flour,bit,sides=8)
    j=rng.randrange(12)
    for f in range(1,98,4):
        q=((f-1+j)/12)%1
        key(bit,"location",f,(2.61+.044*math.sin(i*7),-1.22+.045*math.cos(i*4),1.44-.183*q))
s.world((.27,.39,.50),.36)
s.light("Window light on warm wood",(-4,-4,7),(0,0,1.7),710,(1,.77,.52),5.0)
s.light("Cold fill over the stream",(3,2,6),(-1,0,1),580,(.49,.72,1),6.2)
s.light("Warm light from inside the cutaway",(1.2,-.55,3.30),(1.25,.42,1.35),85,(1,.51,.25),2.2)
s.camera((3.2,-9,5.95),(.0,.08,2.16),ortho=9.76)
s.finish(ROOT/"scenes/old-mill-under-the-floorboards/old-mill-under-the-floorboards-generated.blend",hero=39,end=96,samples=42)
