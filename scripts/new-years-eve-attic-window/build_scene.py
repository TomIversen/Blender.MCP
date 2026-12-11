"""A view of the New Year from a dark timber attic."""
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

s = Stage("New Year's Eve from an Attic Window")
rng = random.Random(447)
oak = s.mat("Weathered attic oak", (.115,.054,.028), texture=.23, stretch=(2,2,.32))
wall = s.mat("Dark plank infill", (.063,.041,.034), texture=.17)
frame = s.mat("Worn honey-colored window frame", (.23,.113,.052), texture=.17)
snow = s.mat("Blue snow on rooftops", (.76,.84,.89), texture=.07)
slate = s.mat("Cold slate roofs", (.045,.075,.110))
plaster = [s.mat(f"House plaster {i}", c, texture=.12) for i,c in enumerate(
    ((.21,.12,.09),(.12,.16,.22),(.19,.14,.11),(.21,.16,.13)))]
glass = s.mat("Distant lit windows", (.95,.38,.073), emission=2.3)
s.world((.17,.25,.44), .23)
s.gradient_backdrop(24,(.12,.19,.36),(.018,.028,.079),.9)
s.group("Town under snow")
s.box("Snow across the town",(0,12,-1.32),(36,23,.2),snow)
for row in range(3):
    for i in range(-4,5):
        x=i*1.92+row*.62+rng.uniform(-.25,.25)
        y=6+row*3.7+rng.uniform(-.65,.65)
        z=-1.25+row*.14
        w=rng.uniform(1.24,1.67)
        h=rng.uniform(.94,1.65)
        roof=rng.uniform(.47,.75)
        s.box("House walls",(x,y,z+h/2),(w,1.24,h),rng.choice(plaster),.025)
        s.mesh("Gabled roof",[(x+dx,y+dy,z+h+dz) for dy in (-.76,.76)
               for dx,dz in ((-w*.59,0),(0,roof),(w*.59,0))],
               [(2,1,0),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)],slate)
        for side in (-1,1):
            s.beam("Snow on pitched roof",(x+side*w*.59,y,z+h+.052),
                   (x,y,z+h+roof+.052),.075,1.48,snow)
            if rng.random()>.22:
                s.box("Glowing upstairs window",(x+side*w*.265,y-.632,z+h*.71),(.21,.045,.28),glass,.015)
        s.box("Brick chimney",(x+w*.25,y+.26,z+h+roof*.72),(.19,.23,.51),rng.choice(plaster))
        s.box("Chimney cap snow",(x+w*.25,y+.26,z+h+roof*.72+.255),(.25,.30,.08),snow)
s.group("Attic timber and open window")
s.box("Plank floor",(0,-1.6,.03),(8,6,.14),wall)
for side in (-1,1):
    s.box("Wall beside window",(side*2.49,.06,1.75),(2.8,.20,3.5),wall)
    s.box("Window jamb",(side*1.13,-.07,1.83),(.16,.29,1.77),frame)
    s.beam("Heavy roof rafter",(side*3.13,-.56,1.12),(0,-.56,4.05),.20,.27,oak)
    s.beam("Angled brace",(side*2.90,-.18,.63),(side*1.48,-.18,2.47),.14,.16,oak)
    s.box("Vertical post",(side*1.53,-.17,1.78),(.19,.23,3.3),oak)
    for i in range(6):
        s.box("Infill board seam",(side*2.45,-.051,.32+i*.53),(2.1,.033,.037),oak,.005)
s.box("Wall above the window",(0,.06,3.37),(2.29,.20,1.43),wall)
s.box("Wall below the window",(0,.06,.49),(2.29,.20,.98),wall)
s.box("Window lintel",(0,-.10,2.68),(2.43,.31,.14),frame)
s.box("Window sill",(0,-.20,1.01),(2.55,.52,.16),frame)
s.box("Snow on outer sill",(0,.107,1.085),(2.03,.27,.075),snow,.026)
s.box("Crossbeam above window",(0,-.24,3.05),(6.1,.29,.23),oak)
s.box("Old storage chest",(-1.79,-.23,.32),(.93,.59,.56),oak,.037)
for i in range(7):
    s.box("Floorboard edge",(i*.71-2.12,-1.53,.11),(.022,3.85,.015),oak,.004)

s.group("Fireworks and colored flashes")
bursts = [
    ((-2.08,10,3.35), (.98,.14,.068), 8, 1.72),
    ((2.24,13,4.37), (.22,.70,1.0), 23, 1.83),
    ((.04,10.5,4.96), (1.0,.64,.11), 48, 1.51),
    ((-2.02,13,4.15), (.67,.16,1.0), 63, 1.66),
]
for j,(pos,color,start,r) in enumerate(bursts):
    hot=s.mat(f"Firework {j} • hot tips",color,emission=8)
    trace=s.mat(f"Firework {j} • tail",tuple(x*.66 for x in color),emission=2.7)
    burst=s.obj(f"Firework {j} • expanding burst",location=pos)
    sparks=[]
    for i in range(39):
        a=i*math.tau/39+rng.uniform(-.04,.04)
        length = r*rng.uniform(.60,1.07)
        dx,dz=length*math.cos(a),length*math.sin(a)
        dy=rng.uniform(-.33,.33)
        tip=(dx,dy,dz)
        sparks.append((tip,(.032,.032,.032)))
        s.tube("Firework streak",[(dx*t,dy*t,dz*t-.18*(t-.7)**2) for t in (.73,.85,1)],.012,trace,burst)
        if i%3==0:
            sparks.append(((dx*.51,dy*.51,dz*.51),(.021,.021,.021)))
    s.balls("Firework sparks",sparks,hot,burst,sides=8)
    for f,scale in ((1,.001),(start-1,.001),(start+8,.76),(start+18,1),(start+28,.001)):
        key(burst,"scale",f,(float(scale),)*3)
    lamp=s.light(f"Firework {j} • flash through window",(pos[0]*.25,.23,2.35),(0,-1,1.8),
                 0,color,.72,"POINT")
    for f,power in ((1,0),(start-1,0),(start+4,110),(start+12,50),(start+24,0)):
        key(lamp.data,"energy",f,power)

s.light("Blue dusk beyond the gable",(3,4,7),(0,7,-1),630,(.37,.55,1),8)
s.light("Dim reflected light in the attic",(0,-2.3,2.9),(0,0,1.3),28,(.38,.47,.71),3)
s.camera((0,-3.85,2.07),(0,6,1.68),lens=43)
s.finish(ROOT/"scenes/new-years-eve-attic-window/new-years-eve-attic-window-generated.blend",hero=28,end=96)
