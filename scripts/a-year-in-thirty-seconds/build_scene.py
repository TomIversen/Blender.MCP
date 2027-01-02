"""A Year in Thirty Seconds | one locked view across the lake."""
import random
import sys
import time
from math import sin, cos, tau, pi, sqrt
from pathlib import Path

import bpy
from mathutils import Vector as V

start = time.perf_counter()
here = Path(__file__).resolve().parent
sys.path[:0] = [str(here), str(here.parent)]
from scene_tools import Stage, key
from motion import animate, color, drift, canopy

bpy.ops.wm.read_factory_settings(use_empty=True)
a = Stage('A Year in Thirty Seconds')
s = a.scene
bpy.context.window.scene = s
s.cycles.max_bounces = 3
s.cycles.diffuse_bounces = 1
s.cycles.glossy_bounces = 2
s.render.use_persistent_data = True
s.view_settings.look = 'AgX - Medium High Contrast'
rng = random.Random(3819)
U = rng.uniform
choice = rng.choice
zero = (0,0,0)
snow = (.8,.92,1)
for f, label in [(1,'Thaw'),(169,'Summer'),(361,'First gold'),(457,'Falling leaves'),(553,'Frost'),(720,'Stillness')]:
    s.timeline_markers.new(label,frame=f)


def seasonal(name, spring, summer, autumn, winter, glow=.1):
    m = a.mat(name,summer,.82,emission=glow)
    for prop in ('Base Color','Emission Color'):
        color(a.shader(m).inputs[prop],[(1,spring),(215,summer),(338,summer),(463,autumn),
                                        (545,autumn),(655,winter),(720,winter)])
    return m


def radiance(name, col):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n,l = m.node_tree.nodes,m.node_tree.links
    n.clear()
    e = n.new('ShaderNodeEmission')
    e.inputs[0].default_value = (*col,1)
    l.new(e.outputs[0],n.new('ShaderNodeOutputMaterial').inputs[0])
    return m,e


def unlit(ob):
    ob.visible_shadow = ob.visible_diffuse = False
    return ob


a.group('01 | Daylight')
a.camera((0,-26,4.3),(0,0,1.91),43)
a.world((.54,.72,1),.72)
light = bpy.data.lights.new('Solstice','SUN')
light.angle = .095
sun = a.obj('Seasonal sunlight',light)
for f,x,y,z,power,col in [(1,2,-2,2,2,(1,.85,.68)),(208,1,-1,2,3.4,(1,.92,.71)),
                          (352,1.5,-.4,1.5,3.8,(1,.91,.69)),(457,2,.32,.95,4,(1,.63,.29)),
                          (543,2,1,.22,.3,(1,.33,.12)),(625,2,-1,.88,1.6,(.78,.88,1)),
                          (720,1,-1,.78,1.1,(.71,.86,1))]:
    key(sun,'rotation_euler',f,(-V((x,y,z))).to_track_quat('-Z','Y').to_euler())
    key(light,'energy',f,power)
    key(light,'color',f,col)
sky,e = radiance('Sky | afterglow',snow)
N,L = sky.node_tree.nodes,sky.node_tree.links
split = N.new('ShaderNodeSeparateXYZ')
ramp = N.new('ShaderNodeValToRGB')
L.new(N.new('ShaderNodeTexCoord').outputs['Generated'],split.inputs[0])
L.new(split.outputs[2],ramp.inputs[0])
L.new(ramp.outputs[0],e.inputs[0])
lo,hi = ramp.color_ramp.elements
lo.position,hi.position = .31,.675
for f,c,d in [(1,(1.8,1.5,1.26),(.22,.57,1.08)),(219,(1.3,2,2.25),(.065,.31,.85)),
              (365,(1.38,2,2.42),(.085,.36,.99)),(457,(3,1.42,.53),(.13,.47,1.03)),
              (539,(2.1,.51,.23),(.15,.17,.54)),(643,(1.56,1.67,1.9),(.25,.41,.72)),
              (720,(1.8,1.31,1.18),(.21,.34,.68))]:
    key(lo,'color',f,(*c,1))
    key(hi,'color',f,(*d,1))
