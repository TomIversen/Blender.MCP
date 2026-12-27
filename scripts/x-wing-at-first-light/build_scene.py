"""Red Five at first light. Units in metres, nose towards negative Y."""
import bpy
from math import sin, cos, pi, radians
from mathutils import Vector
from math import exp
from pathlib import Path
import random

out = Path(__file__).resolve().parents[2]/'scenes/x-wing-at-first-light/x-wing-at-first-light-generated.blend'
if out.exists():
    raise FileExistsError(out)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
rng = random.Random(1977)
tau = 2*pi

def group(name):
    global collection
    collection = bpy.data.collections.new(name)
    scene.collection.children.link(collection)

def obj(name, data):
    o = bpy.data.objects.new(name, data)
    collection.objects.link(o)
    o.parent = parent
    return o

def pos(x,y,z):
    return Vector((x,y,z))

def paint(name, rgb, metal=.38, glow=0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*rgb,1)
    m.use_nodes = True
    p = next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value = m.diffuse_color
    p.inputs['Metallic'].default_value = metal
    p.inputs['Roughness'].default_value = .39
    p.inputs['Emission Color'].default_value = m.diffuse_color
    p.inputs['Emission Strength'].default_value = glow
    return m


V = Vector
Z = V((0,0,1))
Y = V((0,1,0))
X = V((1,0,0))
pick = rng.choice
rand = rng.uniform

def solid(name,rows,m,bevel=0,cap=True):
    n = len(rows[0])
    verts = [pos(*v) for row in rows for v in row]
    faces = []
    for k in range(len(rows)-1):
        for i in range(n):
            a,b = k*n+i,k*n+(i+1)%n
            faces.append((a,b,b+n,a+n))
    if cap:
        faces.extend([tuple(reversed(range(n))),tuple(range(len(verts)-n,len(verts)))])
    d = bpy.data.meshes.new(name)
    d.from_pydata(verts,[],faces)
    d.materials.append(m)
    d.update()
    o = obj(name,d)
    if bevel:
        b = o.modifiers.new('Machined edge','BEVEL')
        b.width = bevel
        b.segments = 2
        b.harden_normals = True
    return o

def box(c,w,l,h,m,a=0,b=0,name='Fitting',slope=0):
    u = V((cos(a),sin(a),0))*w/2
    v = V((-sin(a),cos(a),slope))*l/2
    return solid(name,[[V(c)+z*Z+q for q in [-u-v,u-v,u+v,-u+v]] for z in [-h/2,h/2]],m,b)

def lathe(name,c,axis,profile,m,n=48,cap=True):
    d = V(axis).normalized()
    u = d.cross(X if abs(d.x)<.8 else Y).normalized()
    v = d.cross(u)
    return solid(name,[[V(c)+d*z+r*(u*cos(i*tau/n)+v*sin(i*tau/n)) for i in range(n)] for z,r in profile],m,cap=cap)

def rod(a,b,r,m,n=12,name='Conduit'):
    return lathe(name,a,V(b)-V(a),[(0,r),((V(b)-V(a)).length,r)],m,n)

def rim(c,d,r,w,h,m,name='Collar'):
    lathe(name,c,d,[(0,r),(h,r),(h,r-w),(0,r-w),(0,r)],m,64,False)

def radial(a,r,z=0):
    return V((sin(a)*r,-cos(a)*r,z))

def worn(name,rgb):
    m = paint(name,rgb,.27)
    nodes,links = m.node_tree.nodes,m.node_tree.links
    p = next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
    tex = nodes.new('ShaderNodeTexCoord')
    tex.location = (-1100,0)
    noise = nodes.new('ShaderNodeTexNoise')
    noise.location = (-880,0)
    noise.inputs['Scale'].default_value = 8
    noise.inputs['Detail'].default_value = 7
    noise.inputs['Roughness'].default_value = .7
    links.new(tex.outputs['Object'],noise.inputs['Vector'])
    ramp = nodes.new('ShaderNodeValToRGB')
    ramp.location = (-620,100)
    for el,t,k in zip(ramp.color_ramp.elements,[.26,.61],[.39,1.04]):
        el.position = t
        el.color = (*[v*k for v in rgb],1)
    links.new(noise.outputs[0],ramp.inputs[0])
    links.new(ramp.outputs[0],p.inputs['Base Color'])
    bump = nodes.new('ShaderNodeBump')
    bump.location = (-400,-290)
    bump.inputs['Strength'].default_value = .23
    bump.inputs['Distance'].default_value = .008
    links.new(noise.outputs[0],bump.inputs['Height'])
    links.new(bump.outputs[0],p.inputs['Normal'])
    return m


