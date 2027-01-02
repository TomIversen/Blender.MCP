"""Pelagic | a continuous 30-second descent through a drowned observatory."""
from pathlib import Path
from math import sin, cos, pi, tau, radians, exp
from random import Random
import sys, time
import bpy
from mathutils import Vector
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here.parent),str(here)]
from scene_tools import Stage, key
from motion import animate
start=time.perf_counter()
bpy.ops.wm.read_factory_settings(use_empty=True)
a=Stage("Pelagic | the drowned observatory")
s=a.scene
bpy.context.window.scene=s
rng=Random(311)
U=rng.uniform
a.world((.008,.084,.15),.8)
s.render.use_persistent_data=True
s.cycles.max_bounces=2
s.cycles.diffuse_bounces=0
s.cycles.glossy_bounces=1
s.cycles.transparent_max_bounces=24
s.cycles.sample_clamp_indirect=2
s.view_settings.look='AgX - Medium High Contrast'
# Distance-dependent absorption with an illuminated band above the skyline.
def node(m,typ,x,y):
    o=m.node_tree.nodes.new("ShaderNode"+typ)
    o.location=x,y
    return o

def mat(name,color,r=.58,metal=0,glow=0,texture=0):
    m=a.mat(name,color,r,metal,glow,texture)
    link=m.node_tree.links.new
    cam=node(m,'CameraData',-830,570)
    fog=node(m,'MapRange',-600,570)
    fog.inputs[1].default_value=2
    for f,d in [(1,26),(205,29),(425,49),(601,68),(720,116)]:
        key(fog.inputs[2],'default_value',f,d)
    fog.inputs[4].default_value=1
    link(cam.outputs["View Distance"],fog.inputs[0])
    haze=node(m,'Emission',-130,480)
    haze.inputs[0].default_value=(.003,.046,.104,1)
    mix=node(m,'MixShader',300,200)
    link(fog.outputs[0],mix.inputs[0])
    link(a.shader(m).outputs[0],mix.inputs[1])
    link(haze.outputs[0],mix.inputs[2])
    out=next(n for n in m.node_tree.nodes if n.type=='OUTPUT_MATERIAL')
    out.location=(550,220)
    link(mix.outputs[0],out.inputs[0])
    m.cycles.emission_sampling='NONE'
    return m

stone=mat('Basalt | marine deposits',(.075,.18,.21),texture=2)
limestone=mat('Carved sandstone',(.26,.38,.35),texture=3)
sand=mat('Rippled silt',(.095,.21,.21),texture=4)
ore=mat('Oxidised bronze',(.42,.21,.054),.36,.52)
aqua=mat('Tidal inlay',(.025,.9,1),glow=3.6)
amber=mat('Lantern glass',(1,.39,.055),glow=5)
iron=mat('Gunmetal',(.025,.054,.079),.28,.68)
yellow=mat('Saffron enamel',(1,.36,.018),.29,.3)
white=mat('Ceramic trim',(.82,.81,.63),.34,.2)
lamp=mat('Arc lamps',(1,.84,.48),glow=16)
def ring(name,pos,r,w,m,parent=None,axis='Z',n=48):
    pts=[]
    for i in range(n+1):
        u,v=r*cos(i*tau/n),r*sin(i*tau/n)
        d={'Z':(u,v,0),'Y':(u,0,v),'X':(0,u,v)}[axis]
        pts.append(Vector(pos)+Vector(d))
    return a.tube(name,pts,w,m,parent)
def cylinder(name,pos,r,h,m,parent=None):
    return a.lathe(name,pos,[(r,0),(r,h)],m,24,parent=parent)

