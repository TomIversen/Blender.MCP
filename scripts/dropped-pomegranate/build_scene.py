"""A split pomegranate and a trail of arils across pale stone."""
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

s=Stage("A Dropped Pomegranate")
r=random.Random(612)
mat=s.mat
rind=mat("Pomegranate rind • dry mottled scarlet",(.43,.055,.041),.53,texture=56)
xyz, links=rind.node_tree.nodes,rind.node_tree.links
grain=xyz.new("ShaderNodeTexNoise")
grain.inputs["Scale"].default_value=11
grain.inputs["Detail"].default_value=4.0
coord=xyz.new("ShaderNodeTexCoord")
tones=xyz.new("ShaderNodeValToRGB")
tones.color_ramp.elements[0].color=(.23,.027,.018,1)
tones.color_ramp.elements[1].color=(.65,.106,.057,1)
mid=tones.color_ramp.elements.new(.57)
mid.color=(.45,.043,.032,1)
links.new(coord.outputs["Object"],grain.inputs["Vector"])
links.new(grain.outputs["Fac"],tones.inputs["Fac"])
links.new(tones.outputs["Color"],s.shader(rind).inputs["Base Color"])
pith=mat("Raw ivory pith",(.79,.52,.29),.72,texture=70)
membrane=mat("Thin yellow-pink membranes",(.70,.381,.214),.68,texture=84)
crown=mat("Dry calyx interior",(.211,.087,.034),.77,texture=62)
core=mat("Central cream of the arils",(.84,.55,.34),.35)
juice=mat("Wet juice on honed stone",(.30,.018,.041),.155)
palette=[]
for j,c in enumerate(((.48,.006,.042),(.70,.018,.092),(.49,.010,.091),
                       (.68,.063,.112),(.34,.006,.021),(.82,.029,.052))):
    m=mat(f"Translucent arils • color {j+1}",c,.165)
    shader=s.shader(m)
    shader.inputs["IOR"].default_value=1.38
    shader.inputs["Transmission Weight"].default_value=.31
    shader.inputs["Subsurface Weight"].default_value=.17
    shader.inputs["Subsurface Radius"].default_value=(.32,.154,.097)
    shader.inputs["Subsurface Scale"].default_value=.11
    shader.inputs["Coat Weight"].default_value=.23
    palette.append(m)

s.group("Honed limestone and spilled juice")
floor=mat("Honed warm limestone",(.601,.556,.468),.56,texture=120)
nodes,links=floor.node_tree.nodes,floor.node_tree.links
coord=nodes.new("ShaderNodeTexCoord")
noise=nodes.new("ShaderNodeTexNoise")
noise.inputs["Scale"].default_value=1.73
noise.inputs["Detail"].default_value=4.0
links.new(coord.outputs["Object"],noise.inputs["Vector"])
shades=nodes.new("ShaderNodeValToRGB")
shades.color_ramp.elements[0].color=(.37,.335,.267,1)
shades.color_ramp.elements[1].color=(.72,.68,.59,1)
links.new(noise.outputs["Fac"],shades.inputs["Fac"])
links.new(shades.outputs["Color"],s.shader(floor).inputs["Base Color"])
s.box("Stone floor",(0,0,-.12),(80,87,.24),floor,.038)
joint=mat("Grout in the paving",(.29,.25,.20),.85,texture=20)
for y in (-2.62,2.18):
    s.box("Limestone seam",(0,y,.001),(14,.022,.006),joint,.003)
for x,y,rx,ry in ((-.41,-.17,.32,.19),(-.019,-.36,.11,.073),(.33,-.58,.062,.038),
                   (.40,-.91,.052,.033),(.45,-.98,.028,.021)):
    v=[(x+rx*math.cos(j*TAU/42)*(1+.16*math.sin(j*.92)),
        y+ry*math.sin(j*TAU/42)*(1+.09*math.cos(j*1.7)),.004) for j in range(42)]
    s.mesh("Irregular juice sheen",v,[tuple(range(42))],juice)

s.group("Two split pomegranate pieces")
def aril_mesh():
    n=14
    profile=[(.21,-1.0),(.72,-.73),(1.0,-.18),(.91,.46),(.53,.83),(.12,1.0)]
    verts=[(radius*math.cos(i*TAU/n)*(1+.085*math.sin(i*2.5+j*.31)),
            radius*math.sin(i*TAU/n)*(1+.074*math.cos(i*1.89)),h)
           for j,(radius,h) in enumerate(profile) for i in range(n)]
    faces=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i)
           for j in range(len(profile)-1) for i in range(n)]
    faces+=[tuple(reversed(range(n))),tuple(range(len(verts)-n,len(verts)))]
    data=bpy.data.meshes.new("Aril mesh with beveled facets")
    data.from_pydata(verts,[],faces)
    for poly in data.polygons:
        poly.use_smooth=poly.index%4 != 0
    data.materials.append(palette[0])
    return data
seed_geo=aril_mesh()