# Soft solar aureole on the sky plane, centred along the camera-to-sun ray.
geometry = N.new('ShaderNodeNewGeometry')
offset = N.new('ShaderNodeVectorMath')
offset.operation = 'DISTANCE'
L.new(geometry.outputs['Position'],offset.inputs[0])
falloff = N.new('ShaderNodeMapRange')
falloff.interpolation_type = 'SMOOTHSTEP'
falloff.inputs[2].default_value = 13
falloff.inputs[3].default_value = 1
falloff.inputs[4].default_value = 0
L.new(offset.outputs[1],falloff.inputs[0])
halo = N.new('ShaderNodeMixRGB')
halo.blend_type = 'ADD'
halo.inputs[2].default_value = (1.9,.64,.12,1)
L.new(falloff.outputs[0],halo.inputs[0])
L.new(ramp.outputs[0],halo.inputs[1])
L.new(halo.outputs[0],e.inputs[0])
unlit(a.box('Atmosphere',(0,92,10),(140,.2,50),sky,0))
disc,_ = radiance('Sun disc',(7,4.7,2.3))
orb = unlit(a.oval('Setting sun',zero,(2.53,.3,2.53),disc,sides=64))
solar_path = [(1,(30,70,9.2)),(247,(9,70,23)),(350,(14,70,20)),
                        (457,(21,70,8.35)),(543,(27,70,1)),(720,(36,70,2))]
animate(orb,'location',solar_path)
animate(offset.inputs[1],'default_value',[(f,(x*118/96,92,4.3+(z-4.3)*118/96)) for f,(x,y,z) in solar_path])
cloud,_ = radiance('High cloud',(1.95,1.94,1.86))
for i in range(13):
    y = U(47,61)
    x,z = U(-49,30),U(10.6,16)
    width = U(2,7)
    ob = unlit(a.balls('Cirrus', [((U(-width,width),0,U(-.24,.24)),(U(.9,3.6),.48,U(.15,.62))) for j in range(9)],cloud,sides=12))
    animate(ob,'location',[(1,(x,y,z)),(176,(x+3,y,z)),(398,(x+22,y,z)),(640,(x+32,y,z)),(720,(x+32.3,y,z))])

a.group('02 | Far shore')
# Folded ridgelines with a valley below the setting sun.
for k,(y,base,amp,c) in enumerate([(41,6,4,(.32,.48,.68)),(32,4,2.6,(.16,.32,.48)),
                                  (22,1.9,2.4,(.055,.2,.29)),(16,.48,1.34,(.024,.112,.15))]):
    m,e = radiance('Haze %d'%k,c)
    color(e.inputs[0],[(1,c),(295,c),(460,(c[0]*1.5+.04,c[1]*.83,c[2]*.89)),
                       (547,(c[0]*1.25,c[1]*.53,c[2]*.72)),(660,tuple(q*.92+.12 for q in c))])
    v,b,faces = [],[],[]
    for i in range(221):
        x = (i-110)*.32
        t = x*26/(26+y)
        h = base+amp*(.44*cos(t*1.25+k)+.32*sin(t*2.14+4*k)+.74*cos(t*.61+.2*k))
        h = max(.23,h+U(-.14,.14)-1.4*max(0,1-abs(t-6)/3))
        v.extend([(x,y,-1),(x,y,h)])
        if i:
            j = 2*i
            faces.append((j-2,j,j+1,j-1))
        if k>=2:
            for q in range(3):
                X = x+q*.11
                w = U(.07,.19)
                H = U(.32,1.04)
                b.extend([(X-w,y-.1,h-.23),(X+w,y-.1,h-.23),(X,y-.1,h+H)])
    unlit(a.mesh('Distant ridge',v,faces,m))
    if b:
        unlit(a.mesh('Fir silhouettes',b,[(i,i+1,i+2) for i in range(0,len(b),3)],m))


a.group('03 | Meltwater')
water = a.mat('Lake | wind and ice',(.055,.32,.54),.056,.66,.12)
shader = a.shader(water)
N,L = water.node_tree.nodes,water.node_tree.links
def node(kind):
    return N.new('ShaderNode'+kind)