O = V((0,0,0))
white = worn('Chalk enamel',(.72,.69,.61))
ivory = worn('Old ceramic',(.57,.54,.48))
grey = worn('Bare alloy',(.3,.32,.33))
rust = worn('Squadron red',(.66,.024,.012))
gold = worn('Safety ochre',(.83,.44,.052))
steel = paint('Titanium',(.21,.23,.25),.78)
iron = paint('Exhaust',(.061,.072,.088),.62)
black = paint('Recess',(.009,.012,.018))
glass = paint('Smoke glass',(.013,.056,.086),.69)
warm = paint('Apron lights',(1,.32,.055),.05,9)
cold = paint('Blue taxi lights',(.08,.59,1),.1,6)
jet = paint('Plasma',(1,.045,.135),.1,4)
green = paint('Position',(.07,1,.36),.1,4)
def shader(m):
    return next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
shader(glass).inputs['Roughness'].default_value = .13
# Bare primer showing through the red lacquer.
ramp = next(n for n in rust.node_tree.nodes if n.type=='VALTORGB').color_ramp
ramp.elements[0].position = .36
ramp.elements.new(.338).color = (.55,.51,.42,1)

def key(o,prop,f):
    o.keyframe_insert(data_path=prop,frame=f)

def smooth(t):
    t = max(0,min(t,1))
    return t*t*(3-2*t)

def rig(name,at=O):
    o = obj(name,None)
    o.location = at
    o.empty_display_size = .25
    return o

parent = None
group('01   T-65 • flight control')
craft = rig('Red Five')
parent = craft
group('02   Fuselage')
# Stations define the folded side and belly panels along the spine.
def section(y,w,h,z=0):
    return [(w*x,y,z+h*t) for x,t in [(-.62,1),(.62,1),(1,.37),(1,-.4),(.57,-1),(-.57,-1),(-1,-.4),(-1,.37)]]
stations = [(-7.85,.27,.25),(-7.12,.35,.32),(-5.6,.42,.38),(-3.2,.535,.46),(-1.35,.63,.53),(.25,.84,.68),(2.92,.94,.85),(3.68,.78,.73)]
solid('Spaceframe',[section(*p) for p in stations],iron,.025)
for i,((a,w,h),(b,u,k)) in enumerate(zip(stations,stations[1:])):
    count = [1,3,4,3,3,4,1][i]
    for j in range(count):
        def piece(t):
            return a+(b-a)*t,w+(u-w)*t+.017,h+(k-h)*t+.017
        ends = [piece((j+t)/count) for t in [.009,.991]]
        solid('Fuselage skin',[section(*p) for p in ends],grey if i==0 else pick([white,white,ivory]),.009)
        for s in [-1,1]:
            if i in (0,6) or (i,j) in [(2,2),(4,2)]:
                continue
            rows = []
            for y,x,r in ends:
                rows.append([(s*(x+dx),y,r*z) for dx,z in [(0,.31),(.008,.31),(.008,-.23),(0,-.23)]][::s])
            solid('Keel stripe',rows,rust)
            if i>=2:
                for g in range(3):
                    y,x,r = piece((j+.18+g*.08)/count)
                    box((s*(x+.006),y,-r*.325),.012,.018,.06,iron)
solid('Nose cap',[section(-8.18,.16,.145),section(-7.86,.288,.265)],ivory,.023)
solid('Nose sensor',[section(-8.192,.115,.088),section(-8.171,.12,.09)],grey)
for s in [-1,1]:
    box((s*.073,-8.194,0),.034,.012,.078,iron)