# Light shafts use additive, feathered shells. The matching spots light the rocks.
def shaft(name,col,power):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    m.node_tree.nodes.clear()
    link=m.node_tree.links.new
    coord=node(m,'TexCoord',-900,0)
    sep=node(m,'SeparateXYZ',-710,0)
    link(coord.outputs['Generated'],sep.inputs[0])
    fall=node(m,'Math',-500,0)
    fall.operation='POWER'
    link(sep.outputs['Z'],fall.inputs[0])
    fall.inputs[1].default_value=power
    geom=node(m,'NewGeometry',-990,360)
    dot=node(m,'VectorMath',-780,360)
    dot.operation='DOT_PRODUCT'
    link(geom.outputs['Normal'],dot.inputs[0])
    link(geom.outputs['Incoming'],dot.inputs[1])
    edge=node(m,'Math',-560,310)
    edge.operation='POWER'
    edge.inputs[1].default_value=2
    link(dot.outputs['Value'],edge.inputs[0])
    mul=node(m,'Math',-280,0)
    mul.operation='MULTIPLY'
    link(fall.outputs[0],mul.inputs[0])
    link(edge.outputs[0],mul.inputs[1])
    emit=node(m,'Emission',-80,0)
    emit.inputs[0].default_value=(*col,1)
    link(mul.outputs[0],emit.inputs[1])
    tr=node(m,'BsdfTransparent',-80,180)
    add=node(m,'AddShader',160,0)
    link(tr.outputs[0],add.inputs[0])
    link(emit.outputs[0],add.inputs[1])
    link(add.outputs[0],node(m,'OutputMaterial',370,0).inputs[0])
    m.cycles.emission_sampling='NONE'
    return m

def cone(parent,pos,rot,r1,r2,length,m):
    v=[(r*cos(i*tau/32),r*sin(i*tau/32),z) for r,z in [(r1,0),(r2,-length)] for i in range(32)]
    o=a.mesh("Suspended light",v,[(i,i+32,(i+1)%32+32,(i+1)%32) for i in range(32)],m,parent,pos)
    for p in o.data.polygons:p.use_smooth=True
    o.rotation_euler=rot
    o.visible_shadow=False
    return o

a.group("01 | Pilot vessel • FINCH")
sub=a.obj("FINCH | hull motion")
a.oval("Ceramic pressure hull",(0,-.32,0),(1.04,1.74,.99),yellow,sub,sides=48)
for y,r,m in [(-1.61,.72,iron),(-1.49,.795,white),(.32,.975,iron),(.42,.94,white),(.57,.91,ore)]:
    ring('Hull collar',(0,y,0),r,.055,m,sub,'Y')
glass=mat('Bathysphere | coated glass',(.016,.18,.24),.115,.36,.34)
shader=a.shader(glass)
shader.inputs['Transmission Weight'].default_value=.38
shader.inputs['Coat Weight'].default_value=.75
a.oval("Observation dome",(0,.59,0),(.91,1.04,.91),glass,sub,sides=56)
a.oval('Cabin glow',(0,.7,0),(.68,.7,.65),amber,sub)
for side in (-1,1):
    for y,r in [(-.48,.32),(-1.1,.18)]:
        x=side*(1.01 if y>-.6 else .91)
        ring("Riveted port",(x,y,.09),r,.054,iron,sub,'X')
        a.oval("Salon light",(x,y,.09),(.043,r,r),amber,sub)
        for j in range(8):
            a.oval("Bolt",(x+side*.046,y+r*cos(j*pi/4),.09+r*sin(j*pi/4)),(.023,)*3,white,sub,sides=8)
    a.box('Stabilizer',(side*1.02,-1.12,-.12),(.94,.57,.095),yellow,.046,sub,(0,side*.12,side*.22))
    a.tube("Landing skid",[(side*.59,y,z) for y,z in [(-1.55,-.94),(-1.37,-1.13),(.77,-1.13),(1,-.98)]],.056,iron,sub)
    for y in [-1,.53]:
        a.tube('Strut',[(side*.59,y,-.59),(side*.59,y,-1.12)],.043,ore,sub)
    a.oval("Thruster pod",(side*1.13,-1.12,-.16),(.25,.65,.25),iron,sub)
    ring('Turbine glow',(side*1.13,-1.68,-.16),.15,.031,aqua,sub,'Y')
    a.tube('Dome brace',[(side*.93*cos(t),.58+1.06*sin(t),-.05) for t in [i*pi/32 for i in range(17)]],.027,ore,sub)
a.box("Rudder",(0,-1.57,.62),(.13,.67,.78),yellow,.06,sub,(.35,0,0))
ring('Propeller guard',(0,-2.03,0),.56,.086,iron,sub,'Y')
rotor=a.obj('Rotor',parent=sub,location=(0,-2.05,0))
for j in range(4):
    t=j*pi/2
    a.oval('Propeller blade',(.29*sin(t),0,.29*cos(t)),(.116,.043,.24),ore,rotor,(0,t,.4))
