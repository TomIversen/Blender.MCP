"""A moored fishing boat at a snowy quay, with moving lamp reflections."""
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

s=Stage("Polar Night at the Quay")
rng=random.Random(30)
water=s.mat("Harbor • moving blue water",(.031,.100,.154),.19,.42)
snow=s.mat("Quay • icy snow",(.76,.85,.95),.72,texture=55)
concrete=s.mat("Quay • wet blue-grey stone",(.135,.182,.212),.40,texture=41)
wood=s.mat("Quay • saturated timber",(.205,.087,.039),.63,texture=33)
blue=s.mat("Hull • old navy paint",(.032,.147,.214),.39,.23,texture=47)
red=s.mat("Hull • red antifouling paint",(.351,.065,.048),.46)
cream=s.mat("Wheelhouse • off-white paint",(.59,.590,.52),.39,texture=58)
glass=s.mat("Wheelhouse • dark glass",(.035,.095,.125),.20,.32)
rope=s.mat("Mooring • worn hemp",(.442,.286,.129),.78,texture=71)
steel=s.mat("Railings and gear • salt-worn steel",(.21,.299,.326),.42,.58)
amber=s.mat("Work light • warm glass",(1,.50,.128),.35,emission=6)
flakes=s.mat("Snow drifting through the lamp",(.89,.95,1),.50,emission=.12)

n,l=water.node_tree.nodes,water.node_tree.links
noise=n.new("ShaderNodeTexNoise")
noise.noise_dimensions="4D"
noise.inputs["Scale"].default_value=4.6
noise.inputs["Detail"].default_value=3.2
bump=n.new("ShaderNodeBump")
bump.inputs["Distance"].default_value=.094
bump.inputs["Strength"].default_value=.38
l.new(noise.outputs["Fac"],bump.inputs["Height"])
l.new(bump.outputs["Normal"],s.shader(water).inputs["Normal"])
key(noise.inputs["W"],"default_value",1,.17)
key(noise.inputs["W"],"default_value",96,1.48)

s.box("Harbor • water surface",(0,0,-.056),(26,27,.11),water,0)
s.box("Quay • heavy stone wall",(0,2.24,.275),(10.4,1.57,.69),concrete,.055)
s.box("Quay • wooden fender edge",(0,1.445,.562),(10.4,.24,.205),wood,.034)
for i in range(17):
    x=-4.85+i*.608
    s.box("Quay • jointed paving slab",(x,2.18,.638),(.585,1.07,.091),concrete,.025)
    s.box("Quay • uneven blanket of snow",(x,2.552,.710),(.60,.802,.11+rng.uniform(0,.035)),snow,.044)
    if i%2==0:
        s.box("Quay • dark rubber fender",(x,1.309,.308),(.185,.103,.409),wood,.026)
for x in (-1.68,2.10):
    s.lathe("Quay • cast bollard",(x,1.65,.673),[(.102,0),(.115,.036),(.062,.081),(.062,.229),(.099,.251)],steel,20)
for i in range(3):
    x=-2.58+.48*i
    s.box("Quay • empty fish crate",(x,2.32,.814),(.402,.36,.246),wood,.031)
    s.box("Quay • snow on crate",(x,2.31,.955),(.394,.351,.048),snow,.025)

s.group("Fishing boat and rig")
boat=s.obj("Fishing boat • rocking root",location=(-.43,.52,0))
# Broad stern, pointed bow, and a deeper waterline taper.
stations=[(-2.12,.49),(-1.76,.65),(-.90,.736),(.24,.71),(1.04,.60),(1.69,.39),(2.15,.035)]
verts=[]
for x,r in stations:
    bow=max(0,(x-.8)/1.35)
    contour=[(-r,.635+.15*bow),(-r*.97,.376),(-r*.73,.097),(-r*.32,-.195),(r*.32,-.195),(r*.73,.097),(r*.97,.376),(r,.635+.15*bow)]
    verts.extend((x,y,z) for y,z in contour)
faces=[]
for i in range(len(stations)-1):
    for j in range(7):
        faces.append((i*8+j,i*8+j+1,(i+1)*8+j+1,(i+1)*8+j))
faces.extend([tuple(reversed(range(8))),tuple(range(len(verts)-8,len(verts)))])
hull=s.mesh("Fishing boat • shaped wooden hull",verts,faces,blue,boat)
hull.data.materials.append(red)
for poly in hull.data.polygons:
    poly.use_smooth=poly.index<len(faces)-2
    if poly.index%7 in (2,3,4):
        poly.material_index=1