for i in range(16):
    y = -7.48+i*.64
    a,w,h = next(p for p in reversed(stations) if p[0]<=y)
    b,u,k = next(p for p in stations if p[0]>y)
    z = -h-(y-a)*(k-h)/(b-a)-.022
    slope = -(k-h)/(b-a)
    box((0,y,z),w*.75,.45,.023,pick([grey,ivory,ivory]),slope=slope)
    if i%3==1:
        for j in range(5):
            box((0,y+j*.055,z-.015+j*.055*slope),w*.55,.027,.014,iron)
    for s in [-1,1]:
        box((s*w*.4,y,z),.026,.52,.032,grey,slope=slope)
for y,w,h in [(-7.14,.36,.34),(-6.15,.418,.39),(-3.2,.55,.48)]:
    solid('Service collar',[section(y,w+.01,h),section(y+.074,w+.013,h+.004)],grey)
box((0,-4.62,.442),.31,1.36,.046,grey,b=.015,slope=.034)
box((0,-4.92,.47),.24,.59,.018,gold,slope=.034)
for i in range(8):
    box((0,-4.4+i*.052,.48+i*.002),.24,.025,.015,iron)

group('03   Canopy and avionics')
canopy = []
for y,w,z,h in [(-2.93,.4,.44,.52),(-1.39,.56,.52,1.15),(-.97,.59,.54,1.24),(.11,.65,.61,1.28),(.55,.69,.62,1.04)]:
    canopy.append([(-w,y,z),(-.64*w,y,h),(.64*w,y,h),(w,y,z)])
solid('Faceted canopy',canopy,glass)
for i,row in enumerate(canopy):
    for j in range(4):
        rod(row[j],row[(j+1)%4],.046,grey if i!=3 else white)
        if i:
            rod(canopy[i-1][j],row[j],.042,ivory)
solid('Aft fairing',[section(.5,.61,.36,.67),section(1.12,.6,.235,.62)],ivory,.028)
box((0,2.08,.815),1.21,1.86,.16,iron,b=.066)
for j in range(8):
    box((0,1.37+j*.19,.914),1.06,.083,.073,grey)
lathe('Navigation socket',(0,1.28,.87),Z,[(0,.35),(.1,.35),(.2,.3),(.28,.18)],steel)
rim((0,1.28,.97),Z,.36,.055,.08,ivory)
for s in [-1,1]:
    for i in range(6):
        box((s*.73,.24+.48*i,.47),.15,.32,.12,grey,b=.022)

gear = []
def landing(name,origin,length):
    global parent
    support = parent
    g = rig(name,origin)
    gear.append(g)
    parent = g
    foot = -Z*length
    rod(O,foot,.055,steel)
    rod(O,foot*.55,.108,ivory)
    for k in [.2,.54,.82]:
        rim(foot*k,-Z,.116,.065,.064,iron)
    for s in [-1,1]:
        rod((s*.15,.29,0),foot*.78,.036,grey)
        rod(foot+Z*.14,foot+Y*s*.26,.036,steel)
    box(foot,.36,.69,.1,iron,b=.032,name='Landing skid')
    box(foot+Z*.047,.31,.51,.07,ivory,b=.02)
    parent = support