a.oval('Boss',(0,0,0),(.16,.22,.16),white,rotor)
cylinder("Hatch",(0,-.27,.91),.47,.15,iron,sub)
ring("Safety ring",(0,-.27,1.06),.41,.04,yellow,sub)
a.tube("Telemetry",[(0,-.66,.95),(0,-.66,1.6),(0,-.42,1.6)],.046,iron,sub)
a.oval("Beacon",(0,-.42,1.6),(.095,)*3,amber,sub)
head=a.obj("Gimballed searchlights",parent=sub,location=(0,.9,-.53))
beam=shaft('Honey light',(.71,.53,.21),2.3)
for sign in [-1,1]:
    pos=(sign*.58,.28,0)
    a.oval('Lamp cowling',(sign*.58,.05,0),(.21,.29,.21),iron,head)
    a.oval('Lamp lens',pos,(.17,.1,.17),lamp,head)
    data=bpy.data.lights.new('Survey spot','SPOT')
    data.energy=6800
    data.color=(1,.76,.42)
    data.spot_size=.51
    data.spot_blend=.68
    spot=a.obj('Survey spot',data,parent=head,location=pos)
    spot.rotation_euler=(pi/2,0,-sign*.07)
    cone(head,pos,spot.rotation_euler,.14,2.65,12,beam)
for label,pos,col,power in [('Cabin halo',(0,1.81,.2),(1,.56,.18),56),('Deck',(0,0,2.6),(1,.79,.47),120)]:
    light=a.light(label,pos,(0,0,0),power,col,.7,'POINT')
    light.parent=sub
pilot=a.light('Bow rim',(2.9,1,2),(0,0,0),69,(1,.75,.46),1.8,'POINT')
pilot.parent=sub
for f,value in [(1,.32),(579,.38),(680,5),(720,37)]:
    key(shader.inputs['Emission Strength'],'default_value',f,value)

signal=mat("Locator", (1,.57,.14),glow=1)
a.oval("Dome locator",(0,.69,.91),(.17,.24,.12),signal,sub)
for frame,strength in [(1,1),(598,3),(666,32),(720,145)]:
    key(a.shader(signal).inputs["Emission Strength"],"default_value",frame,strength)
a.group('02 | Shelf and carved marker')
def floor(x,y):
    return -.48+.24*sin(.42*x+.3*y)+.22*cos(.67*y)+.095*sin(x*1.6+.36*y)-9.4/(1+exp(max(-50,min(50,(29-y)*1.1))))
a.patch('Shelf break',(-95,95),(-55,130),(180,230),floor,sand)
for j in range(3):
    entries=[]
    for i in range(160):
        x,y=U(-25,25),U(-8,72)
        if abs(x)<3 and y>31: continue
        r=U(.22,1.55)*(1 if abs(x)>4 else .37)
        entries.append(((x,y,floor(x,y)),(r,r*U(.55,1.4),r*U(.6,1.65))))
    a.balls('Pillow basalt',entries,[stone,sand,limestone][j],sides=9)
slab=a.obj('Fallen stele',location=(-2.65,12.8,.95))
slab.rotation_euler=(.14,-.31,-.24)
a.box("Incised tablet",(0,0,0),(2.85,.65,3.5),limestone,.14,slab)
for r in [.53,.92,1.07]:ring('Solar seal',(0,-.34,.31),r,.048,ore,slab,'Y')
for i in range(12):
    t=i*pi/6
    a.box('Dial mark',(.72*sin(t),-.36,.31+.72*cos(t)),(.08,.086,.28),aqua if i%3==0 else ore,.012,slab,(0,t,0))

a.group('03 | Processional way')
def pillar(x,y,z,h,r):
    profile=[(1.58,0),(1.58,.24),(1.24,.38),(1.19,.67),(1,.82),(.84,h-.81),(1.1,h-.65),(1.36,h-.44),(1.36,h)]
    a.lathe('Fluted pier',(x,y,z),[(w*r,t) for w,t in profile],limestone,12,.024)
    for t in [.59,h-.61]:
        cylinder('Gilt capital',(x,y,z+t),1.24*r,.095,ore)
    for i in range(4):
        ang=i*pi/2
        a.box('Channel',(x+.91*r*sin(ang),y+.91*r*cos(ang),z+h/2),(.08,.08,h-1.9),ore,0)
