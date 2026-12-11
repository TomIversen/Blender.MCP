"""Close-up winter still life with a half-studded orange and loose cloves."""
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

s=Stage("Orange and Cloves")
rng=random.Random(44)
wood=[s.mat(f"Old kitchen table • plank {i+1}",(.182+.02*i,.084+.01*i,.035+.006*i),.58,texture=34,stretch=(.13,4.5,2))
      for i in range(6)]
orange=s.mat("Orange peel • warm porous rind",(.82,.211,.024),.47)
pith=s.mat("Orange peel • pale pith",(.91,.727,.452),.75,texture=104)
clove=s.mat("Cloves • dry sepals",(.145,.058,.027),.68,texture=97)
bud=s.mat("Cloves • brown bud",(.213,.091,.041),.64,texture=72)
stem=s.mat("Orange stem • olive brown",(.146,.190,.046),.71)
back=s.mat("Kitchen in shadow",(.08,.074,.052),.80)
cloth=s.mat("Old linen",(.18,.258,.211),.81,texture=113)
n,l=orange.node_tree.nodes,orange.node_tree.links
p=s.shader(orange)
tex=n.new("ShaderNodeTexCoord")
noise=n.new("ShaderNodeTexNoise")
noise.inputs["Scale"].default_value=21
ramp=n.new("ShaderNodeValToRGB")
ramp.color_ramp.elements[0].color=(.50,.094,.008,1)
ramp.color_ramp.elements[1].color=(1,.313,.034,1)
pores=n.new("ShaderNodeTexVoronoi")
pores.inputs["Scale"].default_value=115
bump=n.new("ShaderNodeBump")
bump.invert=True
bump.inputs["Strength"].default_value=.36
bump.inputs["Distance"].default_value=.018
for a,b in ((tex.outputs["Generated"],noise.inputs["Vector"]),(noise.outputs["Fac"],ramp.inputs[0]),
            (ramp.outputs["Color"],p.inputs["Base Color"]),(tex.outputs["Object"],pores.inputs["Vector"]),
            (pores.outputs["Distance"],bump.inputs["Height"]),(bump.outputs["Normal"],p.inputs["Normal"])):
    l.new(a,b)

for i in range(6):
    s.box("Worn pine tabletop",(0,-1.45+i*.535,-.066),(5.4,.525,.15),wood[i],.018)
s.box("Dark kitchen behind the table",(0,3,1.9),(12,.22,6),back,0)
s.box("Folded linen far from focus",(.85,1.13,.027),(.83,.52,.044),cloth,.018,rot=(0,0,-.33))

s.group("Winter still life")
center=Vector((-.19,.16,.607))
size=Vector((.628,.595,.607))
fruit=s.oval("Orange • slightly flattened fruit",center,size,orange,sides=64)
for v in fruit.data.vertices:
    a=math.atan2(v.co.y,v.co.x)
    v.co*=1+.009*math.cos(7*a)+.004*math.cos(11*a+9*v.co.z)
s.lathe("Orange • dried stem",(-.19,.16,1.201),[(.045,-.026),(.065,-.014),(.041,.004),(.023,.040)],stem,24)

def dried_clove(position,direction,factor=1):
    root=s.obj("Clove • placement",location=position)
    root.rotation_euler=Vector(direction).to_track_quat("Z","Y").to_euler()
    root.scale=(factor,)*3
    s.lathe("Clove • ridged stem",(0,0,0),[(.010,-.085),(.014,-.060),(.014,.029),(.020,.061),(.024,.068)],clove,11,.11,root)
    s.oval("Clove • dried flower bud",(0,0,.073),(.025,.024,.025),bud,root,sides=12)
    for i in range(4):
        u=i*math.pi/2+.4
        s.oval("Clove • split sepal",(.018*math.cos(u),.018*math.sin(u),.064),(.012,.010,.014),clove,root,sides=9)

# Decorate only one side, leaving the rind exposed to the window light.
for row,z in enumerate((-.45,-.31,-.16,.0,.17,.33,.49,.64,.78)):
    circumference=math.sqrt(1-z*z)
    for i in range(4+(row%2)):
        angle=-2.92+i*.272+(row%2)*.12
        d=Vector((circumference*math.cos(angle),circumference*math.sin(angle),z))
        at=center+Vector((d.x*size.x,d.y*size.y,d.z*size.z))*1.006
        dried_clove(at,d,rng.uniform(.83,1.12))
for x,y,a in ((.63,-.67,.31),(.81,-.44,-.72),(.93,-.61,1.65),(1.16,-.38,-2.01),(.44,-.76,1.70),(.65,-.90,2.48)):
    dried_clove((x,y,.034),(math.cos(a),math.sin(a),.17),rng.uniform(.85,1.18))

# A curled strip, colored orange outside and pale on the cut face.
verts=[]
steps=32
for i in range(steps+1):
    t=i/steps
    a=1.30+1.34*math.pi*t
    r=.183+.052*t
    x,y=1.02+r*math.cos(a),.05+r*math.sin(a)
    z=.043+.138*math.sin(math.pi*t)**1.4+.043*t
    width=.067*(.64+.36*math.sin(math.pi*t))
    verts.extend((x+q*width*math.cos(a),y+q*width*math.sin(a),z+.015*q*math.sin(a)) for q in (-1,1))
peel=s.mesh("Orange peel • curled shaving",verts,[(i*2,i*2+1,i*2+3,i*2+2) for i in range(steps)],orange)
peel.data.materials.append(pith)
for face in peel.data.polygons:
    face.use_smooth=True
shell=peel.modifiers.new("Pale cut pith","SOLIDIFY")
shell.thickness=.024
shell.material_offset=1
shell.material_offset_rim=1

s.world((.23,.183,.125),.23)
s.light("Window • soft warm sidelight",(-2.8,-.67,2.52),(-.10,.10,.48),323,(1,.81,.60),2.0)
s.light("Window • rim from behind",(.48,2.0,2.14),(-.10,.20,.60),71,(1,.61,.32),1.45)
s.light("Kitchen • dim fill",(2.0,-2.7,1.34),(.07,.05,.40),42,(.62,.73,.78),2.4)
s.camera((1.77,-4.12,1.66),(.14,.10,.52),lens=56,focus=(-.13,-.32,.57),fstop=3.5)
s.finish(ROOT/"scenes/orange-and-cloves/orange-and-cloves-generated.blend",size=(1200,900),samples=52)