coord = node('TexCoord').outputs['Object']
mapping = node('VectorMath')
mapping.operation = 'MULTIPLY'
mapping.inputs[1].default_value = (.52,4,1)
L.new(coord,mapping.inputs[0])
noise = node('TexNoise')
noise.noise_dimensions = '4D'
noise.inputs['Scale'].default_value = 1.5
noise.inputs['Detail'].default_value = 2
L.new(mapping.outputs[0],noise.inputs[0])
animate(noise.inputs['W'],'default_value',[(1,0),(160,1.2),(385,6),(550,9),(670,10),(720,10)])
bump = node('Bump')
L.new(noise.outputs[0],bump.inputs['Height'])
L.new(bump.outputs[0],shader.inputs['Normal'])
bump.inputs['Distance'].default_value = .018
animate(bump.inputs['Strength'],'default_value',[(1,.03),(140,.14),(260,.39),(360,.22),(457,.088),(575,.18),(700,0)])
# The ice edge follows a noisy distance field centred at the near bank.
dist = node('VectorMath')
dist.operation = 'DISTANCE'
dist.inputs[1].default_value = (-6,-1,0)
L.new(coord,dist.inputs[0])
frost = node('TexNoise')
frost.inputs['Scale'].default_value = .57
L.new(coord,frost.inputs[0])
edge = node('Math')
edge.operation = 'MULTIPLY_ADD'
L.new(frost.outputs[0],edge.inputs[0])
edge.inputs[1].default_value = 8
L.new(dist.outputs[1],edge.inputs[2])
mask = node('MapRange')
L.new(edge.outputs[0],mask.inputs[0])
for index in (1,2):
    animate(mask.inputs[index],'default_value',[(f,r+(2-index)*.62) for f,r in
            [(1,14),(66,8),(143,-1),(551,-1),(603,8),(678,22),(720,32)]])
for name,base,ice in [('Base Color',(.035,.225,.4),(.46,.69,.84)),('Metallic',.69,.25),('Roughness',.048,.25)]:
    mix = node('MixRGB')
    L.new(mask.outputs[0],mix.inputs[0])
    for i,q in enumerate([base,ice]):
        mix.inputs[i+1].default_value = (*(q if isinstance(q,tuple) else (q,)*3),1)
    L.new(mix.outputs[0],shader.inputs[name])