def arch(x,y,z,r,w,angle=0):
    # Alternating keystones, each a separate editable voussoir.
    for j in range(13):
        p=j*pi/13+.008
        q=(j+1)*pi/13-.008
        v=[]
        for d in (-w*.67,w*.67):
            for u,b in [(p,r),(p,r+w),(q,r+w),(q,r)]:
                v.append((x+b*cos(u)*cos(angle)-d*sin(angle),y+b*cos(u)*sin(angle)+d*cos(angle),z+b*sin(u)))
        a.mesh("Voussoir",v,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],ore if j==6 else limestone)
for i in range(7):
    y=12+5*i
    z=floor(-6,y)-.3
    h=6.1-z if i!=0 else 4.6
    pillar(-6,y,z,h,.67)
    if i in [1,2,3,4,5]:arch(-6,y+2.5,6.1,2.18,.65,pi/2)
    if i in [2,4,6]:
        a.oval('Waystone light',(-5.32,y,3.25),(.13,.24,.37),aqua)
for x in (-13,13):
    for j in range(7):
        y=36+j*6
        pillar(x,y,-10,8,.84)
        if j<6:arch(x,y+3,-2,2.63,.74,pi/2)

a.group('04 | The city • meridian plaza')
for i in range(6):
    cylinder('Plaza steps',(0,54,-10+i*.34),14-i*.89,.39,limestone if i%2 else stone)
for r in [1.1,4,7.5,9.2]:
    ring('Plaza meridian',(0,54,-7.89),r,.088,aqua,n=96)
for j in range(16):
    t=j*tau/16
    a.mesh('Compass rose',[(x*cos(t)+y*sin(t),54+y*cos(t)-x*sin(t),-7.87)
           for x,y in [(-.41,1.3),(0,.7),(.41,1.3),(0,3.88 if j%2==0 else 2.65)]],
           [(0,1,2,3)],ore if j%2 else aqua)
    a.box('Inlaid spoke',(6*sin(t),54+6*cos(t),-7.89),(.13,5,.06),ore,0,rot=(0,0,-t))
    if j not in [0,8]:
        cylinder('Procession lamp',(9*sin(t),54+9*cos(t),-7.9),.23,1.15,stone)
        a.oval('Pearl',(9*sin(t),54+9*cos(t),-6.64),(.24,)*3,amber)
for x in (-3,3):
    a.box('Sunken road',(x,61,-9.27),(5.95,64,.48),stone,0)
    a.box('Street light',(x,61,-9),(.13,64,.05),aqua,0)
for j in range(3):
    for side in (-1,1):
        a.box('Radial avenue',(side*25,42+j*15,-9.18),(42,4,.36),limestone,0)
        a.box('Radial inlay',(side*25,42+j*15,-8.95),(42,.13,.04),aqua,0)
def tower(x,y,h,r,major):
    z=-10
    profile=[(1.5,0),(1.5,1.6),(1.18,2.5),(1.1,h*.26),(.87,h*.34),(.78,h*.71),(1.03,h*.73),(1.03,h*.77),(.72,h*.79),(.69,h*.94),(1,h*.95),(1,h)]
    a.lathe('Tide tower',(x,y,z),[(w*r,t) for w,t in profile],stone,16,.035)
    for f1,scale in [(.31,1.02),(.74,1.07),(.96,1.03)]:
        cylinder("Cornice",(x,y,z+h*f1),r*scale,.42,ore)
        ring('Radiant frieze',(x,y,z+h*f1+.47),r*scale,.065,aqua,n=24)
    for i in range(8):
        t=tau*i/8
        px,py=x+r*.84*sin(t),y+r*.84*cos(t)
        a.box('Buttress',(px,py,z+h*.48),(.17*r,.27*r,h*.5),limestone,0,rot=(0,0,-t))
        a.box('Tall arcade window',(x+r*.71*sin(t),y+r*.71*cos(t),z+h*.862),(.22*r,.19*r,h*.119),amber if i%3 else aqua,0,rot=(0,0,-t))
    a.lathe('Patinated cupola',(x,y,z+h),[(r,0),(.91*r,.3*r),(.71*r,.67*r),(.42*r,.89*r),(.16*r,1.06*r),(.04*r,1.68*r)],ore,20)
    a.oval('Crown light',(x,y,z+h+1.71*r),(.12*r,)*3,amber)
    if major:
        for i in range(8):
            t=(i+.5)*tau/8
            px,py=x+r*.8*sin(t),y+r*.8*cos(t)
            a.box('Emissive lancet',(px,py,z+h*.54),(.085*r,.085*r,h*.23),aqua,0)
        a.light('Oculus light',(x,y-r*1.45,z+h*.83),(0,0,0),410,(.03,.84,1),2,'POINT')
