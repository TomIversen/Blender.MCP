"""Rain streaks past a tram window above a ticket and folded umbrella."""
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scene_tools import Stage, key
from rain_material import configure_rainwater

ROOT = Path(__file__).resolve().parents[2]
TAU = math.tau

s=Stage("Rain on the Tram Table")
r=random.Random(672)
mat=s.mat
walnut=mat("Varnished dark walnut",(.175,.065,.031),.28,.17,texture=22,stretch=(.38,7,1))
inside=mat("Tram interior enamel",(.055,.103,.11),.47,.23,texture=22)
rubber=mat("Black window rubber",(.025,.037,.037),.80)
chrome=mat("Brushed window chrome",(.35,.37,.35),.26,.75)
fabric=mat("Wet burgundy umbrella fabric",(.19,.028,.041),.31,texture=45)
ticket=mat("Faded ticket card",(.79,.56,.275),.82,texture=35)
ink=mat("Navy ticket printing",(.065,.08,.095),.78)
water=mat("Rainwater • clear refraction",(1,1,1))
configure_rainwater(water)
s.group("Tram window, wall and table")
s.box("Walnut table",(.02,-1.20,.79),(5.35,2.05,.15),walnut,.058)
s.box("Table chrome edge",(.00,-2.20,.796),(5.33,.034,.052),chrome,.018)
s.box("Enamel wall below window",(0,.03,.435),(9,.31,.87),inside,.04)
s.box("Lower sill",(0,-.15,1.00),(8.8,.41,.23),inside,.035)
s.box("Upper header",(0,.03,3.32),(9,.38,.58),inside,.038)
for x in (-2.68,2.68):
    s.box("Window jamb",(x,.005,2.18),(.23,.37,2.57),inside,.035)
    s.box("Inner window gasket",(x*.956,-.204,2.17),(.054,.042,2.29),rubber,.012)
for z in (1.12,3.01):
    s.box("Window gasket",(0,-.201,z),(5.24,.044,.058),rubber,.013)
s.tube("Window sill trim",[(-3,-.371,1.025),(3,-.371,1.025)],.022,chrome)
s.group("Ticket and closed umbrella")
stub=s.obj("Tram ticket",location=(-.75,-1.43,.879))
stub.rotation_euler.z=-.21
s.box("Card with rounded corners",(0,0,0),(.99,.53,.017),ticket,.041,stub)
s.text("Printed heading","TRAM TICKET",(0,.098,.012),.122,ink,stub,angle=(0,0,0))
s.text("Printed route and fare","LINE 07   /   SINGLE",(0,-.089,.012),.070,ink,stub,angle=(0,0,0))
for j in range(16):
    s.box("Perforated edge",(-.411+j*.055,-.197,.011),(.023,.008,.003),ink,.001,stub)
umbrella=s.obj("Closed umbrella",location=(1.26,-1.30,.996))
umbrella.rotation_euler=(0,-.05,.16)
for j in range(8):
    a=j*TAU/8
    entries=[(.053,.304),(.118,.167),(.145,-.13),(.12,-.42),(.063,-.76),(.014,-.84)]
    points=[(x,radius*math.cos(a),radius*math.sin(a)) for radius,x in entries]
    following=[(x,radius*.86*math.cos(a+TAU/8),radius*.86*math.sin(a+TAU/8)) for radius,x in entries]
    s.mesh("Umbrella folded panel",points+following,[(i,i+1,i+7,i+6) for i in range(5)],fabric,umbrella)
    s.tube("Stitched canopy fold",points,.012,rubber,umbrella)
s.tube("Umbrella shaft",[(.31,0,0),(.58,0,0)],.022,chrome,umbrella)
s.tube("Curved umbrella handle",[(.57+.13*math.sin(j*math.pi/18),.13*(1-math.cos(j*math.pi/18)),0)
                                for j in range(19)],.041,rubber,umbrella)
s.balls("Beaded water on folded canopy",
        [((r.uniform(-.42,.08),r.uniform(-.07,.07),r.uniform(.105,.138)),(.019,.013,.008))
         for _ in range(26)],water,umbrella,sides=9)
