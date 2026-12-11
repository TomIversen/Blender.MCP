"""Cutaway of a gnome painting a toy train beneath snowy spruce roots."""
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

s = Stage("The Gnome's Christmas Workshop Beneath the Snow")
rng = random.Random(951)
snow=s.mat("Blue-white snow cap",(.78,.87,.96),.86,texture=.16)
packed=s.mat("Snow cut edge",(.49,.66,.81),.94,texture=.10)
earth=s.mat("Exposed umber soil",(.165,.087,.057),.94,texture=.16)
inner=s.mat("Carved ocher walls",(.31,.162,.084),.9,texture=.13)
oak=s.mat("Oiled oak boards",(.32,.145,.057),.67,texture=.23,stretch=(.35,1,2))
dark=s.mat("Dark oak timbers",(.129,.052,.024),.71,texture=.19)
brass=s.mat("Hammered brass",(.66,.34,.079),.29,.72)
brick=s.mat("Painted poppy red",(.58,.059,.042),.59,texture=.12)
green=s.mat("Painted forest green",(.061,.23,.17),.65,texture=.15)
blue=s.mat("Dusty indigo gift paper",(.12,.30,.48),.68,texture=.12)
cream=s.mat("Cream wrapping paper and ribbon",(.85,.68,.37),.71,texture=.12)
felt=s.mat("Moss-green coat",(.131,.235,.106),.87,texture=.17)
wool=s.mat("Natural beard fibers",(.83,.75,.56),.93,texture=.15)
skin=s.mat("Round nose and hands",(.62,.285,.157),.67)
needles=s.mat("Spruce needles",(.037,.146,.103),.86,texture=.15)
lamp=s.mat("Golden lamp glass",(1,.47,.10),.32,emission=5)
steam=s.mat("Pale frozen smoke",(.58,.70,.81),.93)
s.world((.18,.31,.49),.43)
s.gradient_backdrop(20,(.205,.34,.52),(.042,.103,.225),.79)
s.group("Cutaway walls and forest floor")
s.box("Diorama bed", (0,.48,.11),(7.35,4.90,.25),earth,.14)
s.box("Cut ground below room",(0,.29,.31),(6.93,4.60,.29),earth,.10)
s.box("Warm earthen back wall",(0,2.34,1.58),(6.87,.48,2.24),inner,.19)
for side in (-1,1):
    s.box("Earthen side", (side*3.19,.63,1.50),(.53,3.51,2.24),earth,.18)
    s.box("Cutaway layered edge",(side*3.17,-1.00,1.56),(.54,.22,2.25),inner,.09)
    s.box("Timber post at cross-section",(side*2.87,-1.01,1.60),(.17,.21,2.34),dark,.024)
s.box("Earth cross-section over the workshop",(0,.74,2.77),(6.92,4.1,.43),earth,.17)
s.box("Packed snow below snowfall",(0,.73,3.025),(7.05,4.23,.22),packed,.115)
s.box("Snow over the workshop",(0,.74,3.148),(7.21,4.34,.20),snow,.097)
for i in range(27):
    s.oval("Powder overhanging cut bank",(-3.37+i*.26,-1.39+rng.uniform(-.07,.10),3.18),
           (rng.uniform(.16,.26),rng.uniform(.16,.26),rng.uniform(.048,.11)),snow,sides=14)
s.box("Heavy ceiling beam", (0,-1.00,2.59),(5.88,.21,.22),dark,.036)
for i in range(15):
    x=-2.73+i*.389
    s.box("Workshop floorboard",(x,.43,.475),(.38,3.16,.105),oak,.012)
s.box("Snow under the cutaway",(0,5.3,-.17),(28,27,.29),snow,.14)
for i in range(6):
    s.spruce((i-2.5)*2.9,4.8+rng.uniform(.1,3.9),0,
             rng.uniform(2.6,4.55),rng.uniform(.55,.88),needles,packed,dark)

s.group("Doorway under an old spruce")
s.oval("Hummock around hidden entrance",(-.66,1.08,3.27),(2.19,1.16,.61),earth)
s.oval("Snow on the hummock",(-.69,1.19,3.46),(2.21,1.14,.44),snow)
s.spruce(-1.41,1.42,3.56,2.38,.96,needles,snow,dark)
for i,(ex,ey) in enumerate(((-3.05,.45),(-2.33,-.17),(-1.69,-.31),(-.56,.01),(.22,.41))):
    s.tube("Exposed spruce root",[(-1.41,1.25,3.82),(-1.41+(ex+1.41)*.55,.62,3.55),
                                (ex,ey,3.28)],.079-i*.006,dark)