group('04   Nose gear')
landing('Forward strut',(0,-4.42,-.39),1.61)
wings = []
for s,side in [(-1,'Port'),(1,'Starboard')]:
    for t,level in [(-1,'lower'),(1,'upper')]:
        group('05   '+side+' '+level)
        parent = craft
        hinge = rig(side+' '+level+' foil',(s*.72,0,0))
        parent = hinge
        wings.append((hinge,s,t))
        # Each foil sweeps back at the leading edge and tapers toward the cannon.
        def foil(a,b,u,v,z,h,m,name='Wing panel'):
            rows = []
            for dz in [-h/2,h/2]:
                rows.append([(s*x,.51+.27*x+f*(2.95-.22*x),t*z+dz) for x,f in [(a,u),(b,u),(b,v),(a,v)]][::s])
            solid(name,rows,m)
        foil(0,5.1,0,1,.146,.24,ivory,'Wing spar')
        for j in range(10):
            for k in range(3):
                foil(j*.5+.02,(j+1)*.5+.01,k/3+.005,(k+1)/3,.27,.018,pick([white,ivory,white]))
        foil(1.35,4.94,.06,.33,.286,.016,rust,'Red band')
        for j in range(5):
            x = 3.06+j*.38
            foil(x,x+.224,.31,.93,.29,.017,rust,'Red Five tally')
        foil(2.26,2.48,.33,.87,.287,.02,grey)
        for j in range(8):
            foil(1.64,2.13,.4+j*.063,.44+j*.063,.29,.018,iron)
        # Leading edge paint remains visible with the foils closed.
        for j in range(5):
            x = 3.06+j*.38
            box((s*(x+.11),.502+.27*(x+.11),t*.146),.225,.028,.206,rust,s*.264)
        for j in range(9):
            x = 1.64+j*.129
            box((s*x,.504+.27*x,t*.146),.082,.03,.128,grey,s*.264)
        x = s*5.12
        c = V((x,0,t*.19))
        lathe('Cannon housing',c,Y,[(-.6,.093),(-.37,.155),(1.95,.17),(3.68,.14),(4.18,.087)],white,24)
        rod(c-Y*3.17,c,.057,steel)
        for j in range(12):
            y = -.58+j*.39
            rim(c+Y*y,Y,.17,.055,.072,iron if j%3 else grey)
        rod(c-Y*3.58,c-Y*3.02,.097,grey)
        rim(c-Y*3.61,Y,.102,.026,.14,ivory)
        rod(c-Y*3.616,c-Y*3.58,.07,black,24)
        for j in [-1,1]:
            rod(c-Y*2.85,c-Y*2.56+X*j*.19,.033,steel)
        rod(c-Y*2.56-X*.2,c-Y*2.56+X*.2,.033,ivory)
        box(c+Y*3.05+X*s*.14,.065,.22,.052,green if s==1 else jet)
        # Turbine throat, split intake and stepped exhaust.
        c = V((s*.86,0,t*.608))
        lathe('Engine cowling',c,Y,[(.03,.545),(.13,.59),(1.55,.59),(2.37,.52),(2.9,.42)],white,64)
        rim(c-Y*.155,Y,.59,.079,.27,ivory)
        rim(c-Y*.17,Y,.533,.038,.19,steel)
        rod(c,c+Y*.08,.51,black,56)
        for i in range(28):
            a = tau*i/28
            def blade(a,r):
                return c+V((cos(a)*r,-.012,sin(a)*r))
            rod(blade(a,.17),blade(a+.24,.49),.022,iron,6)
        rod(c-Y*.203,c,.17,steel,32)
        rod(c-Y*.21,c-Y*.19,.112,black,24)
        box(c-Y*.151,1.085,.124,.092,ivory,b=.019)
        box(c-Y*.16+Z*t*.298,.086,.11,.46,grey,b=.017)
        for y,w,m in [(.23,.08,grey),(.92,.23,rust),(1.35,.05,steel)]:
            rim(c+Y*y,Y,.6,.024,w,m)
        for j in range(6):
            box(c+V((s*.57,.37+.08*j,t*.08)),.064,.046,.29,iron)
        lathe('Thruster',c,Y,[(2.58,.41),(3.3,.37),(4.27,.305),(5.04,.37)],iron)
        for j in range(14):
            y = 2.9+j*.154
            rim(c+Y*y,Y,.4 if j<6 else .365,.095,.062,steel)
        rod(c+Y*5,c+Y*5.06,.315,jet,36)
        if t<0:
            landing(side+' main strut',(s*.86,1.78,-1.1),.9)
parent = None
group('06   Wet apron')
def node(tree,kind,x,y):
    n = tree.nodes.new(kind)
    n.location = (x,y)
    return n

