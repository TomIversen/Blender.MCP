"""Autumn on the mountain line. Distances in metres."""
import bpy
import sys
import random
from math import sin, cos, pi, sqrt, atan2, exp
from mathutils import Vector, noise
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parent))
import mountain_line as line
import weather_motion as effects

# The original five-second study remains available for comparison.
full_route = '--study' not in sys.argv
random.seed(1709)
U = random.uniform
pick = random.choice
bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
s.render.engine = 'CYCLES'
s.cycles.device = 'GPU'
s.cycles.samples = 64
s.cycles.adaptive_threshold = .035
s.cycles.max_bounces = 4
s.cycles.volume_bounces = 1
s.cycles.use_denoising = not full_route
if full_route:
    # Keep the sampling pattern fixed between frames. Neither output uses
    # a denoiser or temporal averaging.
    s.cycles.use_preview_denoising = False
    s.cycles.use_animated_seed = False
    s.cycles.volume_biased = True
    s.cycles.sample_clamp_indirect = 3.0
    s['delivery_phase'] = '8.7'
s.render.resolution_x, s.render.resolution_y = 3840, 2160
s.render.resolution_percentage = 100
s.render.fps = 24
s.frame_end = 1
s.view_settings.look = 'AgX - Medium High Contrast'
s.world = bpy.data.worlds.new('Evening skylight')
s.world.color = (.36,.46,.63)
s.world.use_nodes=True
bg=s.world.node_tree.nodes.get('Background')
bg.inputs[0].default_value=(.196,.342,.585,1)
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
sun.data.energy = 4.2
sun.data.color = (1,.61,.29)
sun.data.angle = .055
sun.rotation_euler = Vector((-.52,.88,-.51)).to_track_quat('-Z','Y').to_euler()

# Phase 6. Keep the established lens and camera position. Large sources
# stand in for a break in the clouds and the open sky across the gorge.
def light_bank(name, position, aim, width, height, watts, color, scatter):
    lamp = obj(name, bpy.data.lights.new(name, 'AREA'))
    lamp.location = position
    lamp.rotation_euler = (Vector(aim)-lamp.location).to_track_quat('-Z','Y').to_euler()
    lamp.data.shape = 'RECTANGLE'
    lamp.data.size = width
    lamp.data.size_y = height
    lamp.data.energy = watts
    lamp.data.color = color
    lamp.data.volume_factor = scatter
    return lamp


rim = light_bank('Sun break | backlight', (-4,12,14), (0,0,3), 23,5,2440,
           (1,.51,.205), .41)
rim.data.specular_factor = .58
light_bank('Sky | boiler reflection', (6,-10,9), (3,0,2.5), 15,3,775,
           (.56,.76,1), .035)
s.view_settings.look = 'AgX - High Contrast'
s.view_settings.exposure = .11
s.render.compositor_device = 'CPU'