dx,dy,dz=-.66,-.005,3.73
door=s.lathe("Round planked door",(dx,dy,dz),[(.435,-.07),(.435,.065)],oak,64)
door.rotation_euler=(math.pi/2,0,0)
s.tube("Rounded brass door surround",[(dx+.43*math.cos(i*math.tau/80),dy-.095,dz+.43*math.sin(i*math.tau/80))
                                      for i in range(81)],.034,brass)
for offset in (-.25,-.125,0,.125,.25):
    h=math.sqrt(.411**2-offset**2)
    s.tube("Plank join",[(dx+offset,dy-.071,dz-h),(dx+offset,dy-.071,dz+h)],.008,dark)
s.oval("Round brass doorknob",(dx+.22,dy-.119,dz-.045),(.045,.043,.045),brass)
wreath=[]
berries=[]
for i in range(28):
    a=i*math.tau/28
    p=(dx+.132*math.cos(a),dy-.113,dz+.103+.132*math.sin(a))
    wreath.append((p,(.039,.033,.043)))
    if i%5==1:
        berries.append(((p[0],p[1]-.03,p[2]),(.023,.024,.021)))
s.balls("Spruce wreath",wreath,needles)
s.balls("Red wreath berries",berries,brick)
for i in range(8):
    x=.54-.093*i
    y=-1.22+.157*i
    s.oval("Small bootprint above the workshop",(x+(-1)**i*.095,y,3.249),
           (.055,.088,.012),packed,rot=(0,0,-.40),sides=14)
s.lathe("Brass chimney through the snow",(1.58,.87,3.22),[(.22,0),(.19,.18),(.14,.19),
         (.14,.81),(.19,.85),(.19,.92),(.095,.92),(.095,.77)],brass,42)
s.lathe("Snow lip at chimney base",(1.58,.87,3.24),[(.30,0),(.21,.13),(.19,.14)],snow,40,.07)
s.group("Smoke above the chimney")
for i in range(6):
    cloud=s.obj(f"Rising chimney smoke {i}")
    s.oval("Soft gray puff",(0,0,0),(.17,.137,.101),steam,cloud,sides=22)
    for frame in range(1,98,4):
        progress=((frame-1)/68+i/6)%1
        scale=max(.015,math.sin(math.pi*progress)**.86*(.42+.90*progress))
        key(cloud,"location",frame,(1.58+.86*progress**1.3,.87+.13*math.sin(progress*math.pi),
                                    4.16+1.23*progress))
        key(cloud,"scale",frame,(scale,)*3)

s.group("Underground bench, painter, and presents")
s.box("Worktop under the lamp",(-.92,1.32,1.17),(2.25,.86,.15),oak,.044)
for x in (-1.87,.0):
    for y in (1.02,1.65):
        s.box("Bench legs",(x,y,.81),(.13,.14,.65),dark)
s.box("Tools on shelf",(-.99,2.01,1.90),(2.67,.29,.09),dark)
for i in range(9):
    y=1.83
    x=-2.15+i*.247
    s.lathe("Pot of paint", (x,y,1.95),[(.069,0),(.082,.14),(.076,.18)],(brick,green,blue,brass)[i%4],18)
    s.lathe("Paint pot lid", (x,y,2.12),[(.083,0),(.078,.025)],dark,18)
s.lathe("Brass pendant shade",(-.73,1.05,2.22),[(.28,0),(.26,.07),(.085,.23),(.056,.26)],brass,36)
s.oval("Pendant bulb",(-.73,1.05,2.205),(.093,.09,.070),lamp)
s.tube("Wire to the pendant",[(-.73,1.05,2.47),(-.73,1.05,2.70)],.016,dark)
s.box("Paint palette",(-1.57,1.32,1.259),(.31,.25,.027),cream,.024)
for i in range(6):
    a=i*math.tau/6
    s.oval("Dab of paint",(-1.57+.095*math.cos(a),1.32+.083*math.sin(a),1.284),
           (.035,.028,.012),(brick,green,blue)[i%3])
gx,gy=-.82,.82
s.oval("Gnome's coat",(gx,gy,.98),(.283,.20,.43),felt)
for side in (-1,1):
    s.oval("Gnome's boots",(gx+side*.133,gy-.015,.628),(.12,.177,.096),dark)
s.oval("Long flecked beard",(gx,gy-.156,1.29),(.201,.13,.24),wool)
s.oval("Nose under the cap",(gx,gy-.246,1.43),(.091,.074,.066),skin)
s.lathe("Red felt pointed cap",(gx,gy,0),[(.217,1.41),(.239,1.48),(.198,1.59),
         (.141,1.70),(.082,1.86),(.024,1.99),(.008,2.022)],brick,36,.09)
