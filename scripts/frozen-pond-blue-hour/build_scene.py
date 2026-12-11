"""Low winter view of ice skates, etched tracks, and wind in the reeds."""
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

s=Stage("A Frozen Pond at Blue Hour")
rng=random.Random(37)
snow=s.mat("Bank • blue snow",(.73,.84,.96),.75,texture=47)
ice=s.mat("Pond • steel-blue ice",(.112,.235,.342),.23,.31,texture=77,stretch=(1,2.5,.5))
rough=s.mat("Pond • veil of powdered frost",(.55,.71,.86),.53,texture=98)
scratch=s.mat("Ice • fresh blade cut",(.69,.84,.95),.39,.13)
leather=s.mat("Skate • warm ivory leather",(.87,.777,.606),.53,texture=79)
sole=s.mat("Skate • dark sole",(.083,.048,.034),.53)
steel=s.mat("Skate • sharpened steel",(.40,.48,.54),.25,.78)
lace=s.mat("Skate • wheat laces",(.72,.573,.355),.69)
reed=s.mat("Reeds • winter ochre",(.377,.227,.104),.74,texture=49)
bark=s.mat("Far shore • indigo bark",(.083,.075,.071),.80)
trees=s.mat("Far shore • spruce silhouettes",(.033,.092,.117),.78)
flurry=s.mat("Flakes over the pond",(.84,.93,1),.50,emission=.20)

s.box("Clear blue ice sheet",(0,3.20,-.035),(13,13,.11),ice,.024)
def shore(x,y):
    edge=.235+.029*math.sin(x*2.3)-.075*math.cos(x*.67)
    return edge*max(0,min(1,(-1.26-y+.16*math.cos(x*1.5))/.85))-.016
s.patch("Near bank • rounded snow",(-6.7,6.7),(-4.95,-.88),(110,50),shore,snow)
def far(x,y):
    return .020+(.14+.10*math.sin(x*.94)**2)*min(1,max(0,(y-6.7)/.95))
s.patch("Far shore • uneven snow",(-9,9),(6.48,10.5),(85,30),far,snow)

def lane(y):
    return -.82+1.17*math.sin(.78*(y-.12))+.168*y
for j,offset in enumerate((-.126,.133,.277)):
    points=[]
    for i in range(102):
        y=-1.30+7.24*i/101
        x=lane(y)+offset+.025*math.sin(y*5+j)
        points.append((x,y,.025))
    s.tube("Ice • curving skate trace",points,.010 if j<2 else .004,scratch)
pockets=[]
for i in range(69):
    x,y=rng.uniform(-6.1,6.1),rng.uniform(-1.29,6.7)
    if abs(x-lane(y))<.35:
        continue
    r=rng.uniform(.045,.189)
    pockets.append(((x,y,.020),(r*2.6,r,.006+r*.009)))
s.balls("Windblown spots on ice",pockets,rough,sides=9)

s.group("Skates on the bank")
for k,(x,y,turn) in enumerate(((-1.09,-2.16,.26),(-.68,-1.86,-.16))):
    root=s.obj(f"Ice skate {k+1}",location=(x,y,max(.048,shore(x,y))+.011))
    root.rotation_euler.z=turn
    s.box("Skate • heel and sole",(0,-.006,.132),(.272,.629,.075),sole,.033,root)
    s.oval("Skate • rounded toe",(0,-.134,.242),(.139,.221,.112),leather,root)
    s.box("Skate • high leather ankle",(0,.112,.282),(.253,.252,.375),leather,.087,root,rot=(.20,0,0))
    s.oval("Skate • dark cuff opening",(0,.136,.469),(.100,.085,.027),sole,root)
    for side in (-1,1):
        s.tube("Skate • stitched side seam",[(side*.126,-.251,.214),(side*.137,-.061,.191),
               (side*.115,.112,.199),(side*.123,.175,.288),(side*.115,.202,.377)],.008,lace,root)
    for i in range(6):
        y=-.185+i*.057
        z=.341+i*.021
        x=.068-.003*i
        for d in (-1,1):
            s.oval("Skate • lace eyelet",(d*x,y,z),(.011,.011,.008),steel,root,sides=9)
        s.tube("Skate • crossed lace",[(-x,y,z),(.005,y+.018,z+.016),(x,y+.037,z+.022)],.010,lace,root)
    for side in (-1,1):
        s.tube("Skate • tied lace loop",[(0,.141,.455),(side*.088,.134,.486),(side*.117,.154,.475),
               (side*.071,.171,.449),(0,.141,.455)],.010,lace,root)
    for y in (-.19,.185):
        s.box("Skate • steel blade support",(0,y,.090),(.045,.073,.105),steel,.012,root)
    s.tube("Skate • sharpened blade",[(0,-.346,.066),(0,-.310,.034),(0,-.243,.023),(0,.237,.023),(0,.303,.047)],.018,steel,root)
    for i in range(5):
        y=-.292-.014*i
        s.box("Skate • toe pick",(0,y,.023+i*.005),(.036,.016,.015),steel,.002,root)

s.group("Far shore and reeds")
for i in range(24):
    x=-8.2+i*.705+rng.uniform(-.12,.14)
    y=rng.uniform(7.2,9.4)
    s.spruce(x,y,far(x,y),rng.uniform(1.55,3.5),rng.uniform(.30,.59),trees,rough,bark)
for index,(x,y) in enumerate(((-2.41,-1.84),(-2.14,-1.61),(.95,-1.79),(1.48,-1.64))):
    root=s.obj("Reeds • wind sway",location=(x,y,max(.023,shore(x,y))))
    for i in range(9):
        a=rng.uniform(-.14,.14)
        h=rng.uniform(.20,.49)
        stem=[(a,0,0),(a*1.09,.035,h*.55),(a*1.60,.05,h)]
        s.tube("Reed • dried stem",stem,.008,reed,root)
        s.oval("Reed • seed head",stem[-1],(.015,.012,h*.102),reed,root)
    for f in (1,22,46,69,84):
        key(root,"rotation_euler",f,(0,.14*math.sin(f*.086+index),.055*math.sin(f*.11)))

flakes=[]
for _ in range(98):
    x,y,z=rng.uniform(-4.5,4.5),rng.uniform(-2.1,6.8),rng.uniform(.24,2.85)
    r=rng.uniform(.008,.024)
    flakes.append(((x,y,z),(r,r,r*1.15)))
fall=s.balls("Snowflakes • drifting over the ice",flakes,flurry,sides=8)
key(fall,"location",1,(-.05,0,.25))
key(fall,"location",84,(.51,.07,-.34))
s.gradient_backdrop(11,(.405,.238,.296),(.069,.142,.327),.77)
s.world((.18,.28,.48),.26)
s.light("Last light • lilac reflection",(-2.7,5.6,5.6),(0,1,.0),787,(.57,.68,1),4.7)
s.light("Low twilight • bronze line",(3.5,3.2,2.3),(0,-1.7,.10),483,(1,.62,.37),4.0)
s.light("Quiet blue fill",(-2.7,-4.4,3.4),(0,-.4,.37),265,(.58,.78,1),4.5)
s.camera((-1.18,-4.81,1.03),(.31,2.23,.70),lens=33,focus=(-.69,-1.80,.31),fstop=7.0)
s.finish(ROOT/"scenes/frozen-pond-blue-hour/frozen-pond-blue-hour-generated.blend",hero=28,end=84,size=(1200,900))