def math_node(tree,operation,a,b,x,y):
    n = node(tree,'ShaderNodeMath',x,y)
    n.operation = operation
    for i,v in enumerate([a,b]):
        if isinstance(v,(int,float)):
            n.inputs[i].default_value = v
        else:
            tree.links.new(v,n.inputs[i])
    return n.outputs[0]

def colors(tree,source,stops,x,y):
    ramp = node(tree,'ShaderNodeValToRGB',x,y)
    tree.links.new(source,ramp.inputs[0])
    elements = ramp.color_ramp.elements
    for i,(t,c) in enumerate(stops):
        el = elements[i] if i<2 else elements.new(t)
        el.position = t
        el.color = (*c,1)
    return ramp.outputs[0]

wet = paint('Runway • rainwater',(.032,.045,.066),.49)
nt = wet.node_tree
link = nt.links.new
p = shader(wet)
p.location = (680,350)
next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL').location = (1010,350)
tex = node(nt,'ShaderNodeTexCoord',-1370,250)
def noise_field(scale,y):
    n = node(nt,'ShaderNodeTexNoise',-1080,y)
    n.inputs['Scale'].default_value = scale
    n.inputs['Detail'].default_value = 5
    link(tex.outputs['Object'],n.inputs[0])
    return n.outputs[0]
patches = noise_field(.43,690)
grain = noise_field(46,350)
rough = colors(nt,patches,[(.53,(.026,)*3),(.64,(.44,)*3)],-715,680)
link(rough,p.inputs['Roughness'])
aggregate = math_node(nt,'MULTIPLY',grain,rough,-305,495)
drops = node(nt,'ShaderNodeTexVoronoi',-1090,-140)
drops.inputs['Scale'].default_value = 1.48
link(tex.outputs['Object'],drops.inputs['Vector'])
radius = drops.outputs['Distance']
phase = node(nt,'ShaderNodeValue',-815,-475)
phase.label = 'Outward wave phase'
angle = math_node(nt,'MULTIPLY',radius,72,-810,-115)
angle = math_node(nt,'SUBTRACT',angle,phase.outputs[0],-625,-115)
wave = math_node(nt,'SINE',angle,0,-440,-115)
envelope = colors(nt,radius,[(.04,(.02,)*3),(.39,(0,)*3),(.14,(1,)*3)],-690,-630)
rings = math_node(nt,'MULTIPLY',wave,envelope,-235,-115)
amplitude = node(nt,'ShaderNodeValue',-200,-380)
amplitude.label = 'Downwash'
rings = math_node(nt,'MULTIPLY',rings,amplitude.outputs[0],-22,-115)
height = math_node(nt,'ADD',rings,aggregate,174,208)
bump = node(nt,'ShaderNodeBump',385,194)
bump.inputs['Distance'].default_value = .004
bump.inputs['Strength'].default_value = .46
link(height,bump.inputs['Height'])
link(bump.outputs[0],p.inputs['Normal'])
box((0,0,-.09),100,100,.18,wet,name='Puddled concrete')
for j in range(-5,6):
    for axis in [0,pi/2]:
        box((j*5*cos(axis),j*5*sin(axis),.0003),.016,62,.001,iron,axis)
for s in [-1,1]:
    for i in range(-4,6):
        box((s*7.8,i*3,.001),.14,2.32,.002,gold)
        box((s*8.04,i*3,.001),.035,2.32,.002,ivory)
        box((s*9,i*3,.033),.32,.47,.06,iron,b=.022)
        box((s*9,i*3,.075),.17,.26,.042,cold,b=.019)
    for i in range(12):
        box((s*(5.45+.12*i),-4.8,.001),.068,.74,.002,gold,-s*.48)
    for i in range(9):
        x = s*(1+i*2.25)
        box((x,10,.1),.48,.38,.2,iron,b=.04)
        box((x,10,.236),.32,.21,.1,warm,b=.03)