s.oval("Gnome's sleeve",(-.57,.85,1.108),(.101,.121,.216),felt,rot=(0,-.86,.36))
s.oval("Hand holding brush",(-.44,.91,1.25),(.073,.058,.062),skin)
s.tube("Slender paintbrush",[(-.51,.89,1.32),(-.32,.99,1.265),(-.23,1.07,1.249)],.018,oak)
s.oval("Red paint on brush",(-.21,1.083,1.243),(.041,.030,.027),brick)
s.box("Wagon being painted on workbench",(-.19,1.24,1.33),(.34,.29,.17),brick,.023)
for j,(x,y,z,w,h) in enumerate(((1.84,1.37,.55,.70,.51),(2.34,1.52,.55,.55,.40),
                               (1.79,1.35,1.06,.48,.32),(2.43,1.64,.95,.31,.29),
                               (2.36,.81,.55,.37,.31),(1.33,1.71,.55,.48,.27))):
    body=(brick,green,blue)[j%3]
    s.box("Wrapped present",(x,y,z+h/2),(w,w*.79,h),body,.025)
    s.box("Ribbon around gift",(x,y,z+h/2),(w*.15,w*.805,h+.006),cream,.006)
    s.box("Second ribbon around gift",(x,y,z+h/2),(w+.005,w*.11,h+.01),cream,.006)
    for side in (-1,1):
        s.tube("Ribbon bow",[(x+side*.075*(1-math.cos(i*math.tau/24)),y+.031*math.sin(i*math.tau/24),
                              z+h+.023+.027*math.sin(i*math.tau/24)) for i in range(25)],.015,cream)

s.group("Toy train on an oval track")
tx,ty=0,-.33
rx,ry=1.99,.83
for offset in (-.083,.083):
    s.tube("Toy track rail",[(tx+(rx+offset)*math.cos(i*math.tau/100),
           ty+(ry+offset)*math.sin(i*math.tau/100),.566) for i in range(101)],.017,brass)
for i in range(62):
    a=i*math.tau/62
    tangent=math.atan2(ry*math.cos(a),-rx*math.sin(a))
    s.box("Track sleeper",(tx+rx*math.cos(a),ty+ry*math.sin(a),.544),(.10,.25,.035),
          dark,.008,rot=(0,0,tangent))
for j in range(3):
    car=s.obj("Circling toy locomotive" if j==0 else f"Circling toy wagon {j}")
    paint=(brick,green,blue)[j]
    s.box("Painted train chassis",(0,0,.085),(.44,.255,.073),oak,.026,car)
    s.box("Painted toy train body",(.025,0,.171),(.305,.23,.133),paint,.029,car)
    if j==0:
        s.box("Locomotive cab",(-.103,0,.236),(.177,.259,.207),brick,.030,car)
        s.box("Cab roof",(-.105,0,.351),(.21,.29,.047),dark,.022,car)
        s.lathe("Locomotive smokestack",(.114,0,.23),[(.042,0),(.047,.093),(.059,.108)],brass,20,parent=car)
        s.oval("Front lamp",(.188,0,.206),(.026,.052,.047),lamp,car)
    for side in (-1,1):
        for x in (-.131,.131):
            s.oval("Wooden train wheel",(x,.139*side,.065),(.064,.024,.064),dark,car,sides=20)
    previous=None
    for f in range(1,102,4):
        a=-2.34+(f-1)/96*math.tau-j*.259
        angle=math.atan2(ry*math.cos(a),-rx*math.sin(a))
        if previous is not None:
            angle+=round((previous-angle)/math.tau)*math.tau
        key(car,"location",f,(tx+rx*math.cos(a),ty+ry*math.sin(a),.573))
        key(car,"rotation_euler",f,(0,0,angle))
        previous=angle

s.light("Pendant illuminating the bench",(-.73,1.05,2.15),(-.67,.8,1.19),74,(1,.45,.14),.21,"POINT")
s.light("Warm workshop fill",(1.35,-.40,2.17),(0,.6,1.17),151,(1,.55,.27),3)
s.light("Cool sky across the spruce",(-3,-1,7),(0,0,2.60),725,(.46,.67,1),6)
s.light("Warm reflection at snowy edge",(4,-4,4),(0,0,2.74),315,(1,.71,.54),5)
s.camera((2.85,-12.1,6.65),(-.06,.28,2.91),ortho=8.85)
s.finish(ROOT/"scenes/gnomes-christmas-workshop-beneath-snow/gnomes-christmas-workshop-beneath-snow-generated.blend",
         hero=5,end=96,samples=48)