for side in [-1,1]:
    for x,y,h,r in [(10.6,48,22,2.62),(21,58,27,3.1),(16.5,73,17,2.6),(31,40,14,2),(46,42,10,2.6),(46,57,15,3)]:
        tower(side*x,y,h+(side+1)*.8,r,True)
    for j in range(10):
        tower(side*U(24,58),U(53,101),U(11,32),U(1.6,3.3),False)
for j in range(22):
    x=5*(j-10.5)
    y=91-.008*x*x
    pillar(x,y,-10,9,.89)
    if j<21 and j%7!=1:
        arch(x+2.5,y,-1,2.2,.62)
for j in range(11):
    x=(j-5)*6
    pillar(x,68,-10,11,.96)
    if j<10:arch(x+3,68,1,2.6,.8)
for x in [-7,7]:
    pillar(x,61,-10,14,1.13)
arch(0,61,4,6.45,1.12)
# A giant astrolabe with a suspended central pearl.
for r,m,w in [(4.9,ore,.32),(4.48,aqua,.083),(3.72,ore,.18),(1.47,ore,.13)]:
    ring('Astrolabe',(0,60.2,1.3),r,w,m,axis='Y',n=96)
for j in range(24):
    t=j*tau/24
    a.box('Hour index',(4.09*sin(t),60.2,1.3+4.09*cos(t)),(.12,.22,.64),amber if j%3==0 else ore,0,rot=(0,t,0))
a.oval('Heart pearl',(0,60.2,1.3),(.8,)*3,aqua)
a.light('Heart caustic',(0,57,1),(0,0,0),1900,(.05,.84,1),3,'POINT')


a.group('05 | Bioluminescent gardens')
pulse=[]
leaves=[mat('Kelp • malachite',(.014,.24,.147),.52,.08,.09),mat('Kelp • lagoon',(.014,.31,.32),.49,.12,.06)]
purple=mat('Violet fans',(.32,.062,.36),glow=.34)
pink=mat('Lantern anemone',(1,.096,.33),glow=3.6)
def garden(x,y,h,index):
    root=a.obj("Current • holdfast",location=(x,y,floor(x,y)-.12))
    buds=[]
    for j in range(5):
        phase=U(0,tau)
        angle=U(0,tau)
        size=h*U(.56,1.19)
        width=min(.36,.11*size)
        verts=[]
        faces=[]
        for i in range(14):
            t=i/13
            rad=size*(.085+.33*t)
            px=cos(angle)*rad+sin(phase+5*t)*size*.089
            if x<0: px=min(px,-2.15-x)
            if x>7: px=max(px,7.35-x)
            py=sin(angle)*rad
            pz=t*size
            w=width*(.07+sin(pi*t)**.62)*(.84+.17*cos(22*t))
            for side in [-1,0,1]:
                verts.append((px+side*w*cos(2*t+phase),py+side*w*sin(2*t+phase)-.12*w*(1-abs(side)),pz))
            if i:
                for k in [0,1]:
                    n=i*3+k
                    faces.append((n-3,n-2,n+1,n))
            if i in [9,11,13]:
                r=.032+min(.059,h*.008)
                buds.append(((px,py,pz),(r,r,1.43*r)))
        a.mesh('Ribbon kelp',verts,faces,leaves[j%2] if h>2 else purple,root)
    a.balls('Photophores',buds,pulse[index] if index>=0 else pink,root,8)
    for k in range(9):
        key(root,'rotation_euler',1+k*90,(.047*sin(k*1.5+x),.078*cos(k*1.55+y),0))