def aril(name, xyz, size, parent=None, lateral=False):
    item=s.obj(name,seed_geo,parent=parent,location=xyz)
    item.material_slots[0].link="OBJECT"
    item.material_slots[0].material=r.choice(palette)
    item.scale=(size*r.uniform(.78,1.0),size*r.uniform(.82,1.02),size*r.uniform(.90,1.29))
    item.rotation_euler=(r.uniform(-1.6,1.6) if lateral else r.uniform(-.50,.51),
                         r.uniform(-.57,.59),r.uniform(0,TAU))
    return item

def fruit(name,position,rotation,scale,seed_count):
    piece=s.obj(name,location=position)
    piece.rotation_euler=rotation
    piece.scale=(scale,scale,scale)
    outer=[(.016,-.610),(.174,-.594),(.34,-.53),(.506,-.427),(.605,-.29),
           (.656,-.148),(.665,-.019),(.628,.011)]
    s.lathe("Rough scarlet fruit shell",(0,0,0),outer,rind,104,.042,piece,scale=(1,.98))
    verts=[]
    for row,(radius,z) in enumerate(((.624,.017),(.590,.031),(.547,.022),(.519,-.006))):
        for j in range(96):
            theta=j*TAU/96
            a=radius*(1+.042*math.sin(5*theta+.14)+.014*math.cos(17*theta))
            verts.append((a*math.cos(theta),a*math.sin(theta),z+.018*math.sin(7*theta+.21*row)))
    faces=[(k*96+j,k*96+(j+1)%96,(k+1)*96+(j+1)%96,(k+1)*96+j)
           for k in range(3) for j in range(96)]
    for p in s.mesh("Torn fibrous edge",verts,faces,pith,piece).data.polygons:
        p.use_smooth=True
    s.lathe("Membranes beneath the arils",(0,0,-.034),[(.54,-.022),(.562,.0),(.543,.037)],
            membrane,89,.027,piece)
    for j in range(5):
        a=j*TAU/5+.48
        pts=[]
        for k in range(13):
            t=k/12
            w=.051+.512*t
            a2=a+.168*math.sin(t*4.8)
            pts.append((w*math.cos(a2),w*math.sin(a2),.061+.031*math.sin(t*math.pi)))
        s.tube("Pith web between seed chambers",pts,.028,pith,piece)
    s.oval("Fleshy center",(0,0,.031),(.105,.094,.062),pith,piece)
    index=0
    for row in range(1,8):
        radius=.088+row*.064
        count=int(TAU*radius/.097)
        for j in range(count):
            a=j*TAU/count+row*.48
            if abs(math.sin((a-.48-.08*math.sin(radius*8))*2.5))<.108 and row<7:
                continue
            if index>=seed_count:
                break
            d=radius+r.uniform(-.013,.012)
            aril("Ruby aril",(d*math.cos(a),d*math.sin(a),r.uniform(.034,.063)),
                 r.uniform(.045,.061),piece)
            index+=1
    calyx=s.obj("Crown on outer rind",parent=piece,location=(-.405,.27,-.38))
    calyx.rotation_euler=(.72,-.86,-.2)
    s.lathe("Dry pomegranate calyx",(0,0,0),[(.111,0),(.092,.057),(.119,.12),(.071,.098)],crown,
            40,.079,calyx)
    for j in range(6):
        a=j*TAU/6
        s.mesh("Crown sepal",[(.072*math.cos(a-.27),.072*math.sin(a-.27),.095),
            (.078*math.cos(a+.27),.078*math.sin(a+.27),.093),
            (.135*math.cos(a),.135*math.sin(a),.174)],[(0,1,2)],rind,calyx)
fruit("Large split piece",(-.52,.19,.48),(math.radians(49),-.10,-.22),1.0,170)
fruit("Smaller broken half",(-1.13,.76,.38),(math.radians(-39),.64,.87),.73,126)

s.group("Scattered arils and isolated foreground seed")
for j in range(31):
    t=j/30
    x=-.27+.61*t+r.uniform(-.17,.21)*(1-.45*t)
    y=-.26-.93*t+r.uniform(-.125,.13)
    size=r.uniform(.039,.060)
    aril("Loose aril in the spill",(x,y,size*.77),size,lateral=True)
for x,y,size in ((.49,-1.13,.054),(.57,-1.22,.056),(.65,-1.31,.068)):
    aril("Foreground aril",(x,y,size*.80),size,lateral=True)
s.world((.33,.42,.57),.26)
s.light("Hard grazing light",(-2.40,-1.76,2.41),(-.03,-.30,.24),243,(1,.79,.59),.88)
s.light("Cool bounce from pale stone",(2.8,2.2,3.0),(.0,-.05,.39),178,(.52,.71,1),3.35)
s.camera((1.12,-3.36,.39),(-.22,-.20,.40),lens=48,focus=(.65,-1.31,.063),fstop=3.3)
s.finish(ROOT/"scenes/dropped-pomegranate/dropped-pomegranate-generated.blend",samples=66)