def finish_still():
    """Grade scene-linear light before the AgX display transform."""
    tree = bpy.data.node_groups.new('Valley | dusk finish','CompositorNodeTree')
    s.compositing_node_group = tree
    tree.interface.new_socket(name='Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    source = tree.nodes.new('CompositorNodeRLayers')
    source.location = (-640,0)
    glow = tree.nodes.new('CompositorNodeGlare')
    glow.location = (-380,0)
    glow.label = 'Bloom on the lanterns'
    for key,value in [('Type','Fog Glow'),('Quality','High'),('Size',.34),
                      ('Threshold',1.65),('Smoothness',.34),('Strength',.29)]:
        glow.inputs[key].default_value = value
    grade = tree.nodes.new('CompositorNodeColorBalance')
    grade.location = (-80,0)
    grade.label = 'Blue shadows and amber highlights'
    for socket in grade.inputs:
        if socket.type == 'RGBA' and socket.name == 'Lift':
            socket.default_value = (.991,.998,1.008,1)
        if socket.type == 'RGBA' and socket.name == 'Gain':
            socket.default_value = (1.031,1.009,.982,1)
    out = tree.nodes.new('NodeGroupOutput')
    out.location = (290,0)
    for a,b in ((source,glow),(glow,grade),(grade,out)):
        tree.links.new(a.outputs['Image'],b.inputs['Image'])


finish_still()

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
    if full_route:
        return line.point(x,y,z)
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
for i in (range(-539,397) if full_route else range(-107,106)):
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
for i in (range(2*line.START,2*line.END) if full_route else range(-136,134)):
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
for i in (range(line.START,line.END) if full_route else range(-67,67)):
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
for i in (range(-270,199) if full_route else range(-54,53)):
    if i in range(5):
        patch = patches[i]
    else:
        patch = obj('Crushed granite', detail.choice(patches).data)
    patch.location = arc(i*1.26,0,0)
    patch.rotation_euler.z = line.pose(i*1.26)[2] if full_route else i*1.26/136

group('03 | Mountain express')
# Independent stream for fittings. Preserve the original coal and passenger
# draws so rebuilding the train leaves the surrounding woodland unchanged.
rng = random.Random(4756)
black = mat('Boiler enamel', (.019,.028,.034), 2.1,.52)
soot = mat('Dry smokebox soot', (.015,.014,.014), 9)
coal = mat('Broken anthracite', (.013,.014,.016), 13,.31)
red = mat('Oxblood paint', (.22,.019,.009), 6,.4)
wine = mat('Claret enamel', (.183,.015,.012), 0,.29)
brass = mat('Tarnished brass', (.53,.252,.059), 4,.67)
copper = mat('Heat-darkened copper', (.32,.101,.033), 8,.66)
oil = mat('Oiled steel', (.11,.122,.134), 7,.82)
chrome = mat('Polished rod edges', (.43,.46,.47), 0,.71)
light = mat('Paraffin lamps', (1,.61,.24), 0,0,12)
linen = mat('Pleated shades', (.31,.115,.041), 12,0,.63)
velvet = mat('Green moquette', (.018,.043,.036), 8)
lamps = [mat('Amber compartment', (1,.395,.119), 0,0,k)
         for k in (.016,.30,.81,1.39,2.15)]
skin = mat('Lamplit profile', (.19,.079,.038), 0,0,.23)
coats = [mat('Wool coat', c) for c in ((.036,.023,.015),(.06,.02,.014),(.012,.02,.031))]
black.node_tree.nodes.get('Principled BSDF').inputs['Coat Weight'].default_value = .42
oil.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value = .22


def glazing():
    pane = mat('Reflective carriage glazing', (.21,.33,.44), 0,.75)
    tree = pane.node_tree
    paint = tree.nodes.get('Principled BSDF')
    paint.inputs['Roughness'].default_value = .105
    transparent = tree.nodes.new('ShaderNodeBsdfTransparent')
    transparent.location = (0,270)
    transparent.inputs[0].default_value = (.94,.962,.985,1)
    mix = tree.nodes.new('ShaderNodeMixShader')
    mix.location = (340,160)
    mix.inputs[0].default_value = .115
    tree.links.new(transparent.outputs[0],mix.inputs[1])
    tree.links.new(paint.outputs[0],mix.inputs[2])
    out = tree.nodes.get('Material Output')
    out.location = (580,160)
    tree.links.new(mix.outputs[0],out.inputs[0])
    return pane


glass = glazing()


# Phase 7: one distance channel for the entire circular test section.
RADIUS = 136.0
SPEED = line.SPEED if full_route else 3.45
s.frame_end = 1080 if full_route else 120
motion = obj('Railway | travel in metres', None)
motion.empty_display_type = 'CIRCLE'
motion.empty_display_size = .4
vehicles = []
for frame in (1, s.frame_end):
    motion['distance'] = (frame-(line.HERO if full_route else 1))*SPEED/s.render.fps
    motion.keyframe_insert(data_path='["distance"]', frame=frame)
for curve in motion.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
    for key in curve.keyframe_points:
        key.interpolation = 'LINEAR'
    curve.extrapolation = 'LINEAR'


def driven(ob, path, index, expression):
    driver = ob.driver_add(path,index).driver
    var = driver.variables.new()
    var.name = 'd'
    var.type = 'SINGLE_PROP'
    var.targets[0].id = motion
    var.targets[0].data_path = '["distance"]'
    driver.expression = expression
    assert driver.is_simple_expression, expression


def follow_arc(ob, distance, inset=0):
    # Radial shift places the coach centre on the chord joining its bogies.
    ob['station'] = distance
    if full_route:
        return
    angle = f'(({distance}+d)/136)'
    driven(ob,'location',0,f'{RADIUS-inset}*sin({angle})')
    driven(ob,'location',1,f'136-{RADIUS-inset}*cos({angle})')
    driven(ob,'rotation_euler',2,angle)


def vehicle(name, distance, inset=0):
    global root
    root = obj(name,None)
    root.empty_display_type = 'PLAIN_AXES'
    root.empty_display_size = .5
    root['inset'] = inset
    vehicles.append(root)
    follow_arc(root,distance,inset)


def chord_inset(half_span):
    return RADIUS-sqrt(RADIUS**2-half_span**2)


def bogie(x, half_span):
    # Relative yaw is constant on this circular track. Each pivot lies
    # on the chord defined by the two individual wheel contact positions.
    truck = obj('Swivelling bogie',None)
    truck.parent = root
    truck['half_span'] = half_span
    truck.empty_display_size = .25
    radial = sqrt(RADIUS**2-half_span**2-x*x)
    truck.location = (x,RADIUS-root['inset']-radial,0)
    truck.rotation_euler.z = atan2(x,radial)
    return truck


def component(name, bevel=.006, pivot=(0,0,0)):
    global g
    if pivot != (0,0,0):
        g.v = [Vector(v)-Vector(pivot) for v in g.v]
    o = g.finish(name,bevel)
    o.parent = root
    o.location = pivot
    g = Parts()
    return o


def lettering(label, position, size, side):
    data = bpy.data.curves.new('Raised brass lettering','FONT')
    data.body = label
    data.size = size
    data.align_x = data.align_y = 'CENTER'
    data.extrude = .004
    data.materials.append(brass)
    o = obj(label,data)
    o.parent = root
    o.rotation_euler = (pi/2,0,pi if side>0 else 0)
    o.location = position


def tube(points, r, metal):
    for a,b in zip(points,points[1:]):
        rod(a,b,r,metal,12)
    for p in points[1:-1]:
        rod((p[0],p[1],p[2]-r), (p[0],p[1],p[2]+r), r*1.15,metal,12)


def hoop(x,y,z,r,inner,width,metal,n=48):
    for i in range(n):
        a,b = 2*pi*i/n, 2*pi*(i+1)/n
        prism([(x+radius*cos(t),v,z+radius*sin(t)) for radius in (r,inner)
               for t,v in ((a,y-width),(b,y-width),(b,y+width),(a,y+width))],metal)


def axle(x,r,drive=False,truck=None):
    rod((x,-.98,r),(x,.98,r),.107,iron)
    for side in (-1,1):
        first_vertex = len(g.v)
        y = .752*side
        hoop(x,y,r,r,r-.054,.077,steel)
        hoop(x,y,r,r-.054,r-.112,.084,red if drive else iron)
        for j in range(16 if drive else 10):
            t = j*2*pi/(16 if drive else 10)
            rod((x,y,r),(x+cos(t)*(r-.08),y,r+sin(t)*(r-.08)),
                .054,red if drive else iron,7,.033)
        for radius,reach,metal in ((.16,.177,red if drive else iron),(.093,.204,steel)):
            rod((x,y,r),(x,y+side*reach,r),radius,metal,24)
        if drive:
            for j in range(8):
                a,b = .70+j*.19,.90+j*.19
                prism([(x+radius*cos(t),v,r+radius*sin(t)) for radius in (.72,.525)
                       for t,v in ((a,y-.086),(b,y-.086),(b,y+.086),(a,y+.086))],red)
            rod((x+.14,y,.465),(x+.14,side*1.147,.465),.113,red,20)
            rod((x,y,r),(x+.14,y,.465),.103,red,12)
            if side>0:
                for i in range(first_vertex,len(g.v)):
                    u,v,w = g.v[i]
                    g.v[i] = (x+w-r,v,r-(u-x))
    wheel = component('Driving axle' if drive else 'Carrying axle',0,(x,0,r))
    if truck is not None:
        wheel.parent = truck
    wheel['radius'] = r
    driven(wheel,'rotation_euler',1,f'd/{r}')


def roof(length,mid,half,z,rise):
    for j in range(24):
        a,b = (j-12)/12,(j-11)/12
        prism([(x,half*t,z+rise*(1-t*t)+dz) for dz in (-.098,0)
               for x,t in ((mid-length/2,a),(mid+length/2,a),
                           (mid+length/2,b),(mid-length/2,b))],iron)


def passenger(x,y,z,scale,looking,driver=False):
    """Seated figures and cab crew, including a face in profile."""
    coat = rng.choice(coats)
    def point(dx,dy,dz):
        return x+looking*dx*scale,y+dy*scale,z+dz*scale
    rod(point(0,0,-.21),point(.04,0,.23),.199*scale,coat,12,.143*scale)
    rod(point(.04,0,.21),point(.065,0,.38),.087*scale,skin,14,.107*scale)
    rod(point(.069,0,.34),point(.059,0,.449),.116*scale,coal,14,.081*scale)
    rod(point(.127,0,.296),point(.182,0,.284),.035*scale,skin,7,.012*scale)
    if driver or rng.random()<.4:
        rod(point(.09,0,.379),point(.09,0,.4),.146*scale,coat,16)
        rod(point(.061,0,.4),point(.061,0,.474),.111*scale,coat,16)
    for side in (-1,1):
        tube([point(0,.144*side,.16),point(.09,.18*side,-.02),
              point(.25,.15*side,.06)],.051*scale,coat)


vehicle('Compound locomotive | 47',4,.0127)
engine = root
g = Parts()
drivers = (-2.48,-.82,.84,2.5)
for x in drivers:
    axle(x,.81,True)
pilot = bogie(4.47,.57)
for x in (-.57,.57):
    axle(x,.48,truck=pilot)
axle(0,.48,truck=bogie(-4.07,0))

# The rear crank leads by a quarter turn. The four pins on each side
# describe identical circles, so the coupling rods translate without tilt.
for side in (-1,1):
    y = side*1.054
    angle = '(d/.81)' if side<0 else '(d/.81+pi/2)'
    xpin = f'(-.82+.14*cos({angle})-.345*sin({angle}))'
    zpin = f'(.81-.14*sin({angle})-.345*cos({angle}))'
    box(.15,y,.465,5.03,.083,.113,steel)
    box(.15,y+side*.043,.465,4.96,.009,.045,oil)
    for x in drivers:
        for radius,offset,metal in ((.148,1.103,oil),(.104,1.124,steel),(.054,1.147,brass)):
            rod((x+.14,side*1.014,.465),(x+.14,side*offset,.465),radius,metal,16)
        box(x+.14,y,.62,.079,.071,.059,brass)
    coupling = component('Coupling rod',.005,(-.68,y,.465))
    # The wrist pin slides at constant cylinder height. Solve its position
    # from the fixed connecting rod length rather than stretching the mesh.
    wrist = 2.84
    length = sqrt((wrist+.68)**2+.375**2)
    tilt = f'asin((.84-{zpin})/{length})'
    reach = f'{length}*cos({tilt})'
    rod((-.68,side*1.181,.465),(wrist,side*1.181,.84),.087,chrome,8,.055)
    rod((-.68,side*1.11,.465),(-.68,side*1.261,.465),.14,oil,24)
    rod((-.68,side*1.26,.465),(-.68,side*1.283,.465),.073,steel,8)
    main = component('Main connecting rod',.005,(-.68,side*1.181,.465))
    # Keep small rod movements away from Blender's near-zero rotation cutoff.
    rest = atan2(.375,wrist+.68)
    if full_route:
        from mathutils import Matrix
        main.data.transform(Matrix.Rotation(-pi/2,4,'Y'))
        rest += pi/2
    for link in (coupling,main):
        link['side'] = side
        driven(link,'location',0,xpin)
        driven(link,'location',2,zpin)
    driven(main,'rotation_euler',1,
           f'{rest}-{tilt}')
    box(wrist,side*1.177,.84,.301,.185,.17,oil)
    rod((wrist,side*1.18,.84),(4.11,side*1.18,.84),.054,chrome)
    rod((wrist,y,.84),(wrist,side*1.29,.84),.054,brass,8)
    slide = component('Crosshead and piston',.005,(wrist,side*1.181,.84))
    slide['side'] = side
    driven(slide,'location',0,f'{xpin}+{reach}')
    for z in (.711,.969):
        box(2.72,side*1.18,z,1.39,.139,.037,steel)
    box(3.89,side*1.061,1.302,1.12,.49,.346,soot)
    rod((3.29,side*1.2,1.36),(3.47,side*1.2,1.36),.086,brass,16)
    rod((1.42,side*1.189,1.61),(1.62,side*1.19,1.36),.051,oil)
    rod((1.62,side*1.12,1.36),(1.62,side*1.29,1.36),.054,brass,8)
    component('Fixed slide bars')
    rod((1.54,side*1.2,1.36),(3.85,side*1.2,1.36),.037,steel)
    valve = component('Valve spindle',.003,(1.54,side*1.2,1.36))
    driven(valve,'location',0,f'1.54+.086*sin({angle})')

box(.34,0,1.34,10.9,1.28,.35,black)
box(.34,0,1.696,11,2.67,.115,iron)
box(5.89,0,1,.24,2.86,.43,red)
for side in (-1,1):
    y = side*1.06
    rod((5.8,y,1),(6.32,y,1),.107,iron)
    rod((6.3,y,1),(6.4,y,1),.23,black,28)
    rod((3.32,y,.84),(4.62,y,.84),.35,black,32)
    for x in (3.36,3.62,4.34,4.61):
        rod((x,y,.84),(x+.047,y,.84),.362,oil,32)
    for j in range(12):
        t = j*pi/6
        rod((4.6,y+.29*cos(t),.84+.29*sin(t)),
            (4.69,y+.29*cos(t),.84+.29*sin(t)),.03,steel,6)
    tube([(3.88,y,1.12),(3.88,y,1.88),(4.12,y,2.14),(4.12,side*.64,2.27)],.118,soot)
    for z in (1.87,1.98,2.96):
        rod((-3,side*.98,z),(4.85,side*.98,z),.026,brass if z>2 else copper)
        for i in range(-3,5):
            rod((i,side*.57,z),(i,side*.99,z),.019,black)
            rod((i,side*.98,z),(i+.08,side*.98,z),.046,oil,8)
    for i in range(43):
        rod((-3+i*.205,side*1.32,1.7),(-3+i*.205,side*1.365,1.7),.026,steel)
    box(5.31,y,1.802,.39,.294,.109,iron)
    rod((5.19,y,2.047),(5.55,y,2.047),.209,black,32)
    rod((5.55,y,2.047),(5.61,y,2.047),.192,brass,32)
    rod((5.61,y,2.047),(5.63,y,2.047),.149,light,32)
    rod((5.334,y,2.23),(5.334,y,2.31),.075,iron,14)
    for z in (.88,1.12):
        for dy in (.19,-.19):
            rod((5.99,y+dy,z),(6.06,y+dy,z),.033,steel,6)
tube([(6,0,1),(6.24,0,.91),(6.24,0,.71),(6.1,0,.68)],.059,oil)
component('Running boards, cylinders and headlamps')

rod((-3,0,2.6),(3.13,0,2.6),.905,black,72)
rod((3.13,0,2.6),(5.27,0,2.6),.912,soot,72)
for i in range(9):
    x = -2.72+i*.96
    rod((x,0,2.6),(x+.055,0,2.6),.927,oil if i%3 else brass,72)
for x,r,m in ((5.27,.94,iron),(5.32,.83,soot),(5.37,.68,oil),(5.42,.58,soot)):
    rod((x,0,2.6),(x+.06,0,2.6),r,m,64)
for j in range(24):
    t = j*pi/12
    rod((5.3,.862*cos(t),2.6+.862*sin(t)),(5.39,.862*cos(t),2.6+.862*sin(t)),.031,steel)
    if j%3 == 0:
        rod((5.46,.55*cos(t),2.6+.55*sin(t)),(5.46,.771*cos(t),2.6+.771*sin(t)),.042,iron)
for t in (0,pi/3,2*pi/3):
    rod((5.54,-.39*cos(t),2.6-.39*sin(t)),(5.54,.39*cos(t),2.6+.39*sin(t)),.024,steel)
rod((5.47,0,2.6),(5.61,0,2.6),.099,brass,12)
for x in (-1.9,.1,2.1):
    rod((x,0,3.35),(x,0,3.81),.355,black,32,.32)
    for j in range(6):
        a,b = j*pi/12,(j+1)*pi/12
        rod((x,0,3.81+.212*sin(a)),(x,0,3.81+.212*sin(b)),.32*cos(a),black,32,.32*cos(b))
    rod((x,0,3.735),(x,0,3.77),.341,brass,32)
rod((4.34,0,3.35),(4.34,0,4.48),.245,soot,36,.37)
rod((4.34,0,4.41),(4.34,0,4.55),.414,iron,36)
for x in (-1.14,-.92):
    rod((x,0,3.45),(x,0,3.92),.072,brass,12)
    rod((x,0,3.89),(x,0,3.96),.106,oil,12)
component('Lagged boiler, dry smokebox and clamps',.004)

for side in (-1,1):
    y = side*1.055
    for j in range(2):
        x = -1.72+j*.34
        rod((x,y,2.07),(x,y,2.76),.139,oil,20)
        for k in range(7):
            z = 2.13+.087*k
            rod((x,y,z),(x,y,z+.024),.16,brass if k in (0,6) else black,20)
        tube([(x,y,2.72),(x,y,2.91),(x+.18,y,3.12),(x+.18,side*.56,3.29)],.036,copper)
    for j in range(3):
        z = 2.19+.108*j
        end = 1.38+j*.23
        tube([(-1.4,y,z),(end,y,z),(end+.27,y,z+.33),(end+.27,side*.61,z+.51)],.028,copper)
        for x in (-.83,.43,1.275):
            rod((x,y,z),(x+.065,y,z),.048,brass,8)
    for x in (-2.57,2.77):
        hoop(x,y,2.552,.144,.119,.025,red,20)
        for j in range(4):
            t = j*pi/2
            rod((x,y,2.552),(x+.13*cos(t),y,2.552+.13*sin(t)),.013,red)
        rod((x,side*.82,2.552),(x,side*1.089,2.552),.035,brass)
    rod((-.96,y,1.508),(1.84,y,1.508),.104,black,24)
    for x in (-.81,1.61):
        rod((x,y,1.508),(x+.074,y,1.508),.116,steel,24)
component('Feed pumps, copper supply lines and valves')

box(-4,0,2.17,2.25,2.85,1.02,black)
box(-4,0,3.71,2.25,2.85,.19,black)
box(-5.09,0,3.1,.079,2.8,1.22,wood)
box(-2.915,0,3.1,.079,2.83,1.22,black)
box(-4.996,0,3.15,.024,2.55,1.02,lamps[2])
box(-4,0,3.648,1.64,1.78,.049,lamps[3])
box(-4,0,3.14,2.04,.04,1.068,lamps[3])
roof(2.65,-4,1.586,3.84,.32)
for side in (-1,1):
    for x in (-5.04,-4.03,-3.02):
        box(x,side*1.36,3.14,.159,.143,1.04,black)
    for x in (-4.535,-3.525):
        for z in (2.718,3.574):
            box(x,side*1.405,z,.915,.086,.071,brass)
        box(x,side*1.391,3.144,.044,.066,.804,wood)
        box(x,side*1.32,3.144,.88,.008,.82,glass)
    passenger(-3.754,side*1.003,2.847,1.15,1,True)
    box(-4,side*1.44,2.28,.88,.04,.327,brass)
    box(-4,side*1.469,2.28,.819,.024,.268,red)
    lettering('47',(-4,side*1.491,2.28),.31,side)
    for j in range(4):
        box(-4.82,side*1.27,.53+j*.29,.64,.37,.05,steel)
    for x in (-5.023,-4.526):
        rod((x,side*1.475,1.3),(x,side*1.475,2.59),.024,brass)
component('Cab, crew and curved canopy')

vehicle('Coal tender',-4,chord_inset(1.41))
for center in (-1.41,1.41):
    truck = bogie(center,.59)
    for x in (-.59,.59):
        axle(x,.49,truck=truck)
box(0,0,1.96,5.16,2.81,2.03,black)
box(0,0,1.19,5.2,2.86,.147,red)
for side in (-1,1):
    box(0,side*1.377,3.041,5.13,.109,.29,iron)
    for z in (1.46,2.887,3.161):
        box(0,side*1.432,z,5.19,.049,.043,oil)
        for j in range(29):
            x = -2.46+j*.176
            rod((x,side*1.441,z),(x,side*1.473,z),.026,steel,8)
    for x in (-2.45,-1.37,1.37,2.45):
        box(x,side*1.41,2.181,.053,.084,1.48,iron)
    lettering('47',(0,side*1.422,2.19),.57,side)
for side in (-1,1):
    for end in (-1,1):
        rod((end*2.48,side*.91,1.086),(end*2.695,side*.91,1.086),.094,iron)
        rod((end*2.65,side*.91,1.086),(end*2.714,side*.91,1.086),.174,oil,20)
component('Riveted bunker')
for i in range(320):
    x,y = U(-2.42,2.42),U(-1.21,1.21)
    z = 3.51-.062*x*x-.188*y*y+U(-.08,.1)
    for _ in range(4):
        p = Vector((x+rng.uniform(-.1,.1),y+rng.uniform(-.1,.1),z))
        axis = Vector((rng.uniform(-.092,.092),rng.uniform(-.092,.092),.104))
        rod(p-axis,p+axis,rng.uniform(.074,.152),rng.choice((coal,coal,soot)),5,.058)
component('Split coal',0)

for i in range(4):
    vehicle('Vestibule coach %d'%(i+1),-14.61-i*15.66,chord_inset(5.3))
    for center in (-5.3,5.3):
        truck = bogie(center,.7)
        for x in (-.7,.7):
            axle(x,.48,truck=truck)
        for side in (-1,1):
            box(0,side*.944,.654,2.055,.174,.209,black)
            for k in range(4):
                box(0,side*1.044,.546+.071*k,.76-.08*k,.11,.049,steel)
        component('Bogie side frames').parent = truck
    box(0,0,.99,15.2,2.5,.3,iron)
    box(0,0,1.649,14.68,2.89,1.102,wine)
    box(0,0,3.469,14.68,2.89,.274,wine)
    roof(14.96,0,1.54,3.676,.363)
    for x in (-7.26,7.26):
        box(x,0,2.76,.15,2.89,1.16,wine)
    box(7.53,0,2.34,.45,1.8,2.4,iron)
    for j in range(5):
        box(7.353+.091*j,0,2.34,.038,1.952,2.53,soot)
    for j in range(6):
        x = (j-2.5)*2.34
        rod((x,0,4),(x,0,4.158),.103,iron,16)
        rod((x,0,4.15),(x,0,4.204),.171,steel,16,.101)
    for side in (-1,1):
        for z in (1.36,2.09,3.41):
            box(0,side*1.45,z,14.65,.045,.022,brass)
        for x in (-6.435,6.435):
            box(x,side*1.456,1.711,1.017,.044,.777,wood)
            box(x,side*1.484,1.711,.93,.036,.692,wine)
            rod((x+.37,side*1.544,1.912),(x+.37,side*1.544,2.343),.027,brass)
            box(x,side*1.392,.895,1.156,.45,.064,steel)
        for j in range(10):
            x = (j-4.5)*1.17
            box(x,side*1.449,1.724,1.082,.024,.606,wine)
            for z in (1.431,2.017):
                box(x,side*1.462,z,1.081,.019,.018,red)
        lettering(str(21+i),(.58,side*1.478,1.74),.285,side)
        for j in range(13):
            box((j-6)*1.17,side*1.448,1.746,.037,.031,.699,red)
            box((j-6)*1.17,side*1.37,2.77,.198,.161,1.165,wine)
    component('Carriage body, ventilators and sprung bogies')
    for side in (-1,1):
        for j in range(12):
            x = (j-5.5)*1.17
            glow = lamps[rng.choice((1,2,3,3,4))] if (j+3*i)%7 else wood
            # A lit partition behind each seat and a narrow upper pane.
            box(x,side*.764,2.77,1.18,.047,1.189,glow)
            box(x,side*.985,3.305,1.141,1.071,.044,glow)
            for edge in (-1,1):
                box(x+edge*.541,side*.942,2.772,.042,.49,1.16,glow)
                box(x+edge*.461,side*1.398,2.773,.052,.077,1.126,wood)
            for z in (2.248,3.057,3.29):
                box(x,side*1.393,z,.96,.095,.056,wood)
            box(x,side*1.373,2.77,.926,.008,1.051,glass)
            seat = rng.choice((-1,1))
            box(x+.331*seat,side*1.022,2.317,.083,.413,.379,velvet)
            if rng.random()<.61:
                for k in range(rng.randint(2,6)):
                    box(x+seat*(.416-.051*k),side*(1.282+.032*(k%2)),
                        2.777,.056,.049,1.022,linen)
            if U(0,1)<.63:
                a = x+U(-.25,.25)
                passenger(a+.111*side,side*rng.uniform(.994,1.104),2.411,
                          rng.uniform(.88,1.13),-seat)
    component('Compartment interiors and glazing',.003)

# Rigid pin-to-pin drawbars on this constant-radius section. The anchors
# belong to different vehicles and are checked independently in verify_motion.
for index,(front,back) in enumerate(zip(vehicles,vehicles[1:])):
    a,b = [(-5.0,2.48),(-2.48,7.45),(-7.45,7.45)][min(index,2)]
    def anchor(car, x):
        angle = car['station']/RADIUS
        return Vector(arc(car['station'],car['inset'],1.0))+Vector((x*cos(angle),x*sin(angle),0))
    p,q = anchor(front,a),anchor(back,b)
    g = Parts()
    length = (q-p).length
    box(length/2,0,0,length,.138,.12,oil)
    for x in (0,length):
        rod((x,0,-.16),(x,0,.16),.071,steel)
    bar = g.finish('Drawbar %d'%(index+1),.009)
    bar['length'] = length
    bar['front_pin'] = a
    bar['back_pin'] = b
    bar.parent = front
    bar.location = (a,0,1)
    bar.rotation_euler.z = atan2(q.y-p.y,q.x-p.x)-front['station']/RADIUS

group('03b | Tracking shot')
tracking = obj('Running gear | tracking camera',bpy.data.cameras.new('Axle study'))
tracking.parent = engine
tracking.location = (1.88,-7.95,1.71)
tracking.rotation_euler = (Vector((.21,-.92,.962))-tracking.location).to_track_quat('-Z','Y').to_euler()
tracking.data.lens = 32
for number,camera in ((1,cam),(37,tracking)):
    marker = s.timeline_markers.new(camera.name,frame=number)
    marker.camera = camera
s.camera = cam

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
    height = (bank - max(0,y-10)*.37 + .46*max(cut,0) + .10*max(-cut,0)
            + fb(x*.075,y*.07)*3.2 - 2.1 + fb(x*.38,y*.37)*.62)
    if full_route and x < -58:
        across = (y-16.17)*cos(67/136)+(x+64.31)*sin(67/136)
        height = min(height,-.4+max(0,abs(across)-3))
    return height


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
    retreat = max(0,-x-89)*.9 if full_route else 0
    return (52 + retreat + fb(x*.048,z*.025)*5 + fb(x*.24,z*.056)*1.4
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
        if full_route:
            y += max(0,min(160,(abs(x)-58)*2.8))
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

group('05a | Falls and suspended spray')
# A snapshot of the flow. Distances are in metres and flight times in seconds.
flow = random.Random(7753)
draw = flow.uniform
foam = [mat('Aerated water %02d'%i, c, 3.1, 0, e) for i,(c,e) in enumerate((
    ((.127,.211,.26),.12), ((.292,.426,.498),.19),
    ((.47,.59,.64),.29), ((.65,.75,.78),.34),
    ((.81,.89,.92),.42)))]
wet = mat('Wet rock at the brink', (.037,.045,.049), 2.3, .18)
channels = [(-4.65,-4.27,1.65,-.44), (-3.94,-2.57,3.24,-.21),
            (-2.54,-1.68,2.76,.07), (-1.24,-.37,2.34,.26),
            (-.16,.27,1.49,.57)]


def lip(x):
    return summit(x)+.22+.125*sin(5*x)+.06*sin(12*x)


def trajectory(x, y, z, speed, drift, time, seed):
    drop = 4.905*time*time
    # Fluctuations are correlated within a stream. Wind carries lighter
    # spray across the gorge as the jets lose forward speed.
    breakup = min(1, drop/15)
    ripple = sin(9*time+seed)+.46*sin(19*time+2*seed)
    across = drift*time - .094*time*time + .083*ripple*breakup
    forward = speed*time/(1+.096*time)
    h = z-drop
    return (x+across, min(y-forward,cliff(x+across,h)-.19), h)


# Anchor the free-falling jets to a shallow upstream reach and a broken sill.
g = Parts()
for j in range(47):
    x = -5.3+j*.13
    h = lip(x)
    y = cliff(x,summit(x))
    rise = .27 if any(a<x<b for a,b,_,_ in channels) else -.19
    rod((x,y+.65,h-1.84),(x+.09,y-.13,h-rise),.59,wet,7,.3)
for j in range(44):
    x = draw(-5.9,1.2)
    if any(a-.09<x<b+.09 for a,b,_,_ in channels):
        continue
    z = lip(x)
    y = cliff(x,summit(x))
    rod((x,y+.24,z-1.62),(x+draw(-.22,.22),y-.06,z+draw(0,.39)),
        draw(.23,.52),rock,7,.18)
g.finish('Split rock sill', .037)

g = Parts()
droplets = Parts()
launches = []
spray_tones = [m.copy() for m in foam[1:]] if full_route else foam[1:]
for left,right,speed,spread in channels:
    for j in range(int((right-left)*39)):
        x = draw(left,right)
        h = lip(x)+draw(-.035,.052)
        y = cliff(x,summit(x))-draw(.17,.44)
        velocity = speed*draw(.84,1.18)
        drift = spread+draw(-.25,.25)
        width = draw(.021,.078)
        seed = x*3+draw(-.39,.39)
        tone = flow.choice([0,1,1,2,2,3,3,4])
        verts, faces = [], []
        # The first pair of points lies upstream. The remaining points
        # sample at equal time intervals, stretching as the flow accelerates.
        lifetime = draw(2.49,4.09)
        for k in range(-1,153):
            t = max(0,k)*.027
            px,py,pz = trajectory(x,y,h,velocity,drift,t,seed)
            if k < 0:
                py = y+3.6
                pz += .24
            amplitude = min(.34,.023+t*t*.059)
            px += draw(-amplitude,amplitude)*.19
            py += draw(-amplitude,amplitude)*.44
            w = width*(1+.45*sin(22*t+seed))*draw(.61,1.29)/(1+.55*t)
            verts.extend(((px-w,py,pz),(px+w,py+.48*w,pz)))
            if k>=0 and t<lifetime and (t<.8 or draw(0,1)>.145*(t-.8)**2):
                idx = 2*k
                faces.append((idx,idx+2,idx+3,idx+1))
        g.add(verts,faces,foam[tone])
        # Short streaks separate from the core, with the greatest spread
        # low in the gorge where the water has broken into spray.
        for j in range(128):
            t = draw(.24,3.57)
            px,py,pz = trajectory(x,y,h,velocity,drift,t,seed)
            dx = flow.gauss(0,.057+t*t*.135)
            px += dx
            py -= draw(.09,.68)*t
            r = draw(.005,.024)
            length = draw(.043,.162)*t
            if full_route and j%2:
                flow.choice(spray_tones)
                continue
            if full_route:
                # Keep corners together and let Geometry Nodes advance each streak.
                launches.append((round(drift+dx/max(t,.8),2),round(-velocity-.34,2),round(t*4/3.57,3)))
                px,py,pz = x,y-.13,h
            droplets.add([(px-r,py,pz),(px,py,pz+length),
                          (px+r,py,pz),(px+dx*.012,py,pz-length)],
                         [(0,1,2,3)],flow.choice(spray_tones))
jets = g.finish('Five braided falls')
if full_route:
    effects.flow_coordinates(jets,2,.027,-1,foam)

# Fine foam in the core softens the contrast between individual jets.
sheet = mat('Churned water behind the spray',(.33,.465,.54),1.7,0,.18)
tree = sheet.node_tree
surface_shader = tree.nodes.get('Principled BSDF')
transparent = tree.nodes.new('ShaderNodeBsdfTransparent')
transparent.location = (0,390)
blend = tree.nodes.new('ShaderNodeMixShader')
blend.location = (340,200)
tree.links.new(transparent.outputs[0],blend.inputs[1])
tree.links.new(surface_shader.outputs[0],blend.inputs[2])
tree.links.new(tree.nodes.get('Noise Texture').outputs[0],blend.inputs[0])
output = tree.nodes.get('Material Output')
output.location = (580,170)
tree.links.new(blend.outputs[0],output.inputs[0])
g = Parts()
for left,right,speed,spread in channels:
    if right-left<.5:
        continue
    for layer in range(2):
        def core(a,b):
            time = b*.023
            u = a/12
            x = left+(right-left)*u
            gap = .08*layer+.13
            y = cliff(x,summit(x))-gap
            px,py,pz = trajectory(x,y,lip(x),speed*.94,spread,time,x)
            fan = (.16*time+.35*time*time)*(u-.5)
            return (px+fan+.055*sin(19*time+layer),py+.18*fb(x,time*4),pz)
        surface(136,13,core,sheet)
cores = g.finish('Aerated cores')
drops = droplets.finish('Airborne droplets')
if full_route:
    effects.flow_coordinates(cores,13,.023,0,[sheet])
    effects.droplets(drops,launches)


def cloud(name, color, density, scale, detail, threshold, anisotropy=.14):
    """Taper turbulent density to zero before the edges of each volume."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    tree = m.node_tree
    tree.nodes.clear()
    link = tree.links.new

    def node(kind, x, y):
        n = tree.nodes.new('ShaderNode'+kind)
        n.location = x,y
        return n

    tex = node('TexCoord',-1430,100)
    pos = tex.outputs['Generated']
    radius = node('VectorMath',-1180,-250)
    radius.operation = 'DISTANCE'
    link(pos,radius.inputs[0])
    radius.inputs[1].default_value = (.5,.5,.5)
    turbulence = node('TexNoise',-1190,250)
    link(pos,turbulence.inputs[0])
    turbulence.inputs['Scale'].default_value = scale
    turbulence.inputs['Detail'].default_value = detail
    turbulence.inputs['Roughness'].default_value = .62
    turbulence.inputs['Distortion'].default_value = .38
    shape = node('Math',-920,160)
    shape.operation = 'SUBTRACT'
    link(turbulence.outputs[0],shape.inputs[0])
    link(radius.outputs[1],shape.inputs[1])
    pattern = node('MapRange',-700,180)
    pattern.interpolation_type = 'SMOOTHERSTEP'
    link(shape.outputs[0],pattern.inputs[0])
    pattern.inputs[1].default_value = threshold
    pattern.inputs[2].default_value = threshold+.34
    pattern.inputs[4].default_value = density
    edge = node('MapRange',-700,-190)
    edge.interpolation_type = 'SMOOTHERSTEP'
    link(radius.outputs[1],edge.inputs[0])
    edge.inputs[1].default_value = .315
    edge.inputs[2].default_value = .494
    edge.inputs[3].default_value = 1
    edge.inputs[4].default_value = 0
    mask = node('Math',-435,100)
    mask.operation = 'MULTIPLY'
    link(pattern.outputs[0],mask.inputs[0])
    link(edge.outputs[0],mask.inputs[1])
    v = node('VolumeScatter',-220,100)
    v.inputs['Anisotropy'].default_value = anisotropy
    v.inputs['Color'].default_value = (*color,1)
    link(mask.outputs[0],v.inputs['Density'])
    link(v.outputs[0],node('OutputMaterial',0,100).inputs['Volume'])
    return m


def puff(name, material, center, size, angle=0):
    global g
    g = Parts()
    box(0,0,0,2,2,2,material)
    ob = g.finish(name)
    ob.location = center
    ob.scale = size
    ob.rotation_euler.y = angle
    return ob


spray = cloud('Backlit spindrift',(.68,.86,1),.39,4.3,4,.118)
for i in range(11):
    t = (i+1)/11
    r = 1.52+t*5.3
    puff('Frayed margins',spray,(-2+draw(-1.9,1.7),47-t*10,13-41*t),
         (r,r*.77,4+4*t),draw(-.21,.21))
group('05b | Cool air below the crossing')
air = bpy.data.materials.new('Blue distance')
air.use_nodes = True
tree = air.node_tree
tree.nodes.clear()
out = tree.nodes.new('ShaderNodeOutputMaterial')
scatter = tree.nodes.new('ShaderNodeVolumeScatter')
scatter.location = (-220,0)
scatter.inputs['Color'].default_value = (.33,.50,.86,1)
scatter.inputs['Density'].default_value = .00285
tree.links.new(scatter.outputs[0],out.inputs['Volume'])
puff('Clear upper gorge',air,(-70,115,40),(275,174,95))
pool = cloud('Cold valley floor',(.37,.61,.94),.059,3,3,.055)
puff('River inversion',pool,(-12,16,-24),(79,41,21))
puff('Spray drifting below arches',spray,(-6,32,-25),(18,17,13),.13)
puff('Mist above the river',pool,(-24,23,-13),(27,19,7),-.09)

group('05c | Exhaust')
flow.seed(246)
# Place successive exhaust pulses by age. Fresh steam rises vertically
# before the slipstream trails it back above the tender and coaches.
for i in ([] if full_route else range(22)):
    age = (i/21)**1.32
    trail = 42*age**1.65
    lift = 5.12*(1-exp(-6.1*age))
    x = 8.34-trail
    y = .29+trail*.055+draw(-.46,.46)*age
    z = 4.61+lift+(.62*sin(25*age)+.43*sin(11*age))*min(1,age*8)
    r = .57+4.47*age**.69
    strength = 6.6*exp(-3.44*age)*(1+.42*cos(2.45*i))
    vapor = cloud('Exhaust %02d'%i,(.972,.985,1),strength,3.37+age*1.8,5,.183+.058*age,.06)
    puff('Steam pulse %02d'%i,vapor,(x,y,z),(r*(.92+age*.97),r*.92,r*1.12),
         draw(-.44,.44))
    if i in (3,5,7,10,12,15,18,20):
        puff('Curl in the wake',vapor,(x-r*.53,y-.47*r,z+.599*r),
             (r*.78,r*.53,r*.64),draw(-.71,.71))

# Delay the drift of older exhaust behind the moving chimney.
for plume in ([] if full_route else col.objects):
    x,y,z = plume.location
    lag = min(1,max(0,(8.34-x)/42))
    driven(plume,'location',0,f'{x}+d*{1-.62*lag}')
    driven(plume,'location',1,f'{y}+d*({x}+d*.5)/136')
    driven(plume,'location',2,f'{z}+{.16*min(1,lag*12)}*sin(1.4*d+{lag*8})')
s.frame_set(1)
if full_route:
    # The shared mesh helpers use the builder's current Parts accumulator.
    line.travel(s, vehicles)
    effects.atmosphere(sys.modules[__name__])
    effects.exhaust(sys.modules[__name__])
    line.terrain(sys.modules[__name__])
    import wayside
    wayside.build(sys.modules[__name__])
    import film_cameras
    film_cameras.build(sys.modules[__name__])
path=Path(__file__).resolve().parents[2]/'scenes'/Path(__file__).parent.name
target=path/(path.name+'-generated.blend')
assert bpy.app.version[:3]==(5,2,6) and not target.exists()
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
