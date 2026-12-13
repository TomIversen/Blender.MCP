"""A hand-cranked proof press revealing a two-color poster."""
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

s=Stage("A Printshop in Two Colors")
r=random.Random(96)
mat=s.mat
oak=mat("Ink-dark oak counter",(.185,.085,.043),.72,texture=22,stretch=(.35,5,1))
walnut=mat("Printer's walnut drawers",(.29,.132,.064),.68,texture=22)
iron=mat("Cast press iron",(.049,.096,.105),.37,.53,texture=33)
steel=mat("Polished metal rails",(.31,.37,.37),.27,.70)
steel_dark=mat("Lead type and dark steel",(.19,.22,.23),.42,.68)
rubber=mat("Black roller rubber",(.027,.023,.023),.63,texture=35)
paper=mat("Cream cotton printing stock",(.92,.79,.57),.87,texture=50)
navy=mat("First pass • navy printer's ink",(.040,.115,.151),.70)
red=mat("Second pass • vermilion printer's ink",(.63,.095,.048),.74)
back=mat("Printshop plaster",(.29,.24,.176),.91,texture=17)
s.group("Print shop, type tray and drying rack")
s.box("Crowded oak countertop",(0,.46,-.15),(13.4,9.4,.32),oak,.073)
s.box("Plaster wall",(0,4,2.0),(14,.26,5.0),back,.025)
for x in (-3.1,-1.0,1.1,3.2):
    s.box("Letterpress shelving upright",(x,3.69,1.14),(.067,.22,2.48),walnut,.012)
s.box("Rear wall shelf",(.21,3.75,1.13),(7.0,.56,.112),walnut,.019)
tray=s.obj("Shallow type tray",location=(-2.08,.29,.11))
tray.rotation_euler.z=-.16
s.box("Type-case base",(0,0,0),(1.58,1.92,.14),walnut,.023,tray)
for x in (-.79,.79):
    s.box("Type-case side",(x,0,.104),(.078,1.93,.17),oak,.016,tray)
for j in range(7):
    y=-.96+j*.32
    s.box("Type-case wooden divider",(0,y,.094),(1.55,.036,.12),oak,.006,tray)
    if j==6:
        continue
    for k in range(4):
        x=-.60+k*.385
        for p in range(r.randint(1,3)):
            dx=r.uniform(-.12,.09)
            dy=r.uniform(.044,.23)
            s.box("Lead letter sort",(x+dx,y+dy,.115),(.09,.11,r.uniform(.08,.16)),steel_dark,.007,tray)
        s.text("Label in type drawer",chr(65+j*4+k),(x,y+.04,.171),.066,paper,tray,angle=(0,0,0))
for x in (1.92,3.24):
    for y in (1.44,2.85):
        s.box("Drying rack upright",(x,y,.72),(.091,.094,1.42),walnut,.016)
for z in (.34,.66,.97,1.28):
    for x in (1.99,3.17):
        s.box("Drying rack slide",(x,2.152,z),(.113,1.42,.052),walnut,.013)
    s.box("Paper drying flat",(2.56,2.11,z+.025),(1.02,1.28,.018),paper,.010)
    for j in range(3):
        s.box("Ink on drying print",(2.28+j*.219,2.16,z+.036),(.13,.76,.006),
              navy if j%2 else red,.009)

s.group("Proof press and hand crank")
s.box("Cast iron proof press base",(0,.12,.22),(2.58,3.12,.40),iron,.107)
s.box("Type bed",(0,.12,.475),(1.97,2.69,.15),steel,.037)
s.box("Inked relief plate",(0,.14,.568),(1.57,2.18,.036),navy,.013)
for side in (-1,1):
    s.box("Proof press rails",(side*1.08,.14,.492),(.14,2.72,.16),steel,.020)
    for y in (-1.16,1.39):
        s.box("Rail end stop",(side*1.08,y,.63),(.234,.24,.28),iron,.046)
car=s.obj("Roller carriage")
s.beam("Rubber roller",(-.99,0,.80),(.99,0,.80),.43,.43,rubber,car)
for side in (-1,1):
    s.box("Rolling bearing block",(side*1.12,0,.778),(.23,.33,.45),iron,.039,car)
    s.oval("Roller bearing",(side*1.27,0,.82),(.073,.103,.103),steel,car)
    for y in (-.098,.098):
        s.oval("Steel slide wheel",(side*1.093,y,.539),(.085,.085,.092),steel_dark,car)
crank=s.obj("Hand crank",parent=car,location=(1.34,0,.82))
s.tube("Crank arm",[(0,0,0),(.14,0,0),(.14,0,.415),(.28,0,.415)],.045,steel,crank)
s.oval("Wooden crank knob",(.351,0,.415),(.133,.088,.088),walnut,crank)
for f,y,a in ((1,-1.14,0),(9,-1.14,0),(25,-.38,3.5),(43,.55,8.6),(54,1.13,11.8),(96,1.22,12.3)):
    key(car,"location",f,(0,y,0))
    key(crank,"rotation_euler",f,(a,0,0))

s.group("Paper proof, navy plate and off-register red ink")
page=s.obj("Paper lifting from the inked plate",location=(0,-.954,.625))
s.box("Sheet of cotton paper",(0,1.025,0),(1.46,2.05,.022),paper,.019,page)
art=s.obj("Revealed printed artwork",parent=page,location=(0,0,-.035))
s.text("Top letterpress line","COAST",(0,1.70,.005),.321,navy,art,angle=(0,0,0))
s.text("Small letterpress line","B Y   R A I L",(0,1.43,.005),.117,navy,art,angle=(0,0,0))
for j in range(4):
    y=.35+j*.122
    s.tube("Navy sea waves",[(-.54+1.08*i/48,y+.031*math.sin(i*TAU/18+j*.62),.009)
                            for i in range(49)],.012,navy,art)
for j in range(3):
    y=.340+j*.122
    s.tube("Second ink plate slightly shifted",[(-.50+1.08*i/48,y+.031*math.sin(i*TAU/18+j*.62),.011)
                                                for i in range(49)],.007,red,art)
s.mesh("Navy mountain silhouette",[(-.52,.77,.012),(-.19,1.22,.012),(.088,.85,.012),
       (.239,1.05,.012),(.55,.77,.012)],[(0,1,2,3,4)],navy,art)
s.lathe("Red sun printed over the first ink",(.218,1.145,.011),[(.126,0),(.126,.006)],red,64,parent=art)
s.text("Small print run caption","EVENING SERVICE  /  07",(0,.169,.008),.059,navy,art,angle=(0,0,0))
for f,z in ((1,-.060),(49,-.060),(57,.015),(96,.015)):
    key(art,"location",f,(0,0,z))
for f,a in ((1,0),(54,0),(70,.322),(88,.835),(96,.835)):
    key(page,"rotation_euler",f,(a,0,0))
s.world((.28,.34,.43),.26)
s.light("Printshop window",(-3.8,-3.0,5.8),(0,0,.7),570,(1,.78,.50),4)
s.light("Cool reflection off machine rails",(3.8,1.8,4.4),(0,0,.6),335,(.61,.77,1),4.7)
s.camera((3.5,-7.1,6.2),(.0,.48,.58),ortho=7.20)
s.finish(ROOT/"scenes/printshop-in-two-colors/printshop-in-two-colors-generated.blend",hero=92,end=96,samples=44)