s.group("Street and passing tram")
street=mat("Damp evening pavement",(.032,.044,.066),.39,.17,texture=19)
wall=mat("Blue brick beyond the tracks",(.074,.099,.151),.79,texture=21)
lighted=mat("Lit windows on the far side of the street",(.55,.30,.106),.73,emission=1.5)
tram_blue=mat("Passing tram • faded teal",(.061,.29,.34),.57,texture=21)
tram_cream=mat("Passing tram • cream belt",(.50,.54,.42),.58)
tram_windows=mat("Passing tram • bright amber windows",(1,.53,.16),.55,emission=5)
s.box("Street beyond glass",(0,5,-.07),(35,19,.20),street,.02)
for y in (2.22,3.66):
    s.tube("Tram rail",[(-15,y,.051),(15,y,.051)],.038,chrome)
for j in range(9):
    x=j*3.1-12.4
    h=r.uniform(4.5,9)
    s.box("Street facade",(x,8.9,h/2),(3.02,.9,h),wall,.04)
    for row in range(3):
        for dx in (-.84,0,.84):
            z=1.45+row*1.39
            if r.random()>.33:
                s.box("Warm distant apartment window",(x+dx,8.41,z),(.42,.041,.58),lighted,.01)
tram=s.obj("Passing tram and reflection rig")
s.box("Streetcar body",(0,2.75,1.43),(5.4,1.25,1.72),tram_blue,.23,tram)
s.box("Streetcar upper belt",(0,2.75,2.26),(5.18,1.18,.28),tram_cream,.092,tram)
s.box("Streetcar roof",(0,2.75,2.44),(4.92,1.09,.18),inside,.076,tram)
for j in range(6):
    x=-1.98+j*.792
    s.box("Streetcar window",(x,2.113,1.88),(.64,.039,.59),tram_windows,.047,tram)
    s.box("Streetcar mullion",(x+.04,2.078,1.88),(.030,.02,.58),rubber,.006,tram)
for x in (-1.73,1.68):
    s.oval("Streetcar steel wheel",(x,2.27,.60),(.29,.13,.29),rubber,tram)
    lamp=s.light("Moving warm reflection",(x,1.78,1.88),(x,-1.30,.8),34,(1,.45,.135),.36,"POINT")
    lamp.parent=tram
for f,x in ((1,-11),(22,-7),(49,-.66),(78,7.3),(96,11.6)):
    key(tram,"location",f,(x,0,0))

s.group("Rain on the window")
for j in range(71):
    x=r.uniform(-2.63,2.63)
    z=r.uniform(1.16,3.01)
    a=r.uniform(.007,.017)
    s.oval("Stationary bead on the glass",(x,-.228,z),(a,.007,a*1.47),water,sides=10)
for j in range(18):
    x=r.uniform(-2.52,2.50)
    start=r.uniform(1.89,3.03)
    a=r.uniform(.013,.023)
    drop=s.obj("Sliding raindrop")
    s.oval("Round rain drop",(0,-.242,0),(a,a*.35,a*1.48),water,drop,sides=13)
    s.tube("Tapered wet trail",[(.002,-.240,.008),(.008,-.240,.061),(-.006,-.240,.126),
                              (.000,-.240,.181)],.0028,water,drop)
    for f,z in ((1,start),(31,start-.17),(65,max(1.12,start-.53)),(96,max(1.10,start-.76))):
        key(drop,"location",f,(x+.016*math.sin(f*.07+j),0,z))
s.world((.24,.33,.57),.29)
s.light("Soft reading light",(-2.9,-3.8,4.4),(0,-1.1,.85),360,(.81,.88,1),3.5)
s.light("Cold street glow",(1,2.3,4.2),(0,-1,1.1),250,(.40,.67,1),5)
s.camera((-.13,-4.0,1.78),(0,-.71,1.51),lens=30,focus=(0,-.76,1.34),fstop=4.4)
s.finish(ROOT/"scenes/rain-on-the-tram-table/rain-on-the-tram-table-generated.blend",hero=54,end=96,samples=40)
