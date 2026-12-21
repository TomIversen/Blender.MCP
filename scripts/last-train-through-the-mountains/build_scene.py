"""Autumn on the mountain line. Distances in metres."""
import bpy
import random
from math import sin, cos, pi, sqrt, atan2, exp
from mathutils import Vector, noise
from pathlib import Path

random.seed(1709)
U = random.uniform
pick = random.choice
bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
s.render.engine = 'CYCLES'
s.cycles.samples = 40
s.cycles.adaptive_threshold = .045
s.cycles.max_bounces = 4
s.cycles.volume_bounces = 1
s.cycles.use_denoising = True
s.render.resolution_x, s.render.resolution_y = 3840, 2160
s.render.resolution_percentage = 100
s.render.fps = 24
s.frame_end = 1
s.view_settings.look = 'AgX - Medium High Contrast'
s.world = bpy.data.worlds.new('Evening skylight')
s.world.color = (.36,.46,.63)
s.world.use_nodes=True
bg=s.world.node_tree.nodes.get('Background')
bg.inputs[0].default_value=(.26,.39,.62,1)
bg.inputs[1].default_value=.68

def group(name):
    global col
    col = bpy.data.collections.new(name)
    s.collection.children.link(col)

def obj(name,data):
    o = bpy.data.objects.new(name,data)
    col.objects.link(o)
    return o