for j in range(14):
    m=mat('Wake %02d'%j,(.02,1,.62),glow=.42)
    pulse.append(m)
    for side in [-1,1]:
        y=2*j+U(-.7,.7)
        garden(side*U(2.2,3.25),y,U(.8,2.1),j)
        garden((-4.8 if side==-1 else 8.7)+U(-.7,.7),y,U(4.3,8.2),j)
for j in range(86):
    y=U(-4,67)
    x=rng.choice([-1,1])*U(3.3,23)
    garden(x,y,U(.8,2.6),-1)
for j in range(24):
    garden(rng.choice([-1,1])*U(3,11),U(25,28.2),U(1.7,4),-1)
a.group('06 | Open water')
mote=mat('Plankton',(.4,.94,1),glow=1.5)
drift=[]
for j in range(8):
    pts=[]
    for i in range(310):
        r=U(.005,.029)
        pts.append(((U(-27,27),U(-4,78),U(-8,20)),(r,r,r)))
    verts=[]
    faces=[]
    for (x,y,z),(r,_,_) in pts:
        k=len(verts)
        verts.extend([(x+r,y,z),(x,y+r,z),(x-r,y,z),(x,y-r,z),(x,y,z+r),(x,y,z-r)])
        for i in range(4):
            faces.extend([(k+i,k+(i+1)%4,k+4),(k+(i+1)%4,k+i,k+5)])
    drift.append(a.mesh('Drifting plankton',verts,faces,mote if j%3 else amber))
fish=[]
for j in range(3):
    school=a.obj('Shoal %d'%j)
    for i in range(25):
        x,y,z=U(-4,4),U(-2,2),U(-1.2,1.2)
        r=U(.11,.34)
        a.oval('Silver fish',(x,y,z),(r,r*.27,r*.37),limestone,school,sides=10)
        a.mesh('Forked tail',[(x+r*dx,y,z+r*dz) for dx,dz in [(-.77,0),(-1.43,.45),(-1.28,0),(-1.43,-.45)]],[(0,1,2,3)],stone,school)
    fish.append(school)

a.gradient_backdrop(122,(.003,.046,.104),(.021,.29,.47),1)
sky=list(a.collection.objects)[-1]
sky.scale=(12,1,6)
sky.location.z=33
# Continue the gradient beyond the seafloor on both sides.
for side in (-1,1):
    wall=sky.copy()
    a.collection.objects.link(wall)
    wall.rotation_euler.z=pi/2
    wall.location=(side*92,31,33)
sun=a.light('Filtered sunlight',(-13,6,34),(0,0,0),1.03,(.25,.76,1),1,'SUN')
sun.data.angle=.28
for x,y,z in [(-6,7,11),(-4,24,13),(4,48,20),(-13,59,13),(1,67,16)]:
    a.light('Skylight',(x,y,z),(x+4,y,z-14),1100,(.14,.73,1),10)
rays=shaft('Surface shafts',(.015,.104,.148),1.8)
for j in range(29):
    cone(None,(U(-43,10),U(3,91),53),(0,-.32,0),U(.35,1.3),U(1.6,4.3),64,rays)
a.group('07 | Tracking camera')
cam=bpy.data.cameras.new('Survey • 35 mm')
s.camera=a.obj('Follow to crane',cam)
cam.clip_start=.07
cam.clip_end=400
animate(s,sub,head,rotor,pulse,drift,fish)
tree=bpy.data.node_groups.new('Underwater halation','CompositorNodeTree')
s.compositing_node_group=tree
tree.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
src=tree.nodes.new('CompositorNodeRLayers')
src.scene=s
src.location=(-300,0)
glow=tree.nodes.new('CompositorNodeGlare')
glow.inputs['Type'].default_value='Fog Glow'
glow.inputs['Quality'].default_value='Low'
glow.inputs['Size'].default_value=.72
out=tree.nodes.new('NodeGroupOutput')
out.location=(300,0)
tree.links.new(src.outputs['Image'],glow.inputs['Image'])
tree.links.new(glow.outputs['Image'],out.inputs['Image'])
a.finish(here.parents[1]/'scenes/the-hidden-submarine/the-hidden-submarine-generated.blend',hero=601,end=720,size=(2560,1440),samples=24)
print('Build and save seconds',round(time.perf_counter()-start,2),len(s.objects),'objects')

