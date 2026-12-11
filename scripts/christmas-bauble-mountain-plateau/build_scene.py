"""A half-buried Christmas ornament on an open mountain plateau."""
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

s = Stage("A Christmas Bauble on the Mountain Plateau")
rng = random.Random(297)
snow=s.mat("Sunlit plateau powder",(.77,.86,.94),.80,texture=.123)
print_mat=s.mat("Compressed blue snow",(.40,.52,.63),.93)
glaze=s.mat("Mirror-polished cranberry red",(.59,.055,.078),.119,.90)
gold=s.mat("Fluted brass crown",(.61,.31,.069),.26,.77)
stripe=s.mat("Printed pale gold filigree",(.80,.52,.23),.32,.52)
coat=s.mat("Gnome • felt coat",(.052,.22,.24),.84,texture=.15)
hat=s.mat("Gnome • red wool cap",(.46,.062,.045),.79,texture=.13)
beard=s.mat("Gnome • flecked wool beard",(.78,.74,.61),.9,texture=.16)
boots=s.mat("Gnome • leather boots",(.076,.038,.024),.76)
skin=s.mat("Gnome • nose",(.56,.25,.14),.67)
s.world((.41,.60,.84),.48)
s.gradient_backdrop(49,(.56,.58,.71),(.12,.27,.53),.95)
s.group("Windswept snow and mountain ridges")
def ground(x,y):
    return .02*math.cos(x*2-y*1.2)+.027*math.sin(y*2.8+x*.8)+.09*math.sin(x*.64+y*.5)

s.patch("Snowdrifts across the plateau",(-44,44),(-15,55),(132,113),ground,snow)
for depth,y,height,scale in ((2,32,8.5,1.8),(1,24,6.6,1.35),(0,16,3.7,1.03)):
    stone=s.mat(f"Ridge {depth} • blue-gray exposed rock",(.17+depth*.034,.235+depth*.04,.30+depth*.05),.93)
    cap=s.mat(f"Ridge {depth} • high snow",(.77-depth*.085,.84-depth*.056,.91-depth*.034),.9)
    for i in range(-5,6):
        x=i*4.9*scale+rng.uniform(-1.2,1.2)
        peak=rng.uniform(height*.47,height)
        radius=rng.uniform(2.1,3.55)*scale
        mid=y+rng.uniform(-2,2)
        summit=(x+radius*rng.uniform(-.36,.32),mid+rng.uniform(-.8,1.3),peak)
        rim=[(x+math.cos(j*math.tau/9)*radius*rng.uniform(.67,1.18),
              mid+math.sin(j*math.tau/9)*radius*.66,-.16) for j in range(9)]
        belt=[tuple(Vector(summit).lerp(Vector(v),rng.uniform(.32,.73))) for v in rim]
        vertices=rim+belt+[summit]
        s.mesh("Angular mountain flank",vertices,
               [(j,(j+1)%9,(j+1)%9+9,j+9) for j in range(9)],stone)
        s.mesh("Irregular snowline and summit",vertices,
               [(j+9,(j+1)%9+9,18) for j in range(9)],cap)

s.group("Reflective ornament with a brass hanger")
center=Vector((.22,.14,.23))
radius=.84
s.oval("Polished glass Christmas bauble",center,(radius,)*3,glaze,sides=80)
axis=Vector((.29,-.11,.95)).normalized()
orientation=Vector((0,0,1)).rotation_difference(axis)
crown=s.obj("Tilted crown and loop",location=center+axis*.822)
crown.rotation_euler=orientation.to_euler()
s.lathe("Ribbed brass cap",(0,0,0),[(.136,0),(.146,.04),(.129,.129),(.121,.143)],
        gold,60,.058,crown)
s.tube("Wire hanger",[(.079*math.cos(i*math.tau/60),0,.205+.077*math.sin(i*math.tau/60))
                      for i in range(61)],.014,gold,crown)
for level in (-.10,-.053):
    r=math.sqrt((radius+.002)**2-level*level)
    s.tube("Fine gold line around glass",
           [tuple(center+orientation@Vector((r*math.cos(i*math.tau/128),
                                            r*math.sin(i*math.tau/128),level)))
            for i in range(129)],.0065,stripe)
for i in range(7):
    a=i*math.tau/7+.16
    for dim in (-1,1):
        dots=[]
        for k in range(7):
            t=k/6
            phi=a+dim*t*.23
            level=-.077+.062*math.sin(math.pi*t)
            r=math.sqrt((radius+.003)**2-level*level)
            dots.append(tuple(center+orientation@Vector((r*math.cos(phi),r*math.sin(phi),level))))
        s.tube("Printed scroll",dots,.006,stripe)
for i in range(11):
    a=math.tau*i/11
    x,y=center.x+.83*math.cos(a),center.y+.83*math.sin(a)
    s.oval("Powder banked against the glass",(x,y,ground(x,y)+.021),
           (rng.uniform(.12,.24),rng.uniform(.10,.20),rng.uniform(.052,.095)),snow)

s.group("The approaching gnome and bootprints")
gx,gy=-2.48,2.34
gz=ground(gx,gy)
s.oval("Felt coat",(gx,gy,gz+.42),(.228,.172,.32),coat)
for side in (-1,1):
    s.oval("Little leather boot",(gx+side*.106,gy-.043,gz+.12),(.11,.17,.12),boots)
    s.oval("Mitten",(gx+side*.21,gy-.057,gz+.40),(.078,.073,.10),hat)
s.oval("Beard",(gx,gy-.15,gz+.55),(.17,.11,.23),beard)
s.oval("Nose",(gx,gy-.243,gz+.69),(.096,.084,.063),skin)
s.lathe("Tall crooked wool cap",(gx,gy,gz),[(.20,.65),(.224,.73),(.16,.82),(.10,.95),(.053,1.09),(.012,1.20)],hat,40,.10)
for i in range(9):
    y=gy+.30+i*.37
    x=gx-.12*math.sin(i*.40)+(-1)**i*.091-i*.06
    s.oval("Compressed heel and toe",(x,y,ground(x,y)+.007),(.067,.122,.026),print_mat,
           rot=(0,0,-.22),sides=14)
s.light("Low sunlight",(-6,-4,6),(0,1,0),820,(1,.63,.40),4)
s.light("Blue fill over plateau",(6,6,7),(0,0,0),790,(.54,.72,1),7)
s.camera((2.28,-5.62,1.50),(-.29,2.17,.57),lens=49)
s.finish(ROOT/"scenes/christmas-bauble-mountain-plateau/christmas-bauble-mountain-plateau-generated.blend",samples=56)