group('07   Dawn • distant ridge')
sky = paint('Apricot horizon',(.03,.04,.06),0,1)
nt = sky.node_tree
p = shader(sky)
p.inputs['Base Color'].default_value = (0,0,0,1)
geo = node(nt,'ShaderNodeNewGeometry',-1440,500)
sep = node(nt,'ShaderNodeSeparateXYZ',-1070,570)
nt.links.new(geo.outputs['Position'],sep.inputs[0])
stretch = node(nt,'ShaderNodeVectorMath',-1210,50)
stretch.operation = 'MULTIPLY'
stretch.inputs[1].default_value = (.053,.053,.32)
nt.links.new(geo.outputs['Position'],stretch.inputs[0])
clouds = node(nt,'ShaderNodeTexNoise',-990,80)
clouds.inputs['Scale'].default_value = 1
clouds.inputs['Detail'].default_value = 6
nt.links.new(stretch.outputs[0],clouds.inputs[0])
offset = math_node(nt,'MULTIPLY_ADD',clouds.outputs[0],.43,-770,190)
offset.node.inputs[2].default_value = -.215
v = math_node(nt,'MULTIPLY',sep.outputs[2],.029,-790,500)
v = math_node(nt,'ADD',v,offset,-590,400)
skycolor = colors(nt,v,[(0,(3.6,1.03,.32)),(1,(.025,.069,.16)),(.22,(1.8,.65,.39)),(.47,(.41,.28,.39)),(.73,(.105,.17,.34))],-385,490)
glow = node(nt,'ShaderNodeVectorMath',-600,-270)
glow.operation = 'DISTANCE'
glow.inputs[1].default_value = (-29,90,6.2)
nt.links.new(geo.outputs['Position'],glow.inputs[0])
fade = math_node(nt,'MULTIPLY',glow.outputs['Value'],-.127,-340,-210)
halo = math_node(nt,'EXPONENT',fade,0,-130,-195)
mix = node(nt,'ShaderNodeMixRGB',80,50)
mix.blend_type = 'ADD'
mix.inputs[2].default_value = (7,2.1,.39,1)
nt.links.new(halo,mix.inputs[0])
nt.links.new(skycolor,mix.inputs[1])
p.location = (330,320)
next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL').location = (660,320)
nt.links.new(mix.outputs[0],p.inputs['Emission Color'])
box((0,90,37),450,.2,108,sky,name='Morning clouds')
sun = paint('Solar disc',(1,.55,.21),0,22)
rod((-20,62,4.55),(-20,62.2,4.55),1.48,sun,96,'Sunrise')
for layer in range(3):
    y = 56-layer*12
    tint = [(.47,.26,.29),(.235,.193,.273),(.09,.11,.185)][layer]
    m = paint('Haze '+str(layer),tint,0,.86)
    rows = []
    for i in range(351):
        x = (i-230)*.55
        z = 3.3-.75*layer+1.13*sin(.16*x+layer*3)+.53*sin(.39*x)+.21*sin(.96*x)+rand(-.17,.17)
        rows.append([(x,y,-1),(x,y+.25,-1),(x,y+.25,z),(x,y,z)])
    solid('Distant peaks',rows,m)
group('08   Ground equipment')
for x,y,h in [(-28,20,4),(-24,23,3.7),(9,22,3.8),(15,19,5),(-34,15,6)]:
    box((x,y,h/2),5.9,9,h,iron,b=.17)
    box((x,y-4.55,h*.41),4.74,.25,h*.79,black)
    for i in range(12):
        box((x-2.24+i*.41,y-4.7,h*.41),.32,.12,h*.79,steel)
    box((x,y-4.85,h*.79),4.4,.12,.085,warm)
    box((x,y,h),6.3,9.9,.19,iron)
    for s in [-1,1]:
        box((x+2.59*s,y-4.6,h*.56),.22,.23,h*.84,grey)
        rod((x+s*2,y,h),(x+s*2,y,h+1.6),.021,iron)