group('01 | Photography')
cam = obj('Valley overlook',bpy.data.cameras.new('42 mm'))
cam.location = (34,-54,6)
cam.rotation_euler = (Vector((0,0,-.7))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.lens = 42
s.camera = cam
sun = obj('Last sunlight',bpy.data.lights.new('Amber','SUN'))
sun.data.energy = 5.5
sun.data.color = (1,.61,.29)
sun.data.angle = .055
sun.rotation_euler = Vector((-.52,.88,-.51)).to_track_quat('-Z','Y').to_euler()

def mat(name,c,grain=0,metal=0,glow=0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*c,1)
    m.use_nodes = True
    t = m.node_tree
    new,link = t.nodes.new,t.links.new
    p = t.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value = (*c,1)
    p.inputs['Metallic'].default_value = metal
    p.inputs['Roughness'].default_value = .32 if metal else .78
    if glow:
        p.inputs['Emission Color'].default_value = (*c,1)
        p.inputs['Emission Strength'].default_value = glow
    if grain:
        n = new('ShaderNodeTexNoise')
        n.location = (-850,180)
        n.inputs['Scale'].default_value = grain
        n.inputs['Detail'].default_value = 6
        link(new('ShaderNodeNewGeometry').outputs['Position'],n.inputs[0])
        r = new('ShaderNodeValToRGB')
        r.location = (-550,320)
        for e,x,v in zip(r.color_ramp.elements,(.32,.68),(.38,1.37)):
            e.position=x
            e.color=(*(a*v for a in c),1)
        link(n.outputs[0],r.inputs[0])
        link(r.outputs[0],p.inputs[0])
        b = new('ShaderNodeBump')
        b.location=(-340,-170)
        b.inputs['Distance'].default_value=.067/grain
        b.inputs['Strength'].default_value=.68
        link(n.outputs[0],b.inputs['Height'])
        link(b.outputs[0],p.inputs['Normal'])
    return m

class Parts:
    def __init__(self):
        self.v,self.f,self.ids,self.ms=[],[],[],[]
    def add(self,vs,fs,m):
        k=len(self.v)
        self.v.extend(vs)
        if m not in self.ms:
            self.ms.append(m)
        i=self.ms.index(m)
        for f in fs:
            self.f.append(tuple(k+j for j in f))
            self.ids.append(i)
    def finish(self,name,bevel=0):
        d=bpy.data.meshes.new(name)
        d.from_pydata(self.v,[],self.f)
        for m in self.ms:
            d.materials.append(m)
        d.polygons.foreach_set('material_index',self.ids)
        o=obj(name,d)
        if bevel:
            mod=o.modifiers.new('Rounded edges','BEVEL')
            mod.width=bevel
            mod.segments=2
        return o

def prism(vs,m):
    g.add(vs,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)

def box(x,y,z,a,b,h,m):
    prism([(x+i*a/2,y+j*b/2,z+k*h/2) for k in (-1,1)
           for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],m)

def rod(a,b,r,m,n=10,end=None):
    axis=Vector(b)-Vector(a)
    u=axis.orthogonal().normalized()
    v=axis.normalized().cross(u)
    ring=[u*cos(2*pi*i/n)+v*sin(2*pi*i/n) for i in range(n)]
    g.add([Vector(p)+e*t for p,t in ((a,r),(b,r if end is None else end)) for e in ring],
          [tuple(reversed(range(n))),tuple(range(n,2*n))]+
          [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],m)

def arc(x,y,z):
    return ((136-y)*sin(x/136),136-(136-y)*cos(x/136),z)

def bend():
    g.v=[arc(*v) for v in g.v]

group('02 | Granite viaduct')
detail = random.Random(3819)
vary = detail.uniform


def masonry(name, tint):
    """Mineral grains, moss and water stains below the deck outlets."""
    m = mat(name, tint, 5.6)
    tree = m.node_tree
    link = tree.links.new
    bsdf = tree.nodes.get('Principled BSDF')
    base = tree.nodes.get('Color Ramp')
    geo = next(n for n in tree.nodes if n.type == 'NEW_GEOMETRY')
    geo.location = (-2250, 400)
    pos = geo.outputs['Position']
    base.location = (-610, 680)

    def node(kind, x, y):
        n = tree.nodes.new('ShaderNode' + kind)
        n.location = (x, y)
        return n

    def calc(op, a, b, x, y):
        n = node('Math', x, y)
        n.operation = op
        for i, val in enumerate((a,b)):
            if isinstance(val, (float, int)):
                n.inputs[i].default_value = val
            else:
                link(val, n.inputs[i])
        return n.outputs[0]

    # Recover track distance along the curved wall. Outlets sit above each pier.
    xyz = node('SeparateXYZ', -2020, 1280)
    link(pos, xyz.inputs[0])
    radial = calc('SUBTRACT', 136, xyz.outputs[1], -1820, 1190)
    angle = calc('ARCTAN2', xyz.outputs[0], radial, -1620, 1340)
    phase = calc('MULTIPLY', angle, 136*2*pi/15, -1420, 1340)
    wave = calc('COSINE', phase, 0, -1220, 1340)
    stain = calc('ADD', wave, 1, -1020, 1340)
    width = calc('MULTIPLY', stain, 23, -820, 1340)
    falloff = calc('MULTIPLY', xyz.outputs[2], -.095, -1620, 960)
    distance = calc('ADD', width, falloff, -620, 1340)
    rain = node('Mapping', -2000, 460)
    link(pos, rain.inputs[0])
    rain.inputs['Scale'].default_value = (1.25,1.25,.105)
    erosion = node('TexNoise', -1740, 460)
    link(rain.outputs[0], erosion.inputs[0])
    erosion.inputs['Scale'].default_value = 1.9
    erosion.inputs['Detail'].default_value = 6
    streak = calc('MULTIPLY', erosion.outputs[0], 2.7, -1320, 750)
    damp = calc('SUBTRACT', streak, distance, -390, 1080)
    damp.node.use_clamp = True
    runoff = node('MixRGB', -120, 840)
    runoff.blend_type = 'MULTIPLY'
    link(damp, runoff.inputs[0])
    link(base.outputs[0], runoff.inputs[1])
    runoff.inputs[2].default_value = (.31,.355,.29,1)

    fleck = node('TexNoise', -1700, -280)
    link(pos, fleck.inputs[0])
    fleck.inputs['Scale'].default_value = 1.52
    fleck.inputs['Detail'].default_value = 7
    fleck.inputs['Roughness'].default_value = .71
    patches = node('ValToRGB', -1250, -300)
    link(fleck.outputs[0], patches.inputs[0])
    for e, value, color in zip(patches.color_ramp.elements, (.33,.58),
                                ((.19,.24,.12,1),(1.,1.,1.,1))):
        e.position, e.color = value, color
    age = node('MixRGB', 100, 680)
    age.blend_type = 'MULTIPLY'
    age.inputs[0].default_value = .89
    link(runoff.outputs[0], age.inputs[1])
    link(patches.outputs[0], age.inputs[2])
    link(age.outputs[0], bsdf.inputs[0])
    rough = calc('MULTIPLY', damp, .39, 110, 1150)
    link(calc('SUBTRACT', .82, rough, 325, 1150), bsdf.inputs['Roughness'])
    bsdf.location = (560,550)
    tree.nodes.get('Material Output').location = (900,550)
    return m


stone = [masonry('Quarried granite %02d'%i, c) for i,c in enumerate((
    (.112,.113,.105), (.153,.145,.133), (.16,.156,.141),
    (.18,.17,.161), (.211,.206,.191), (.24,.222,.195)))]
dark = mat('Lime mortar', (.067,.063,.054), 9)
iron = mat('Iron', (.045,.041,.039), 6,.72)
steel = mat('Steel', (.31,.32,.31), 0,.85)
wood = mat('Creosoted oak', (.084,.045,.021), 9)
grain_nodes = wood.node_tree.nodes
stretch = grain_nodes.new('ShaderNodeMapping')
stretch.location = (-1240,260)
stretch.inputs['Scale'].default_value = (4.5,.29,1.5)
source = next(n for n in grain_nodes if n.type=='NEW_GEOMETRY')
source.location = (-1540,260)
wood.node_tree.links.new(source.outputs['Position'],stretch.inputs[0])
wood.node_tree.links.new(stretch.outputs[0],grain_nodes.get('Noise Texture').inputs[0])
rust = mat('Rail oxide', (.16,.063,.022), 8,.48)


def dressed_face(quad, depth, material):
    """Inset a chipped octagonal face above the mortar bed, in the XZ plane."""
    center = sum(quad, Vector((0,0))) / 4
    rim = []
    for i, corner in enumerate(quad):
        for neighbor in (quad[i-1], quad[(i+1)%4]):
            edge = neighbor - corner
            cut = min(.23, vary(.012,.058)/max(.01,edge.length))
            rim.append(corner + edge*cut)
    verts = []
    for shrink, y in ((.982,-2.316),(.967,-depth+.032),(.905,-depth)):
        for p in rim:
            u,v = center.lerp(p, shrink)
            verts.append((u+vary(-.006,.006),y+vary(-.009,.009),v+vary(-.006,.006)))
    verts.append((center.x, -depth-vary(0,.025), center.y))
    faces = [(16+i,16+(i+1)%8,24) for i in range(8)]
    for offset in (0,8):
        for i in range(8):
            j = (i+1)%8
            faces.append((offset+i,offset+j,offset+8+j,offset+8+i))
    g.add(verts, faces, material)


g = Parts()
for x in range(-60,61,15):
    # Keep the original course layout and its random draws for scene continuity.
    for j in range(63):
        z = -.68-j*.4
        def gap(h):
            return 6.15 if h<=-8 else sqrt(max(0,6.15**2-(h+8)**2))
        for side in (-1,1):
            lo,hi = gap(z-.4),gap(z)
            t = min(lo,hi)
            while t<7.499:
                q = min(t+U(.65,1.42),7.5)
                if 7.5-q<.34:
                    q = 7.5
                a,b = (t,q) if side>0 else (-q,-t)
                depth = 2.413+U(-.034,.034)
                color = pick(stone)
                prism([(x+side*max(edge,side*d),y,h) for h,edge in ((z-.4,lo),(z,hi))
                       for d,y in ((a,-2.33),(b,-2.33),(b,2.33),(a,2.33))], dark)
                quad = [Vector((x+side*max(edge,side*d),h))
                            for d,h,edge in ((a,z-.4,lo),(b,z-.4,lo),(b,z,hi),(a,z,hi))]
                dressed_face(quad, depth, color)
                t = q
    # Return the facing around both reveals below the spring line.
    for side in (-1,1):
        for j in range(43):
            z = -8.4 - .4*j
            y = -2.414
            while y < 2.41:
                end = min(y+vary(.65,1.19),2.414)
                if 2.414-end < .3:
                    end = 2.414
                box(x+side*(6.09+vary(-.012,.012)),(y+end)/2,z-.2,
                    .202,end-y-.014,.387,detail.choice(stone))
                y = end
    for i in range(35):
        a,b = pi*i/35, pi*(i+1)/35
        color = pick(stone[2:])
        outer = 6.85+vary(-.042,.042)
        inner = 5.98+vary(-.018,.018)
        # Radial joints follow the crown, with a projecting central keystone.
        if i == 17:
            outer += .14
            inner -= .085
        prism([(x+r*cos(t),y,-8+r*sin(t)) for r in (outer,inner)
               for t,y in ((a,-2.465),(b,-2.465),(b,2.465),(a,2.465))], color)
        quad = [Vector((x+r*cos(t),-8+r*sin(t)))
                for r,t in ((inner,a),(outer,a),(outer,b),(inner,b))]
        dressed_face(quad, 2.65 if i==17 else vary(2.51,2.56), color)
    for side in (-1,1):
        box(x+side*6.78,0,-8.13,1.44,5.17,.32,stone[2])
        box(x+side*6.78,0,-8.34,1.43,5.02,.1,stone[1])
for i in range(-67,67):
    box(i+.5,0,-.535,.993,5.21,.3,pick(stone))
    box(i+.5,0,-.737,.992,5.04,.104,stone[1])
bend()
g.finish('Hand laid voussoirs and piers',.009)

g = Parts()
for i in range(-67,67):
    box(i+.5,0,-.30,1,4.7,.17,dark)
    for side in (-1,1):
        y = side*2.27
        box(i,y,-.195,.174,.176,.068,iron)
        rod((i,y,-.18),(i,y,.67),.027,iron)
        for z in (.22,.66):
            rod((i,y,z),(i+1,y,z),.023,iron)
        rod((i,y,.611),(i,y,.71),.042,rust)
for i in range(-4,5):
    x = i*15+7.5
    box(x,-2.59,-.612,.358,.23,.172,iron)
    box(x,-2.716,-.603,.282,.039,.11,dark)
    for u in (-.11,-.055,0,.055,.11):
        rod((x+u,-2.742,-.658),(x+u,-2.742,-.548),.008,rust,6)
bend()
g.finish('Scuppers, cornice walk and wrought iron guard', .005)

g = Parts()
for i in range(-105,106):
    x = i*.63
    box(x,0,-.208,.258,2.65,.166,wood)
    for side in (-1,1):
        y = side*.752
        box(x,y,-.112,.202,.334,.026,iron)
        for offset in (-.119,.119):
            rod((x,y+offset,-.101),(x,y+offset,-.062),.024,rust,6)
            box(x,y+offset*.754,-.079,.083,.067,.024,steel)
bend()
g.finish('Oak sleepers, tie plates and spikes', .004)
g = Parts()
for i in range(-134,134):
    for side in (-1,1):
        y = side*.752
        # 1.435 m between the gauge faces. The wheel contact plane is z=0.
        for z,width,height,metal in ((-.089,.151,.02,rust),(-.056,.018,.046,rust),
                                     (-.021,.069,.024,rust),(-.0045,.069,.009,steel)):
            box(i*.5+.25,y,z,.5,width,height,metal)
bend()
g.finish('Flat bottom rails with burnished heads')

gravel = [mat('Ballast %d'%i,(c,c*.95,c*.875)) for i,c in enumerate((.049,.083,.119,.17))]
g = Parts()
for i in range(-67,67):
    box(i+.5,0,-.195,1,3.41,.115,gravel[1])
bend()
g.finish('Ballast foundation')

# Each linked ballast patch spans two sleeper intervals. A local arc and
# tangent transform make adjacent patches follow the same 136 m radius.
patches = []
for variant in range(5):
    g = Parts()
    for i in range(22):
        for j in range(60):
            x = (i+.5+vary(-.33,.33))*1.26/22
            y = (j-29.5+vary(-.34,.34))*3.42/60
            if abs(y)<1.33 and abs(x-round(x/.63)*.63)<.138:
                continue
            z = -.135 + vary(-.008,.006) - max(0,abs(y)-1.54)*.23
            r = vary(.036,.065)
            theta = vary(0,pi)
            verts = [(x+r*cos(theta+k*pi*.4), y+r*sin(theta+k*pi*.4),
                      z+vary(-.016,.015)) for k in range(5)]
            verts.extend(((x+vary(-.025,.025),y,z+r*vary(.33,.85)),(x,y,z-r)))
            g.add(verts, [(k,(k+1)%5,5) for k in range(5)] +
                  [((k+1)%5,k,6) for k in range(5)], detail.choice(gravel))
    bend()
    patches.append(g.finish('Crushed granite %02d'%variant))
for i in range(-53,53):
    if i in range(5):
        patch = patches[i]
    else:
        patch = obj('Crushed granite', detail.choice(patches).data)
    patch.location = arc(i*1.26,0,0)
    patch.rotation_euler.z = i*1.26/136

group('03 | Mountain express')
black=mat('Blued boiler',(.019,.024,.027),3,.52)
coal=mat('Anthracite',(.012,.011,.011),9)
red=mat('Oxide red',(.32,.021,.009),6,.38)
wine=mat('Claret enamel',(.23,.018,.012),0,.32)
brass=mat('Brass',(.68,.34,.076),0,.68)
light=mat('Paraffin lamp',(1,.55,.16),0,0,13)
glass=mat('Saloon windows',(1,.36,.065),0,0,1.6)
def vehicle(name,x):
    o=g.finish(name,.009)
    o.location=arc(x,0,0)
    o.rotation_euler.z=x/136

def axle(x,r,drive=False):
    rod((x,-.98,r),(x,.98,r),.11,iron)
    for side in (-1,1):
        y=.75*side
        def disc(rad,width,m,offset=0):
            a=y+side*offset
            rod((x,a-width,r),(x,a+width,r),rad,m,48)
        disc(r,.084,steel)
        disc(r-.047,.091,red if drive else iron)
        disc(r-.105,.096,coal)
        if drive:
            for j in range(16):
                t=j*pi/8
                rod((x,side*.85,r),(x+cos(t)*(r-.09),side*.85,r+sin(t)*(r-.09)),.036,red)
            disc(.18,.06,red,.14)
            disc(.084,.063,steel,.15)

g=Parts()
for x in (-2.48,-.82,.84,2.5): axle(x,.81,True)
for x in (3.9,5.04,-4.07): axle(x,.48)
box(.34,0,1.34,10.9,1.28,.35,black)
box(.34,0,1.696,11,2.67,.115,iron)
box(5.89,0,1, .24,2.86,.43,red)
for side in (-1,1):
    y=side*1.06
    rod((5.8,y,1),(6.32,y,1),.107,iron)
    rod((6.3,y,1),(6.4,y,1),.23,black,28)
    rod((3.32,y,.84),(4.62,y,.84),.35,black,32)
    rod((3.26,y,.84),(3.39,y,.84),.36,steel,32)
    box(.08,y,.61,5.31,.12,.134,steel)
    rod((-.82,y*1.12,.61),(3.55,y*1.12,.88),.079,steel)
    for x in (-2.48,-.82,.84,2.5):
        rod((x,y*.74,.61),(x,y*1.18,.61),.109,iron,16)
    for z in (1.86,1.98,2.96):
        rod((-3,side*.98,z),(4.85,side*.98,z),.035,brass if z>2 else iron)
        for i in range(-3,5):
            rod((i,side*.68,z),(i,side*.99,z),.026,black)
    for i in range(43):
        rod((-3+i*.205,side*1.32,1.7),(-3+i*.205,side*1.365,1.7),.026,steel)
    for x in (5.55,):
        rod((x-.27,y,1.98),(x,y,1.98),.194,black,32)
        rod((x,y,1.98),(x+.026,y,1.98),.149,light,32)
box(-4,0,2.65,2.25,2.85,2.32,black)
box(-4,0,3.88,2.68,3.18,.16,iron)
for side in (-1,1):
    for x in (-4.53,-3.53):
        box(x,side*1.43,3.19,.82,.04,.88,brass)
        box(x,side*1.46,3.19,.71,.03,.76,glass)
    box(-4,side*1.44,2.4,.88,.04,.29,red)
    for j in range(4):
        box(-4.82,side*1.27,.53+j*.29,.64,.37,.05,steel)
rod((-3,0,2.6),(5.27,0,2.6),.905,black,64)
for i in range(9):
    x=-2.72+i*.96
    rod((x,0,2.6),(x+.061,0,2.6),.927,iron if i%3 else brass,64)
for x,r,m in ((5.27,.94,iron),(5.32,.83,black),(5.37,.68,iron),(5.42,.15,brass)):
    rod((x,0,2.6),(x+.06,0,2.6),r,m,64)
for j in range(24):
    t=j*pi/12
    rod((5.3,.862*cos(t),2.6+.862*sin(t)),(5.39,.862*cos(t),2.6+.862*sin(t)),.031,steel)
for x in (-1.9,.1,2.1):
    rod((x,0,3.35),(x,0,3.87),.355,black,32,.32)
    rod((x,0,3.87),(x,0,4),.32,brass,32,.21)
rod((4.34,0,3.35),(4.34,0,4.48),.245,black,36,.37)
rod((4.34,0,4.41),(4.34,0,4.55),.414,iron,36)
vehicle('Compound locomotive',4)
g=Parts()
for x in (-2,-.82,.82,2): axle(x,.49)
box(0,0,1.96,5.16,2.81,2.03,black)
box(0,0,1.19,5.2,2.86,.147,red)
for i in range(320):
    x,y=U(-2.42,2.42),U(-1.21,1.21)
    rod((x,y,2.93),(x+.09,y,3.46-.063*x*x-.23*y*y+U(-.08,.1)),.17,coal,6,.1)
vehicle('Coal tender',-4)
for i in range(4):
    g=Parts()
    for x in (-6,-4.6,4.6,6): axle(x,.48)
    box(0,0,.99,15.2,2.5,.3,iron)
    box(0,0,2.36,14.68,2.89,2.55,wine)
    box(0,0,3.69,14.98,3.06,.16,black)
    box(0,0,3.835,14.86,2.59,.17,iron)
    box(0,0,3.965,14.72,1.78,.115,iron)
    box(7.53,0,2.34,.45,1.8,2.4,iron)
    for side in (-1,1):
        for z in (1.36,2.09,3.41):
            box(0,side*1.45,z,14.65,.045,.041,brass)
        for j in range(12):
            x=(j-5.5)*1.17
            box(x,side*1.46,2.78,1.04,.05,1.1,black)
            box(x,side*1.49,2.78,.89,.028,.968,glass)
            box(x,side*1.52,3.05,.91,.033,.043,wood)
            if U(0,1)<.63:
                a=x+U(-.25,.25)
                rod((a,side*1.52,2.29),(a,side*1.52,2.57),.203,black,9,.123)
                rod((a,side*1.52,2.55),(a+.025,side*1.52,2.78),.106,black)
    vehicle('Vestibule coach %d'%(i+1),-14.55-i*15.53)

group('04 | Romsdal')
def fb(x,y):
    return noise.fractal((x,y,6.8),.85,2.05,6)
def surface(rows,cols,point,m):
    g.add([point(i,j) for j in range(rows) for i in range(cols)],
          [(k,k+1,k+1+cols,k+cols) for j in range(rows-1)
           for k in range(j*cols,j*cols+cols-1)],m)

def bedrock():
    """Layer wet seams, tilted foliation and lichen in world coordinates."""
    m = mat('Band gneiss | wet fractures and lichen', (.1, .1, .1))
    nodes, link = m.node_tree.nodes, m.node_tree.links.new
    shader = nodes.get('Principled BSDF')

    def node(kind, x, y):
        n = nodes.new('ShaderNode' + kind)
        n.location = (x, y)
        return n

    def ramp(source, stops, x, y):
        n = node('ValToRGB', x, y)
        r = n.color_ramp
        r.elements.remove(r.elements[1])
        for i, (position, color) in enumerate(stops):
            e = r.elements.new(position) if i else r.elements[0]
            e.position = position
            e.color = (*color, 1)
        link(source, n.inputs[0])
        return n.outputs[0]

    def mix(a, b, factor, x, y, mode='MIX'):
        n = node('MixRGB', x, y)
        n.blend_type = mode
        link(a, n.inputs[1])
        link(b, n.inputs[2])
        if isinstance(factor, float):
            n.inputs[0].default_value = factor
        else:
            link(factor, n.inputs[0])
        return n.outputs[0]

    geo = node('NewGeometry', -2300, 40)
    pos = geo.outputs['Position']
    mapping = node('Mapping', -2040, 300)
    link(pos, mapping.inputs[0])
    mapping.inputs['Rotation'].default_value[1] = .26
    mapping.inputs['Scale'].default_value = (.72, .71, 3.6)

    def grain(point, scale, x, y):
        n = node('TexNoise', x, y)
        link(point, n.inputs[0])
        n.inputs['Scale'].default_value = scale
        n.inputs['Detail'].default_value = 7
        n.inputs['Roughness'].default_value = .64
        return n.outputs[0]

    bands = grain(mapping.outputs[0], .86, -1780, 480)
    veins = ramp(bands, [
        (.32, (.018,.021,.022)), (.47, (.068,.071,.073)),
        (.53, (.101,.11,.117)), (.63, (.20,.198,.19))
    ], -1400, 600)
    seams = node('TexVoronoi', -1750, 40)
    seams.feature = 'DISTANCE_TO_EDGE'
    seams.inputs['Scale'].default_value = .39
    # Warp joints around mineral bands instead of drawing straight cell edges.
    warp = node('TexNoise', -2320, 860)
    link(pos, warp.inputs[0])
    warp.inputs['Scale'].default_value = .67
    warp.inputs['Detail'].default_value = 6
    warp.inputs['Roughness'].default_value = .66
    distorted = mix(pos, warp.outputs['Color'], .95, -2020, 740, 'ADD')
    link(distorted, seams.inputs[0])
    cracks = ramp(seams.outputs[0], [
        (.001, (.12,)*3), (.009, (.55,)*3), (.029, (1,)*3)
    ], -1420, 185)
    strata = mix(veins, cracks, .92, -1020, 500, 'MULTIPLY')
    patches = grain(pos, .38, -1770, -430)
    up = node('SeparateXYZ', -1740, -880)
    link(geo.outputs['Normal'], up.inputs[0])
    cover = mix(patches, up.outputs[2], .29, -1380, -495)
    mask = ramp(cover, [(.426, (0,)*3), (.55, (1,)*3)], -1050, -280)
    moss = ramp(patches, [(.38, (.017,.03,.007)), (.68, (.133,.15,.041))], -1040, 80)
    color = mix(strata, moss, mask, -590, 370)
    # Streaks from seepage darken the rock and lower surface roughness.
    runoff = node('Mapping', -2050, -1160)
    link(pos, runoff.inputs[0])
    runoff.inputs['Scale'].default_value = (.61, .5, .079)
    streak = grain(runoff.outputs[0], .57, -1750, -1170)
    film = ramp(streak, [(.39, (.24,.29,.31)), (.5, (.74,.78,.8)),
                         (.58, (1.,1.,1.))], -1410, -1160)
    damp = mix(color, film, .88, -360, 500, 'MULTIPLY')
    fine = grain(pos, 5.6, -980, -800)
    flecks = ramp(fine, [(.37, (.28,.26,.24)), (.51, (.85,.86,.89)),
                          (.62, (1.72,1.63,1.5))], -800, 920)
    mineral = mix(damp, flecks, .79, -290, 850, 'MULTIPLY')
    link(mineral, shader.inputs[0])
    height = mix(bands, cracks, .45, -660, -300, 'MULTIPLY')
    bump = node('Bump', -410, -280)
    bump.inputs['Distance'].default_value = .29
    link(height, bump.inputs['Height'])
    grit = node('Bump', -200, -340)
    grit.inputs['Distance'].default_value = .054
    link(bump.outputs[0], grit.inputs['Normal'])
    link(fine, grit.inputs['Height'])
    link(grit.outputs[0], shader.inputs['Normal'])
    rough = mix(patches, film, .55, -650, -1110, 'MULTIPLY')
    link(rough, shader.inputs['Roughness'])
    return m


rock = bedrock()
trunk = mat('Riven spruce bark', (.049,.028,.014))
bark = mat('Silver birch bark', (.28,.23,.17))
needles = [mat('Needles', c) for c in (
    (.012,.029,.021), (.022,.055,.037), (.043,.078,.044), (.073,.10,.042))]
autumn = [mat('Autumn canopy', c) for c in (
    (.15,.037,.007), (.31,.066,.009), (.48,.133,.01),
    (.63,.244,.012), (.73,.39,.035), (.35,.24,.025), (.19,.17,.026))]
up = Vector((0,0,1))


def radial(a):
    return Vector((cos(a), sin(a), 0))


def birch_model(tone):
    """Tapered leaders, forks, hanging branchlets and individual leaf blades."""
    global g
    g = Parts()
    lean = radial(U(0, 6)) * U(.02, .115)
    crown = U(.185, .275)
    for i in range(6):
        rod((0,0,.09), radial(i)*.082, .009, trunk, 5, .002)
    for j in range(4):
        base = (up + lean) * (.16 + j*.042) if j else Vector()
        tip = up + lean if not j else up*U(.69,.93) + radial(j*2.19)*crown*.55 + lean
        rod(base, tip, .011 if not j else .006, bark, 7, .001)
        for k in range(13):
            f = .33 + .62*k/13
            start = base.lerp(tip, f)
            direction = radial(k*2.4 + j*1.3 + U(-.45,.45))
            reach = crown * U(.49,1.15) * (1.1-f)**.48
            end = start + direction*reach + up*U(.065,.155)
            rod(start, end, .0028, trunk, 4, .0007)
            shade = max(1, min(5, tone + pick((-1,0,0,1))))
            for side in (-1,1):
                for h in range(6):
                    fork = start.lerp(end, .25+h*.145)
                    outer = fork + (direction*.55 + up.cross(direction)*side)*U(.027,.077)
                    outer.z += U(-.04,.051)
                    rod(fork, outer, .0011, trunk, 3, .00035)
                    for _ in range(21):
                        p = fork.lerp(outer, U(.21,1.4))
                        p += Vector([U(-.026,.026) for _ in range(3)])
                        u = radial(U(0,6.28))*U(.005,.011)
                        v = up.cross(u)*.65 + up*U(-.009,.009)
                        g.add((p-u,p-v,p+u,p+v), [(0,1,2,3)],
                              autumn[shade+pick((-1,0,0,0,1))])
    return prototype('Mountain birch')


def spruce_model(tone):
    """Whorled limbs with drooping, forked needle sprays."""
    global g
    g = Parts()
    rod((0,0,0), (0,0,1), .012, trunk, 7, .001)
    spread = U(.117,.196)
    foot = U(.07,.27)
    for j in range(152):
        f = j/152
        p = up*(foot + f*(1-foot))
        d = radial(j*2.4+U(-.42,.42))
        w = up.cross(d)
        length = spread*U(.57,1.24)*(1.03-f)**.7
        slope = U(-.53,-.2)+f*.55
        end = p + length*(d + up*slope)
        rod(p, end, .0024*(1.1-f), trunk, 3, .00032)
        for side in (-1,1):
            for i in range(10):
                base = p.lerp(end, .11+i*.092)
                r = length*(1-i*.072)*U(.23,.47)
                tip = base + (d*.59 + side*w*.54 - up*U(.12,.85))*r
                for k in range(5):
                    a = base.lerp(tip, k*.19)
                    b = a + (d*U(.21,.46)+w*U(-.24,.24)-up*U(-.13,.5))*r
                    u = (w + up*U(-1,1))*r*.103
                    g.add((base,a-u,b,a+u,tip), [(0,1,2),(0,2,3),(1,4,3)],
                          needles[tone+pick((-1,0,0,1))])
    return prototype('Norway spruce')


def prototype(name):
    mesh = g.finish(name)
    mesh.location = (0,0,-120)
    return mesh.data


group('04a | Linked tree library')
fir = [spruce_model(i) for i in (1,2,1,2)]
birch = [birch_model(i) for i in (1,2,3,4,5)]
group('04b | Autumn woodland')


def plant(x,y,z,h):
    deciduous = U(0,1) < (.34+.21*sin(.36*x+.1*y))
    o = obj('Birch' if deciduous else 'Spruce', pick(birch if deciduous else fir))
    o.location = (x,y,z-.085*h)
    o.rotation_euler = (U(-.085,.085), U(-.085,.085), U(0,6.28))
    o.scale = (h,h,h*.78 if deciduous else h)


def weathered_surface(name):
    ob = g.finish(name)
    ob.data.polygons.foreach_set('use_smooth', [True]*len(ob.data.polygons))
    return ob


def ground(x,y):
    bank = min(1.18*abs(x+.63*min(y,0))-42,-.45)
    cut = y-x*x/275
    return (bank - max(0,y-10)*.37 + .46*max(cut,0) + .10*max(-cut,0)
            + fb(x*.075,y*.07)*3.2 - 2.1 + fb(x*.38,y*.37)*.62)


g = Parts()
surface(291, 632, lambda i,j: (i*.25-110,j*.25-31,ground(i*.25-110,j*.25-31)), rock)
weathered_surface('Valley slopes')
for i in range(2350):
    x,y = U(-95,38),U(-30,40)
    if abs(y-x*x/275)<4.6 or (y<0 and abs(x)<28): continue
    if y>8 and abs(x+.63*y-22)<6: continue
    if abs(x+.63*y)>37+.5*y: continue
    plant(x,y,ground(x,y),U(3,11))


def cliff(x,z):
    # Keep the lip clear of buttresses so the cascade remains in front.
    lip = min(1, abs(x+2)/6)
    joint = x+.19*z+fb(x*.14,z*.09)*.63
    shelves = abs(fb(joint*.23,z*.084))*2.5 + abs(fb(x*.28,(z-.24*x)*.43))*.69
    # Fold the exposed beds, with small fractured edges following the dip.
    bed = z - .29*x + fb(x*.11,z*.12)*.69
    folds = abs(fb(joint*.076,bed*.58))*.56 + fb(x*.71,z*.74)*.19
    return (52 + fb(x*.048,z*.025)*5 + fb(x*.24,z*.056)*1.4
            + max(0,z-12)*.36 + lip*(shelves*.72+folds-1.08))


def summit(x):
    return 12+abs(x+2)*.23+fb(x*.053,4)*5


def face(i,j):
    x = i*.17-122
    z = -34+(summit(x)+34)*j/375
    return x,cliff(x,z),z


group('04c | Gorge and outcrops')
g = Parts()
surface(376, 914, face, rock)
weathered_surface('Fractured headwall')
for i in range(385):
    x = U(-116,24)
    if abs(x+2)>4:
        z = summit(x)
        plant(x,cliff(x,z),z-.44,U(3,11))

for j in range(3):
    g=Parts()
    def ridge(a,b):
        x=a*1.6-460
        y=94+88*j+b*1.6
        return x,y,-12+sin(b*pi/100)*(49+j*23+32*fb(x*.018,y*.015)+abs(x+100)*.14)
    surface(101,430,ridge,mat('High peaks',(.17,.19,.235),.09))
    weathered_surface('Distant ridge')

def outcrop(cx, cy, h, r, corners):
    """Erode a ledge around its planting point and taper its foot into the wall."""
    base = sum(p[2] for p in corners[:4]) / 4
    levels = ((0,.24,1.62), (.18,.62,1.03), (.43,.9,.65),
              (.69,1,.18), (.9,1.,.02), (.985,.89,0), (1,.62,.08))
    count = 13
    verts, faces = [], []
    lean = .41 * sin(cx*7+h)
    lateral = [p[0]-cx for p in corners[:4]]
    for row, (t, width, setback) in enumerate(levels):
        for j in range(count):
            a = 2*pi*j/count
            dx = r*width*cos(a) + .17*lateral[(j+row//3)%4]
            dy = sin(a)*width
            z = base + (h-base)*t + dx*.24
            x = cx + dx + lean*(1-t)
            depth = corners[j%4][1] - cy
            y = cy + setback + dy*(.98 if dy<0 else 3.7) + .065*depth
            chip = fb(x*1.21+cy, z*1.8)
            shear = fb(x*.61,z*.64)
            verts.append((x+.23*shear, y+.41*chip+.37*shear, z+.21*chip))
            if row:
                k = (row-1)*count
                nxt = (j+1)%count
                faces.append((k+j,k+nxt,k+count+nxt,k+count+j))
    faces.append(tuple(reversed(range(count))))
    faces.append(tuple(range(len(verts)-count,len(verts))))
    g.add(verts, faces, rock)


# Plant clusters on actual rock shelves, leaving open areas of steep wall.
g = Parts()
for i in range(123):
    x, z = U(-86,26), U(-30,12)
    if abs(x+2)<6 or (x<3 and fb(x*.046,z*.061)<-.17):
        continue
    width = U(1.5,4.8)
    for j in range(8):
        cx = x+U(-width,width)
        h = z+U(-.53,.3)+.21*(cx-x)
        cy = cliff(cx,h)-U(.57,1.65)
        r = U(.55,1.69)
        corners = [(cx+dx*r+U(-.22,.22), cy+dy+U(-.3,.3), height+dx*.21*r+U(-.2,.2))
               for height in (h-U(2,6),h)
               for dx,dy in ((-1,-.67),(1,-.67),(1,3.7),(-1,3.7))]
        outcrop(cx, cy, h, r, corners)
        if j%2 == 0:
            plant(cx,cy,h,U(2.6,8.4))
        for _ in range(2):
            plant(cx+U(-.5,.5),cy,h,U(.59,1.68))
weathered_surface('Weathered ledges')
# Talus and low vegetation along the near bank.
group('04d | Scree and scrub')
random.seed(149)
g = Parts()
for i in range(810):
    x,y = U(-39,-14),U(-15,6)
    if abs(y-x*x/275)<3.7:
        continue
    z = ground(x,y)
    radius = U(.17,1.13)
    rod((x+.2,y,z-radius), (x-.2,y,z+radius*.45), radius, rock,
        pick((5,6,7)), radius*U(.28,.84))
    if i%3==0:
        plant(x,y,z,U(.84,3.4))
    if i%11==0 and x<-27:
        plant(x,y,z,U(4,9))
weathered_surface('Talus')
for i in range(94):
    x = U(4,19)
    z = summit(x)
    plant(x,cliff(x,z),z-.4,U(4,10))

random.seed(7753)
water=mat('Falling water',(.51,.64,.74),1,0,.24)
g=Parts()
for j in range(176):
    x=pick([U(-4,-3),U(-3,-1.7),U(-1.6,-1.25),U(-.84,-.2)])
    z=summit(x)
    offset=U(0,1.4)
    drift=U(-2,2)
    w=U(.022,.126)
    def fall(a,b):
        t=b/80
        h=z-53*t*t
        return (x+a*w+sin(t*12+x)*t*.54+U(-.18,.18)*t+drift*t*t,
                min(cliff(x,z)-t*10-offset-1.5,cliff(x,h)-.52-offset),h)
    surface(81,2,fall,water)
g.finish('Cascade')

group('05 | Air and steam')
def mist(name,density,steam=False):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    t=m.node_tree
    t.nodes.clear()
    new,link=t.nodes.new,t.links.new
    out=new('ShaderNodeOutputMaterial')
    v=new('ShaderNodeVolumeScatter')
    v.location=(-220,0)
    v.inputs[0].default_value=(.95,.965,1,1) if steam else (.32,.49,.88,1)
    v.inputs[1].default_value=density
    link(v.outputs[0],out.inputs['Volume'])
    if steam:
        tc=new('ShaderNodeTexCoord')
        dist=new('ShaderNodeVectorMath')
        dist.operation='DISTANCE'
        link(tc.outputs[0],dist.inputs[0])
        dist.inputs[1].default_value=(.5,.5,.5)
        n=new('ShaderNodeTexNoise')
        n.inputs['Scale'].default_value=4
        link(tc.outputs[0],n.inputs[0])
        sub=new('ShaderNodeMath')
        sub.operation='SUBTRACT'
        link(n.outputs[0],sub.inputs[0])
        link(dist.outputs[1],sub.inputs[1])
        ramp=new('ShaderNodeMapRange')
        ramp.inputs[1].default_value=.225
        ramp.inputs[2].default_value=.46
        ramp.inputs[4].default_value=density
        link(sub.outputs[0],ramp.inputs[0])
        link(ramp.outputs[0],v.inputs[1])
        for i,node in enumerate((ramp,sub,n,dist,tc)):
            node.location=(-500-240*i,0)
    return m

g=Parts()
box(-70,115,40,550,348,190,mist('Blue distance',.0035))
g.finish('Evening haze')
for i in range(28):
    t=(i/27)**1.6
    r=.55+t**.68*3.86
    g=Parts()
    box(0,0,0,2,2,2,mist('Steam',6.2*exp(-2.65*t),True))
    o=g.finish('Exhaust')
    o.location=(8.34-36*t*t,.28+t*U(-1,1),4.57+5.6*sqrt(t)+r*U(-.38,.38))
    o.scale=(r*1.48,r,r)
    o.rotation_euler.y=U(-.52,.52)
for i in range(15):
    g=Parts()
    box(0,0,0,2,2,2,mist('Fine spray',.12,True))
    o=g.finish('Spindrift')
    o.location=(U(-5,0),U(38,43),U(-28,4))
    o.scale=(U(2,5),4,U(4,8))
path=Path(__file__).resolve().parents[2]/'scenes'/Path(__file__).parent.name
target=path/(path.name+'-generated.blend')
assert bpy.app.version[:3]==(5,2,6) and not target.exists()
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
