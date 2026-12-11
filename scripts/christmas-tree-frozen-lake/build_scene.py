"""A Christmas tree reflected in a frozen lake, with a low glide from shore."""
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

s = Stage("The Christmas Tree on the Frozen Lake")
rng = random.Random(657)
snow=s.mat("Lake-edge powder",(.79,.88,.95),.87,texture=.12)
frost=s.mat("Wind-scoured ice dust",(.39,.59,.73),.69,texture=.16)
ice=s.mat("Smooth blue lake ice",(.058,.123,.176),.18,.49,texture=.075)
needles=s.mat("Deep blue-green spruce",(.035,.095,.079),.78,texture=.19)
forest=s.mat("Dark spruce beyond lake",(.026,.061,.071),.88)
bark=s.mat("Frost-darkened bark",(.112,.064,.039),.91)
gold=s.mat("Gold star and caps",(.82,.42,.091),.21,.76)
ruby=s.mat("Polished red baubles",(.71,.036,.05),.23,.68)
warm=s.mat("Warm white bulbs",(1,.45,.11),.31,emission=6)
blue=s.mat("Ice blue bulbs",(.22,.62,1),.31,emission=4)
star_mat=s.mat("Lit gold star",(1,.61,.17),.35,emission=3.6)
s.world((.14,.28,.52),.32)
s.gradient_backdrop(33,(.25,.30,.51),(.025,.06,.18),.80)
s.group("Lake surface and drifts")
s.box("Continuous reflective lake surface",(0,7,-.12),(39,31,.24),ice,.045)
def shore(x,y):
    edge=-1.82+.22*math.sin(x*1.25)+.15*math.cos(x*2.0)
    return .112*math.tanh((edge-y)*3.4)+.025*math.sin(x*3.8+y*2.7)*min(1,max(0,edge-y))

s.patch("Powdered foreground shoreline",(-16,16),(-12,-1.24),(105,58),shore,snow)
s.patch("Snow-covered far bank",(-19,19),(10,25),(68,27),
        lambda x,y: .25*math.tanh((y-11.1+.56*math.sin(x*.32))*1.45),snow)
for i in range(86):
    x,y=rng.uniform(-13,13),rng.uniform(-1.8,13)
    if abs(x)<1 and -.75<y<5 and rng.random()<.81:
        continue
    s.oval("Flat drift of ice powder",(x,y,.002),(rng.uniform(.19,.67),rng.uniform(.046,.22),.009),
           frost if i%5 else snow,rot=(0,0,rng.uniform(-.53,.53)),sides=14)
for i in range(42):
    x,y=rng.uniform(-17,17),rng.uniform(11.4,21)
    s.spruce(x,y,.25,rng.uniform(1.19,3.2),rng.uniform(.34,.68),forest,frost,bark)

s.group("Decorated tree and star")
cy=3.12
height=3.35
s.spruce(0,cy,.02,height,1.03,needles,snow,bark)
warm_points,blue_points,ornaments=[],[],[]
for j,(z,r,count) in enumerate(((.54,1.05,20),(1.03,.80,17),(1.57,.69,15),
                                (2.12,.52,13),(2.56,.36,10),(2.95,.22,8))):
    for k in range(count):
        a=k*math.tau/count+j*.40
        p=(r*math.cos(a),cy+r*math.sin(a),z+.065*math.sin(a*3))
        bulb=(p,(.033,.033,.040))
        (blue_points if (k+j)%4==0 else warm_points).append(bulb)
        if (k+j)%4==1:
            ornaments.append(((p[0],p[1],p[2]-.081),(.061,.061,.068)))
s.balls("Warm twinkling bulbs",warm_points,warm)
s.balls("Blue twinkling bulbs",blue_points,blue)
s.balls("Red ornaments suspended from branches",ornaments,ruby)
star=[]
for i in range(10):
    angle=math.pi/2+i*math.tau/10
    radius=.28 if i%2==0 else .125
    star.append((radius*math.cos(angle),cy-.115,3.54+radius*math.sin(angle)))
s.mesh("Five pointed star topper",star,[tuple(range(10))],star_mat)
s.tube("Gold star edge",star+[star[0]],.025,gold)
for j,z in enumerate((.68,1.46,2.46,3.51)):
    s.light(f"Warm tree glow {j}",(-.17,cy-.62,z),(0,cy,z),12 if j<3 else 14,(1,.42,.10),.25,"POINT")

s.group("Shore bauble and camera glide")
bx,by=-.69,-2.93
bz=shore(bx,by)+.15
s.oval("Red bauble at the lake shore",(bx,by,bz),(.217,.217,.217),ruby,sides=48)
s.lathe("Little fluted brass ferrule",(bx,by,bz),[(.066,.189),(.067,.216),(.054,.252)],gold,28,.08)
s.tube("Shore ornament wire loop",[(bx+.040*math.cos(i*math.tau/40),by,bz+.271+.035*math.sin(i*math.tau/40))
                                   for i in range(41)],.008,gold)
s.light("Side lighting across the lake",(-4,1,7),(0,3,0),850,(.31,.55,1),8)
s.light("Rose glow on distant snow",(6,13,8),(0,4,0),680,(.75,.43,.57),7)
s.light("Soft fill above the shore",(-3,-5,4),(bx,by,0),220,(.53,.67,1),4)
poses = ((1,(-.97,-4.0,.33),(bx,-1.04,.26),42),
         (32,(-.79,-3.48,.53),(-.31,1.98,1.20),35),
         (64,(-.56,-3.29,.63),(-.02,3.11,1.48),36),
         (96,(-.04,-3.12,.69),(0,3.16,1.52),35))
cam=s.camera(poses[0][1],poses[0][2],lens=poses[0][3])
for f,pos,target,lens in poses:
    key(cam,"location",f,pos)
    key(cam,"rotation_euler",f,(Vector(target)-Vector(pos)).to_track_quat("-Z","Y").to_euler())
    key(cam.data,"lens",f,lens)
s.finish(ROOT/"scenes/christmas-tree-frozen-lake/christmas-tree-frozen-lake-generated.blend",hero=89,end=96)