for x,y,h in [(-19,12,5),(-16,17,4.2),(5,16,5.1),(8,13,4.25),(-33,21,7)]:
    rod((x,y,0),(x,y,h),.064,steel)
    rod((x-.64,y,h),(x+.64,y,h),.045,iron)
    for j in range(3):
        box((x-.42+j*.42,y,h),.39,.26,.39,iron)
        box((x-.42+j*.42,y-.14,h),.32,.04,.26,warm)
for i in range(28):
    x,y = pick([-1,1])*rand(9.6,14),rand(1,12)
    h = rand(.34,1.1)
    box((x,y,h/2),1.25,.86,h,pick([steel,iron,grey]),b=.055)
    for s in [-1,1]:
        box((x+s*.45,y,h/2),.056,.9,h+.01,iron)
    box((x,y-.433,h*.7),.42,.02,.095,gold)

group('09   First light')
scene.world = bpy.data.worlds.new('Blue hour')
scene.world.use_nodes = True
bg = next(n for n in scene.world.node_tree.nodes if n.type=='BACKGROUND')
bg.inputs[0].default_value = (.29,.39,.59,1)
def light(name,kind,c,target,power,color,size):
    d = bpy.data.lights.new(name,kind)
    o = obj(name,d)
    o.location = c
    o.rotation_euler = (V(target)-V(c)).to_track_quat('-Z','Y').to_euler()
    d.energy,d.color = power,color
    if kind=='SUN':
        d.angle = .08
    else:
        d.shape = 'DISK'
        d.size = size
    return o
light('First rays','SUN',(-20,62,7),O,7.2,(1,.42,.14),0)
light('Hangar spill','AREA',(5,-7,8),(0,0,2),1490,(1,.82,.68),7)
light('Skylight','AREA',(-4,-2,9),O,1070,(.46,.68,1),9)
light('Apron bounce','AREA',(2,-8,.47),(0,0,2),360,(.49,.66,1),5)

group('10   Puddle camera')
cam = obj('Departure',bpy.data.cameras.new('Apron lens'))
scene.camera = cam
cam.data.clip_end = 300
scene.frame_start,scene.frame_end = 1,192
scene.render.fps = 24
for f in range(1,193):
    t = (f-1)/191
    lift = smooth((t-.1)/.81)
    spread = smooth((t-.58)/.35)
    retract = smooth((t-.32)/.26)
    craft.location = (0,-.87*lift,2.05+3.28*lift+.06*sin(t*3*pi)*lift)
    craft.rotation_euler.x = -.055*lift
    key(craft,'location',f)
    key(craft,'rotation_euler',f)
    for hinge,s,sign in wings:
        hinge.rotation_euler.y = -s*sign*radians(13.4)*spread
        key(hinge,'rotation_euler',f)
    for g in gear:
        g.rotation_euler.x = retract*pi/2
        g.location.z = (-.39 if g==gear[0] else -1.1)+retract*.25
        key(g,'rotation_euler',f)
        key(g,'location',f)
    phase.outputs[0].default_value = t*46
    amplitude.outputs[0].default_value = .044+smooth((t-.1)/.25)*1.14
    for n in [phase,amplitude]:
        key(n.outputs[0],'default_value',f)
    orbit = smooth(t)
    cam.location = (.31+5.64*sin(pi*t)**2+.52*orbit,-18.8-1.4*orbit,.94+.68*lift)
    target = V((0,-1.21,1.06+4.25*lift))
    cam.rotation_euler = (target-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.lens = 39+4*orbit
    key(cam,'location',f)
    key(cam,'rotation_euler',f)
    key(cam.data,'lens',f)

scene.frame_set(1)
scene.render.engine = 'CYCLES'
scene.cycles.device = 'GPU'
scene.cycles.samples = 38
scene.cycles.max_bounces = 3
scene.cycles.use_denoising = True
scene.render.use_persistent_data = True
scene.render.resolution_x,scene.render.resolution_y = 1920,1080
scene.render.resolution_percentage = 100
scene.view_settings.exposure = -.45
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            v = area.spaces.active
            v.overlay.show_overlays = False
            v.shading.color_type = 'MATERIAL'
            v.region_3d.view_perspective = 'CAMERA'
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