s.bevel(hull,.029)
deck_v=[(x,-r*.96,.634+max(0,(x-.8)/1.35)*.15) for x,r in stations]
deck_v.extend((x,r*.96,.634+max(0,(x-.8)/1.35)*.15) for x,r in reversed(stations))
deck=s.mesh("Fishing boat • working deck",deck_v,[tuple(range(len(deck_v)))],wood,boat)
deck.modifiers.new("Deck thickness","SOLIDIFY").thickness=.065
for side in (-1,1):
    path=[(x,side*r,.654+.15*max(0,(x-.8)/1.35)) for x,r in stations]
    s.tube("Fishing boat • gunwale",path,.040,cream,boat)
    rail=[]
    for x,r in stations[1:]:
        z=.68+.15*max(0,(x-.8)/1.35)
        rail.append((x,side*r*.96,z+.266))
        s.tube("Fishing boat • stanchion",[(x,side*r*.96,z),(x,side*r*.96,z+.266)],.018,steel,boat)
    s.tube("Fishing boat • salt-stained rail",rail,.024,steel,boat)
    s.tube("Fishing boat • narrow hull stripe",[(x,side*r*.99,.454) for x,r in stations],.023,cream,boat)
s.box("Wheelhouse • walls",(.48,0,.994),(1.10,.918,.724),cream,.060,boat)
s.box("Wheelhouse • overhanging roof",(.47,0,1.406),(1.26,1.035,.134),blue,.062,boat)
s.box("Wheelhouse • a dusting of snow",(.47,.030,1.481),(1.18,.921,.072),snow,.035,boat)
for side in (-1,1):
    for x in (.21,.68):
        s.box("Wheelhouse • side window rim",(x,side*.463,1.137),(.339,.024,.305),steel,.021,boat)
        s.box("Wheelhouse • side glazing",(x,side*.481,1.144),(.289,.019,.245),glass,.014,boat)
for y in (-.201,.201):
    s.box("Wheelhouse • forward glazing",(1.039,y,1.140),(.017,.327,.245),glass,.018,boat)
s.tube("Fishing boat • mast",[(.35,.08,1.433),(.35,.08,2.516)],.032,steel,boat)
s.tube("Fishing boat • rigging",[(.34,.08,2.449),(-1.55,-.12,.728)],.009,rope,boat)
s.tube("Fishing boat • short boom",[(.35,.08,2.12),(-.83,.09,1.807)],.026,steel,boat)
s.box("Incident light • work lamp housing",(-.83,.093,1.795),(.235,.143,.114),steel,.026,boat)
s.box("Incident light • amber work lamp",(-.83,.093,1.732),(.172,.105,.037),amber,.012,boat)
practical=s.light("Single work light • reflected on wet quay",(-.83,.111,1.681),(-.76,1.55,.38),58,(1,.48,.133),.30)
practical.parent=boat
for i in range(5):
    x=-1.38+.147*i
    s.box("Fishing boat • wooden fish box",(x,-.063,.747),(.146,.37,.211),wood,.018,boat)
s.text("Boat name","NORD",(-.295,-.750,.514),.132,cream,boat)
for frames,value in ((1,(.025,.010,-.035)),(26,(-.033,.024,-.035)),(53,(.034,-.015,-.034)),(80,(-.023,-.008,-.033)),(96,(.024,.009,-.034))):
    key(boat,"rotation_euler",frames,value)
for f,height in ((1,.017),(26,-.018),(53,.022),(80,-.011),(96,.016)):
    key(boat,"location",f,(-.43,.52,height))
for i,(a,b) in enumerate((((.92,1.00,.74),(2.10,1.65,.892)),((-2.04,1.08,.70),(-1.68,1.65,.886)))):
    a,b=Vector(a),Vector(b)
    s.tube("Slack mooring line",[a.lerp(b,k/24)+Vector((0,0,-.100*math.sin(math.pi*k/24))) for k in range(25)],.018,rope)

s.group("Night snowfall")
parts=[]
for _ in range(111):
    x,y,z=rng.uniform(-4.9,4.6),rng.uniform(-1.34,2.85),rng.uniform(.20,3.0)
    a=rng.uniform(.007,.021)
    parts.append(((x,y,z),(a*1.85,a,a*.91)))
wind=s.balls("Wind drifting across the quay",parts,flakes,sides=8)
key(wind,"location",1,(.34,0,.13))
key(wind,"location",96,(-.53,.065,-.31))
s.gradient_backdrop(12,(.089,.191,.352),(.021,.058,.164),.75)
s.world((.13,.29,.57),.29)
s.light("Cold sky • high soft light",(-4.3,-2.5,6.0),(0,.5,0),715,(.43,.64,1),6.2)
s.light("Cold sky • steel rim",(2.8,4.8,4.0),(0,.7,0),920,(.45,.64,1),4.9)
s.camera((5.12,-8.35,4.02),(.0,.79,.70),lens=45,focus=(.20,.65,.87),fstop=7.0)
s.finish(ROOT/"scenes/polar-night-at-the-quay/polar-night-at-the-quay-generated.blend",hero=40,end=96)