a.box('Mirror lake',(0,1,-.1),(94,39,.2),water,0)
ice = a.mat('Ice fragments',(.51,.81,.95),.21,.16,.19)
for j in range(86):
    x,y = U(-9,5),U(-6,4)
    r = U(.1,.75)
    verts = [(r*cos(i*tau/6)*U(.52,1),r*sin(i*tau/6)*U(.5,1),z) for z in [-.08,.029] for i in range(6)]
    ob = a.mesh('Floe',verts,[tuple(range(6,12))]+[(i,(i+1)%6,(i+1)%6+6,i+6) for i in range(6)],ice)
    end = rng.randint(68,160)
    animate(ob,'location',[(1,(x,y,U(-.02,.01))),(end,(x+U(.1,1.7),y-U(.1,1.3),0))])
    animate(ob,'scale',[(1,(1,)*3),(end//3,(.95,)*3),(end,zero),(568,zero),(700,(.88,)*3)])
    animate(ob,'rotation_euler',[(1,zero),(end,(0,0,U(-1,1)))])

a.group('04 | Granite and meadow')
stone = seasonal('Warm granite',(.25,.24,.23),(.29,.265,.22),(.27,.19,.13),(.46,.52,.64))
pale = a.mat('Pale glacial erratic',(.69,.61,.47),.8)
grass = seasonal('Bank',(.21,.24,.074),(.19,.32,.048),(.5,.19,.034),snow)
blades = [seasonal('Sedges',(.28,.34,.09),(.22+k*.09,.39+k*.08,.048),(.59+k*.12,.24+k*.08,.026),(.75,.68,.46)) for k in range(3)]


def rock(name,p,d,m):
    ob = a.oval(name,p,d,m,sides=10)
    for v in ob.data.vertices:
        v.co *= U(.84,1.1)
        v.co.z = min(v.co.z,d[2]*.83)
    for poly in ob.data.polygons:
        poly.use_smooth = False
    ob.rotation_euler.z = U(-.55,.55)
    return ob


rock('Pale boulder',(3.64,.53,.13),(1.2,.88,1.02),pale)
for cx,cy,r,n in [(-6,0,4,95),(3.7,.64,1.5,14),(-9,-4,1.6,20)]:
    for i in range(n):
        t = U(0,tau)
        w = U(.064,.48)
        rock('Scree',(cx+r*U(.73,1.28)*cos(t),cy+r*.47*sin(t),.01),(w,w*.84,w*U(.45,1.24)),stone)
def bank(x,y):
    return .63*(1-((x+6.3)/4.52)**2-(y/2.16)**2)+.074*sin(2*x+y)*cos(3*y)
v,faces = [],[]
for j in range(31):
    for i in range(55):
        x,y = -11.5+i*.19,-2.65+j*.18
        v.append((x,y,bank(x,y)))
        k = len(v)-1
        if i*j:
            faces.append((k-56,k-55,k,k-1))
a.mesh('Mossy bank',v,faces,grass)
for m in blades:
    v,faces = [],[]
    for i in range(850):
        x,y = U(-10,-1.8),U(-2.23,2)
        z = bank(x,y)
        if z<-.05:
            continue
        h = U(.07,.29)
        for j in range(4):
            k = len(v)
            v.extend([(x-.019,y,z-.026),(x+.019,y,z-.026),(x+U(-.16,.19),y+U(-.13,.13),z+h*U(.48,1.43))])
            faces.append((k,k+1,k+2))
    a.mesh('Tufts',v,faces,m)
reed = a.mat('Reed heads',(.165,.048,.009),.86)
for j in range(55):
    x,y = choice([(-7.7,-2),(-2.44,.65),(4.41,1.22),(-8.4,-4.2)])
    x,y = x+U(-.74,.65),y+U(-.31,.28)
    h = U(.44,1.02)
    a.tube('Rush',[(x,y,-.09),(x+.084,y,h*.65),(x+.18,y,h)],.014,blades[1])
    if j%3:
        a.oval('Bulrush',(x+.18,y,h),(.047,.048,.16),reed,rot=(0,.19,0),sides=8)


a.group('05 | The forked maple')
bark = a.mat('Umber bark',(.115,.041,.019),.85,texture=4,stretch=(2,2,.38))
powder = a.mat('Fresh snow',snow,.86,emission=.18)
wood,faces,caps,blanket,cf = [],[],[],[],[]
tips = []


def limb(path):
    """Grow rings normal to the centre line. Snow starts just inside each upper face."""
    points = [V(p[:3]) for p in path]
    for j,p in enumerate(points):
        tangent = (points[min(j+1,len(path)-1)]-points[max(j-1,0)]).normalized()
        side = tangent.cross(V((0,0,1))).normalized()
        if not j:
            ref = side
        if ref.dot(side)<0:
            side = -side
        ref = side
        up = side.cross(tangent)
        if up.z<0:
            up = -up
        r = path[j][3]
        k = len(wood)
        for i in range(12):
            t = (i-3)*tau/12
            wood.append(p+r*(up*cos(t)+side*sin(t)))
            if j:
                u,w = k+i,k+(i+1)%12
                faces.append((u-12,w-12,w,u))
        c = len(caps)
        for i in range(7):
            t = (i-3)*tau/12
            q = p+r*(up*cos(t)+side*sin(t))
            caps.append(q-.004*up)
            blanket.append(q+up*(min(.117,r*1.55)*max(0,cos(t))**.6*up.z**2-.004))
            if j and i:
                u = c+i
                cf.append((u-8,u-7,u,u-1))
    faces.append(tuple(range(k,k+12)))


limb([(-5.24,0,.27,.68),(-5,.03,.89,.48),(-4.66,0,1.38,.392),(-4.63,-.11,1.93,.344),
      (-4.23,-.06,2.52,.31),(-4.04,.05,3.12,.26),(-4.24,.02,3.78,.19),(-3.98,.1,4.48,.13),
      (-3.56,0,4.94,.087),(-3.72,0,5.63,.04)])
for i in range(8):
    t = tau*i/8
    limb([(-5,0,.96,.21),(-5+.49*cos(t),.48*sin(t),.62,.17),(-5+1.4*cos(t),1.37*sin(t),.17,.035)])


def twig(p,d,r,n):
    mid = p+d*.5+V((U(-.14,.14),U(-.12,.12),U(-.16,.16)))
    end = p+d
    limb([(*p,r),(*mid,r*.72),(*end,r*.44)])
    if n:
        for sign in (-1,1):
            axis = V((sign*U(.41,.93),U(-.75,.75),U(-.23,.68)))
            twig(end,(d.normalized()*.73+axis).normalized()*d.length*U(.57,.81),r*.56,n-1)
        twig(mid,V((U(-.72,.72),U(-.76,.76),U(.1,.86)))*d.length*.67,r*.42,n-1)
    else:
        tips.extend([end,mid])


for path in [
    [(-4.42,0,2.23,.24),(-3.37,.07,2.63,.195),(-2.69,.15,3.11,.14),(-1.72,.04,3.24,.102),(-.86,.1,3.78,.063)],
    [(-4.18,0,2.63,.23),(-5.09,.1,2.97,.18),(-5.57,.02,3.62,.12),(-6.37,.1,3.98,.066)],
    [(-4.12,0,3.4,.18),(-3.4,-.23,3.98,.14),(-2.72,-.4,4.16,.105),(-2.18,-.54,4.93,.068)],
    [(-4.2,.03,3.74,.14),(-4.87,.09,4.24,.12),(-5.08,.3,5.02,.08)],
    [(-4.63,0,1.67,.15),(-5.51,-.15,2.31,.1),(-6.38,-.19,2.4,.072),(-6.88,-.23,2.87,.042)]]:
    limb(path)
    for j in range(1,len(path)):
        x,y,z,r = path[j]
        sign = -1 if x<-4.5 else 1
        twig(V((x,y,z)),V((sign*U(.18,.84),U(-.67,.78),U(.34,.92))),r*.67,2)
        if j==len(path)-1:
            twig(V((x,y,z)),V((sign*.87,.2,.18)),r*.73,2)
for i in range(6):
    twig(V((-3.72,0,5.58)),V((U(-.84,.89),U(-.83,.83),U(.2,.62))),.037,2)
tree = a.mesh('Split trunk',wood,faces,bark)
cap = a.mesh('Snow on upper bark',caps,cf,powder)
animate(cap,'hide_render',[(1,False),(76,True),(562,False)])
cap.shape_key_add(name='Inside bark')
full = cap.shape_key_add(name='Accumulation')
for vert,q in zip(full.data,blanket):
    vert.co = q
animate(full,'value',[(1,.49),(76,0),(561,0),(682,.96),(720,1)])

a.group('06 | Petals and leaves')
gold = [(1,.36,.016),(.92,.145,.008),(.64,.043,.006),(1,.58,.034),(.85,.21,.006)]
fall = [a.mat('Acer | airborne',c,.61,emission=.34) for c in gold]
petal = a.mat('Apple blossom',(1,.58,.56),.74,emission=.36)
# Six points form a folded blade. Group nearby sprigs by changes in pigment.
tiles = {}
for tip in tips:
    cell = tuple(round(v*1.36) for v in tip)
    tiles.setdefault(cell,[]).append(tip)
batches = [[] for _ in range(24)]
for group in tiles.values():
    choice(batches).extend(group)


def leaf(v,f,p,d,w):
    k = len(v)
    v.extend([p,p+.35*d+w,p+.73*d+.77*w,p+d,p+.62*d-w,p+.44*d+V((0,0,.034))])
    for j in range(5):
        f.append((k+j,k+(j+1)%5,k+5))


for i,batch in enumerate(batches):
    if not batch:
        continue
    delay = i*3
    c = choice(gold)
    green = (U(.042,.25),U(.29,.56),U(.018,.056))
    m = a.mat('Canopy patch %02d'%i,green,.68,emission=.26)
    for prop in ('Base Color','Emission Color'):
        color(a.shader(m).inputs[prop],[(50,(.59,.74,.105)),(215,green),(349+delay,green),(416+delay,c),(544,(.55,.08,.009))])
    v,f,flowers = [],[],[]
    for p in batch:
        for j in range(33):
            t = U(0,tau)
            u = V((cos(t),sin(t),U(-.87,.89)))
            startpoint = p+u*U(0,.22)
            d = u*U(.17,.355)
            w = V((-sin(t),cos(t),U(-.85,.85)))*U(.079,.136)
            leaf(v,f,startpoint,d,w)
        flowers.append((p,(.103,.105,.084)))
    ob = a.mesh('Leaves %02d'%i,v,f,m)
    canopy(ob,delay,rng)
    animate(ob,'hide_render',[(1,True),(49+delay,False),(548+delay//4,True)])
    verts, faces, origins = [], [], []
    for p,_ in flowers:
        for j in range(5):
            t = j*tau/5
            direction = V((cos(t),-.46,sin(t)))
            side = V((-sin(t),0,cos(t)))
            k = len(verts)
            verts.extend([p,p+.079*direction+.045*side,p+.133*direction,p+.079*direction-.045*side])
            origins.extend([p]*4)
            faces.append((k,k+1,k+2,k+3))
    buds = a.mesh('Rosettes',verts,faces,petal)
    animate(buds,'hide_render',[(1,True),(21+delay//2,False),(202+delay//2,True)])
    buds.shape_key_add(name='Blossom')
    folded = buds.shape_key_add(name='Bud')
    for j,vert in enumerate(folded.data):
        vert.co = origins[j]
    animate(folded,'value',[(1,1),(20+delay//2,1),(83+delay//2,0),(135+delay//2,.23),(202+delay//2,1)])

for i in range(137):
    autumn = i>=26
    p = choice([p for p in tips if p.x>-2.6 and p.z<5.3])
    v,f = [],[]
    for angle in (-.89,0,.89):
        leaf(v,f,V(zero),V((cos(angle),sin(angle),0))*(.17 if angle else .25),V((-sin(angle),cos(angle),0))*.066)
    ob = a.mesh('Windfall' if autumn else 'Petal',v,f,choice(fall) if autumn else petal)
    first = rng.randint(419,515) if autumn else rng.randint(91,161)
    duration = rng.randint(40,69)
    dx = U(2.9,5.15) if autumn else U(1.3,3.6)
    size = U(.67,1.19) if autumn else .42
    phase, landing = U(0,tau),U(-2.85,-1.25)
    if i in range(26,34):
        first = 454-duration+(i-26)*2
        dx = 1.8+(i-26)*.31
    drift(ob,p,first,duration,dx,size,phase,landing)
    if i%4==0:
        ring = a.tube('Landing ripple',[(cos(t*tau/44),sin(t*tau/44),0) for t in range(45)],.014,ice)
        ring.location = (p.x+dx,landing,.006)
        f = first+duration
        animate(ring,'scale',[(f,zero),(f+4,(.14,.14,.66)),(f+15,(.46,.46,.5)),(f+24,(.63,.63,.01))])
        animate(ring,'location',[(f+14,ring.location.copy()),(f+24,(p.x+dx,landing,-.025))])


a.group('07 | Falling snow')
for i in range(12):
    flakes = []
    for j in range(57):
        r = U(.011,.04)
        flakes.append(((U(-12,11),U(-7,9),U(0,9)),(r,r,r)))
    ob = a.balls('Snow flurry',flakes,powder,sides=6)
    first = 548+i*8
    animate(ob,'location',[(first,(-1,0,13)),(first+85,(.7,0,-9.4))])
    ob.visible_shadow = False
    animate(ob,'hide_render',[(1,True),(first,False),(first+85,True)])
a.finish(here.parents[1]/'scenes/a-year-in-thirty-seconds/a-year-in-thirty-seconds-generated.blend',
         hero=457,end=720,size=(2560,1440),samples=24)
print('Build seconds',round(time.perf_counter()-start,2),len(s.objects),'objects')


