"""A mountaintop weather station catches the first light above a cloud deck."""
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

s=Stage("A Weather Station Above the Clouds")
r=random.Random(967)
mat=s.mat
stone=mat("Angular violet-gray mountain rock",(.17,.188,.24),.92,texture=12)
shale=mat("Cool shadowed slate",(.10,.122,.17),.89,texture=14)
pale=mat("Pale granite facets",(.29,.30,.34),.86,texture=19)
snow=mat("Snow tucked into the scree",(.67,.77,.84),.88,texture=24)
ice=mat("Metal weather station mast",(.42,.48,.51),.33,.65,texture=29)
red=mat("Orange-red instrument housings",(.61,.162,.063),.60,texture=31)
shell=mat("Pale enamel station walls",(.42,.52,.57),.68,texture=25)
navy=mat("Dark sheet-metal station trim",(.037,.075,.115),.46,.30)
lamp=mat("Warm station window",(.93,.48,.15),.41,emission=2.4)
cloud=mat("Soft cloud banks",(.59,.69,.78),.93,emission=.29,texture=5.4)
s.group("Exposed summit and neighboring peak")
def crag(name,x,y,levels,count):
    verts=[]
    for j,(rx,ry,z) in enumerate(levels):
        for i in range(count):
            a=i*TAU/count+.07*math.sin(j*1.8+i*3)
            k=r.uniform(.82,1.17)
            verts.append((x+rx*math.cos(a)*k,y+ry*math.sin(a)*k,z+r.uniform(-.13,.12)))
    faces=[]
    for j in range(len(levels)-1):
        for i in range(count):
            a=j*count+i
            b=j*count+(i+1)%count
            faces.extend(((a,b,b+count),(a,b+count,a+count)))
    faces.append(tuple(range(len(verts)-count,len(verts))))
    ob=s.mesh(name,verts,faces,stone)
    ob.data.materials.append(shale)
    ob.data.materials.append(pale)
    for p in ob.data.polygons:
        p.material_index=r.choices((0,1,2),(6,3,1))[0]
crag("Foreground summit",(-1.0),-.25,((4.8,4.6,-1.10),(3.72,3.7,1.35),(2.31,2.05,2.38),
                                     (1.32,1.49,2.58)),17)
crag("Far peak revealed above clouds",5.8,15.6,((5.7,5.1,-1.3),(4.1,3.8,.75),(2.38,2.47,2.33),
                                                  (1.12,1.68,3.19),(.137,.17,4.46)),13)
crag("Second crag behind the far peak",8.81,18.2,((4.6,4.3,-1.54),(3.0,2.8,1.23),
                                              (1.85,1.51,2.29),(.112,.11,3.69)),12)
for j in range(21):
    x=r.uniform(-2.35,.36)
    y=r.uniform(-1.50,1.19)
    if x < -1.92 or y < -.73 or (x>.05 and y<.2):
        radius=r.uniform(.07,.27)
        s.oval("Summit scree",(x,y,2.566),(radius,radius*.73,radius*.50),
               snow if j%5==0 else r.choice((stone,shale,pale)),rot=(.24,.39,x),sides=10)
s.group("Cloud deck with drifting foreground veil")
s.patch("Soft light under the distant cloud deck",(-53,53),(-12,75),(55,56),
        lambda x,y:.68+.21*math.sin(x*.49+y*.37)+.21*math.cos(y*.71-x*.28),cloud)
deck=s.obj("Cloud bands clearing the distant peak")
far=[]
for j in range(122):
    x=r.uniform(-27,29)
    y=r.uniform(4.5,38.0)
    a=r.uniform(1.2,4.9)
    z=r.uniform(.47,1.32)
    far.append(((x,y,z),(a,a*r.uniform(.68,1.21),r.uniform(.29,.74))))
s.balls("Layered distant cloud billows",far,cloud,deck,sides=13)
veil=s.obj("Veil over the far summit")
near=[]
for j in range(29):
    x=r.uniform(1.88,8.30)
    y=r.uniform(10.3,18.0)
    z=r.uniform(1.15,1.82)
    near.append(((x,y,z),(r.uniform(.83,2.91),r.uniform(.86,2.42),r.uniform(.33,.61))))
s.balls("Lifting veil and trailing cloud bank",near,cloud,veil,sides=18)
for f,(x,y,z) in ((1,(.0,.0,1.84)),(35,(.58,.25,1.25)),(65,(1.29,1.09,.55)),(96,(2.50,1.64,.14))):
    key(veil,"location",f,(x,y,z))
for f,x in ((1,-.65),(42,.15),(96,1.28)):
    key(deck,"location",f,(x,0,0))

s.group("Shelter, instruments and rotating cups")
s.box("Bolted concrete hut footing",(-1.42,.31,2.60),(1.72,1.47,.23),pale,.044)
s.box("Weatherproof instrument hut",(-1.42,.31,3.28),(1.54,1.27,1.21),shell,.052)
s.box("Roof of the shelter",(-1.42,.32,3.93),(1.74,1.49,.15),navy,.035,rot=(.05,0,0))
s.box("Safety orange station door",(-1.72,-.344,3.31),(.49,.066,1.01),red,.019)
s.box("Warm window in the hut",(-1.03,-.35,3.42),(.382,.048,.340),lamp,.023)
s.box("Window bar",(-1.03,-.379,3.42),(.035,.025,.34),navy,.005)
s.oval("Cabinet door handle",(-1.55,-.40,3.33),(.040,.025,.026),ice)
s.text("Station identifier","RIDGE 07",(-1.10,-.394,3.76),.107,navy)
for y in (-.98,-.55,-.16,.26):
    s.box("Low roof antenna segments",(-1.48,y,4.08),(.26,.039,.034),ice,.006)
s.tube("Antenna upright",[(-1.48,-.01,3.97),(-1.48,-.01,4.33)],.029,ice)
mx,my=.26,-.31
s.lathe("Concrete instrument mounting",(mx,my,2.38),[(.29,0),(.31,.09),(.27,.19)],pale,36)
s.tube("Instrument mast",[(mx,my,2.55),(mx,my,4.57)],.041,ice)
s.tube("Sensor arm",[(mx-.39,my,3.76),(mx+.33,my,3.76)],.032,ice)
for j in range(6):
    s.lathe("Stacked radiation shield",(mx+.29,my,3.44+j*.069),
            [(.15,-.02),(.164,.0),(.128,.028)],shell,24)
rotor=s.obj("Spinning anemometer",location=(mx,my,4.58))
for i in range(3):
    a=i*TAU/3
    s.tube("Anemometer arm",[(0,0,0),(.33*math.cos(a),.33*math.sin(a),0)],.025,ice,rotor)
    s.oval("Anemometer cup",(.33*math.cos(a),.33*math.sin(a),.009),(.114,.083,.064),
           red,rot=(0,0,a),parent=rotor,sides=24)
s.oval("Hub at the masthead",(0,0,0),(.082,.080,.098),navy,rotor)
for f in (1,16,32,48,64,80,96):
    key(rotor,"rotation_euler",f,(0,0,(f-1)*.238+.00063*(f-1)**2))
s.world((.25,.37,.58),.38)
s.gradient_backdrop(47,(.68,.45,.49),(.17,.26,.50),.72)
s.collection.objects["Distant sky gradient"].scale=(2.4,1.0,3.7)
dawn=s.light("First warm light across the ridge",(-4.3,2.3,6.0),(-.6,0,2.7),0,(1,.50,.26),4.4)
for f,e in ((1,95),(28,165),(66,750),(96,940)):
    key(dawn.data,"energy",f,e)
s.light("Sky bounce above clouds",(4.0,-3.0,7.4),(-.9,0,2.9),615,(.56,.72,1),7.5)
s.camera((2.2,-8.9,5.72),(.48,2.67,3.17),lens=38)
s.finish(ROOT/"scenes/weather-station-above-the-clouds/weather-station-above-the-clouds-generated.blend",hero=76,end=96,samples=37)
