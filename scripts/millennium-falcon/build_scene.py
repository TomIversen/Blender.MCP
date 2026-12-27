"""Millennium Falcon exterior. Bow faces negative Y."""
import bpy
from math import sin, cos, pi, radians, sqrt, atan2
from mathutils import Vector, Matrix
from pathlib import Path
import random

out = Path(__file__).resolve().parents[2]/'scenes/millennium-falcon/millennium-falcon-generated.blend'
if out.exists():
    raise FileExistsError(out)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
rng = random.Random(1300)
tau = 2*pi

def group(name):
    global collection
    collection = bpy.data.collections.new(name)
    scene.collection.children.link(collection)

def obj(name, data):
    o = bpy.data.objects.new(name, data)
    collection.objects.link(o)
    return o

def pos(x,y,z):
    return Vector((x,y,z))*.05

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

def worn(name,rgb):
    m = paint(name,rgb,.27)
    nodes,links = m.node_tree.nodes,m.node_tree.links
    p = next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
    tex = nodes.new('ShaderNodeTexCoord')
    tex.location = (-1100,0)
    noise = nodes.new('ShaderNodeTexNoise')
    noise.location = (-880,0)
    noise.inputs['Scale'].default_value = 5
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

ivory,ash,sand,grey = [worn('Hull '+str(i),(v,v*.96,v*.86)) for i,v in enumerate([.65,.46,.55,.34])]
red = worn('Oxide red',(.43,.063,.038))
ochre = worn('Old primer',(.6,.31,.07))
iron = worn('Gunmetal',(.18,.18,.17))
carbon = paint('Graphite',(.034,.037,.043))
black = paint('Intake',(.006,.009,.012))
glass = paint('Cockpit glazing',(.006,.024,.049),.58)
blue = paint('Ion exhaust',(.13,.68,1),.12,5)
lamp = paint('Navigation',(1,.24,.045),.1,3)
alloy = [ivory,ash,sand,ash,sand,grey]
def panel():
    return pick(alloy*5+[red,red,ochre,iron])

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
        b.width = bevel*.05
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

def sector(name,a,b,r,t,lo,hi,m,n=5):
    # Closed cross sections follow the circumference.
    rows = []
    for i in range(n+1):
        q = a+(b-a)*i/n
        rows.append([radial(q,u,z) for u,z in [(r,lo[0]),(r,hi[0]),(t,hi[1]),(t,lo[1])]])
    return solid(name,rows,m)

def height(r):
    return 7+.14*(100-r)

group('01 • Core and armor')
lathe('Pressure hull',(0,0,0),Z,[(-19,13),(-7,100),(-5,100),(-5,96),(5,96),(5,100),(7,100),(19,13)],iron,192)
for s in [-1,1]:
    for j,(r,t,num) in enumerate([(15,33,28),(33,52,34),(52,68,44),(68,84,54),(84,100,70)]):
        for i in range(num):
            a,b = (i-.5)*tau/num+.0016,(i+.5)*tau/num-.0016
            h = rand(.26,.68)
            levels = [(s*(height(r)+k),s*(height(t-.22)+k)) for k in [-.55,h]]
            sector('Radial plate',a,b,r,t-.22,*levels[::s],panel())
            if j>0:
                for _ in range(2):
                    u = rand(r+1,t-5)
                    c = rand(a+.021,b-.021)
                    w = rand(.4,1.5)/u
                    l = rand(1,4)
                    layers = [(s*(height(u)+k),s*(height(u+l)+k)) for k in [h-.12,h+.12]]
                    sector('Latch',c-w,c+w,u,u+l,*layers[::s],pick([iron,carbon,ash,ivory]),2)

group('02 • Equatorial machinery')
for i in range(152):
    a = i*tau/152
    if abs(a-pi)<.99:
        continue
    box(radial(a,96),3.8,3,rand(5,9),pick([iron,grey,carbon]),a)
    for j in range(3):
        box(radial(a,98,j*2.8-2.8),rand(1,3.7),rand(1,4),rand(.5,2.4),pick([iron,ash,carbon,grey]),a)
    if i%5==0:
        rod(radial(a,99,2.7),radial(a+.12,99,2.7),.42,ash)
for s in [-1,1]:
    for i in range(48):
        a = pi-1+i/24
        sector('Engine lip',a,a+.04,93,101,(s*6-1,s*6-1),(s*6+1,s*6+1),pick(alloy))
for i in range(64):
    a = pi-1+i/32
    sector('Ion drive',a,a+.03,96,99,(-4.9,-4.9),(4.9,4.9),blue,2)
    box(radial(a,99),.29,1,10,iron,a)

for s,label in [(1,'Starboard'),(-1,'Port')]:
    group('03 • '+label+' mandible')
    def wing(y):
        return 32+(y+150)*.52
    def wedge(y0,y1,u,v,z0,z1,m,name):
        rows = []
        for z in [z0,z1]:
            rows.append([(s*(13+k*(wing(y)-13)),y,z+(y+150)*.045*(1 if z>0 else -1)) for y,k in [(y0,u),(y0,v),(y1,v),(y1,u)]][::s])
        solid(name,rows,m,.13)
    wedge(-150,-52,.035,.96,-4,4,carbon,'Fork spar')
    for k in range(12):
        y = -150+k*8
        for side in [-1,1]:
            for u,v in [(0,.23),(.235,.74),(.745,1)]:
                wedge(y,y+7.78,u,v,*sorted([side*3.9,side*rand(5.7,6.25)]),panel(),'Mandible plating')
        for x,a in [(13.5,0),(wing(y+4)-.9,-s*.48)]:
            for j in range(4):
                box((s*x,y+1+j*2,rand(-1,1)),rand(1,3),1.7,rand(2,7),pick([iron,grey,ash]),a)
    for i in range(8):
        box((s*(14+i*2.3),-150,0),1.9,1.2,rand(3,8),pick([grey,carbon,iron]))
    for y,r in [(-127,6.1),(-97,8.4)]:
        x = s*(wing(y)+13)/2
        for side in [-1,1]:
            c = V((x,y,side*(6.6+(y+150)*.045)))
            d = Z*side
            rod(c-d,c+d*.25,r,black,48,'Maintenance well')
            rim(c,d,r+.6,1.1,1.15,grey)
            for j in range(11):
                q = c+radial(j*tau/11,r*.7)+d*.62
                box(q,1.6,2,.85,pick([iron,grey,carbon]),j*tau/11)
            for j in [-1,1]:
                rod(c-X*r+Y*j+d*.68,c+X*r+Y*j+d*.68,.35,iron)
    for j in range(3):
        rod((s*(16+j),-145,6.7),(s*(16+j),-84,9.5),.28,pick([iron,grey]))
    group('04 • '+label+' docking port')
    d = X*s
    lathe('Docking tunnel',(0,0,0),d,[(55,12),(89,11),(99,10),(103,8)],ash,32)
    for x,r in [(89,11),(98,10),(103,8)]:
        rim(d*x,d,r+.7,1.2,1,iron)
    rod(d*103,d*104,6.8,carbon,48)
    rim(d*104,d,5.6,1,1,grey)
    for i in range(12):
        a = i*tau/12
        q = d*104+Y*sin(a)*7+Z*cos(a)*7
        rod(q,q+d, .55,ash)
    for side in [-1,1]:
        for j in range(7):
            box((s*(31+j*9),0,side*(18-j*1.26)),8.85,23-j,2.6,pick(alloy),b=.22,name='Dock armor')

group('05 • Central passage')
for side in [-1,1]:
    for j in range(10):
        y = -104+j*9
        box((0,y,side*(9.6+j*1.26)),25,8.87,6,pick(alloy),slope=side*.14,name='Passage')
        for s in [-1,1]:
            box((s*9,y,side*(12.8+j*1.26)),2.5,8.8,1,grey,slope=side*.14)
    for i in [-1,1]:
        rod((i*3,-105,side*12.8),(i*3,-20,side*24.7),.48,iron)
box((0,-102,0),24,14,20,carbon,b=.6)
for j in range(9):
    box((j*2.5-10,-109,0),1.65,2,14,iron)

group('06 • Cockpit and access tube')
A,B,C = V((42,-21,9)),V((87,-42,8)),V((87,-73,8))
for start,end in [(A,B),(B,C)]:
    v = (end-start).normalized()
    rod(start-v*5,end+v*5,10.7,sand,56,'Crew tunnel')
    for j in range(6):
        q = start.lerp(end,j/6)
        rim(q,v,11,.55,.48,grey)
    for z in [-1,1]:
        rod(start+Z*10+X*z*2,end+Z*10+X*z*2,.44,ash)
lathe('Elbow',B,Z,[(-11,5),(-7,10),(0,11),(7,10),(11,5)],ash)
d = -Y
lathe('Flight deck',C,d,[(-5,11),(3,11),(18,7.6),(20,6.5)],glass,64)
for j,r in [(0,11.6),(3,11.4),(16,8.45),(19,7.55)]:
    rim(C+d*j,d,r,1.1,1.3,ivory)
for i in range(10):
    a = tau*i/10
    u = X*sin(a)+Z*cos(a)
    rod(C+d*3+u*11.13,C+d*18.8+u*7.67,.52,ivory)
    rod(C+d*20+u*6.8,C+d*20+u*2.9,.38,grey)
rim(C+d*20,d,3.35,.7,.7,ash)
for i in range(5):
    a = pi/2+i*pi/5
    rows = []
    for t,r in [(3,11.15),(16,8.3)]:
        rows.append([C+d*t+(X*sin(k)+Z*cos(k))*w for k,w in [(a,r-1),(a,r+.5),(a+.61,r+.5),(a+.61,r-1)]])
    solid('Cabin skirt',rows,pick(alloy))

group('07 • Heat exchangers')
for x,y in [(-23,43),(0,47),(23,43),(-25,65),(0,70),(25,65)]:
    z = height(sqrt(x*x+y*y))
    c = V((x,y,z))
    lathe('Cooling fan',c,Z,[(-3,11),(1,10.5),(2.4,9.8)],iron,48)
    rim(c+Z*2,Z,10,1,1.35,ash)
    rod(c+Z*2,c+Z*2.6,9,black,48)
    for i in range(26):
        a = i*tau/26
        rod(c+radial(a,1,2.7),c+radial(a+.26,8.9,2.7),.25,iron,8)
    for r in [2,5,8]:
        rim(c+Z*2.7,Z,r,.27,.27,carbon)
for i in range(-6,7):
    a = pi+i*.139
    for j in [-1,1]:
        rod(radial(a+j*.018,78,11.1),radial(a+j*.018,95,8.8),.46,iron)
    box(radial(a,94,8.55),10.8,11,1.5,pick(alloy),a,.21,slope=.14)
    box(radial(a,84,10.6),3,6,1.6,grey,a,.18)
    if abs(i)>3:
        for j in range(6):
            box(radial(a,56+j*3.2,height(56+j*3.2)+.8),6,2,1,carbon,a)

group('08 • Sensor array')
base = V((-53,-41,11))
lathe('Turntable',base,Z,[(-2,13),(3,12),(5,9)],grey)
rim(base+Z*4,Z,10,1,2,iron)
c = base+Z*17
d = V((.24,-.77,.59)).normalized()
u = d.cross(Z).normalized()
v = d.cross(u)
for s in [-1,1]:
    for t in [-1,1]:
        rod(base+X*s*5+Y*t*5+Z*4,c+X*s*4,1.55,ash)
lathe('Rectenna',c,d,[(-2,.2),(-1,6),(1,12),(4,17),(5,17),(2,12),(.1,6),(0,.2)],sand,80,False)
rim(c+d*4,d,17.2,.6,1.2,ivory)
rod(c,c+d*8,1.1,iron)
rod(c+d*7,c+d*9,2.2,grey)
for i in range(12):
    a = tau*i/12
    t = u*cos(a)+v*sin(a)
    rod(c+t*5-d,c+t*16+d*3.6,.45,iron)
    if i%4==0:
        rod(c+t*11+d*1.6,c+d*8,.24,ash)

for s in [-1,1]:
    group('09 • '+('Upper' if s>0 else 'Lower')+' turret')
    d = Z*s
    c = d*18
    lathe('Gun platform',c,d,[(-3,25),(2,24),(5,18),(6,12)],grey)
    for i in range(22):
        a = i*tau/22
        lv = [(s*(23+k),s*(20+k)) for k in [-1,.5]]
        sector('Platform shield',a,a+.275,14,24,*lv[::s],pick(alloy))
    rim(c+d*5,d,12,1.3,2,ivory)
    rod(c+d*5,c+d*6.5,10.7,carbon,48)
    for i in range(8):
        a = i*pi/4
        rod(c+d*6.6,c+d*6.6+radial(a,11),.4,ash)
    box(c+d*9,8,9,5,iron,b=.6,name='Quad mount')
    for x in [-2.5,2.5]:
        for z in [8,11]:
            p = c+X*x+d*z
            q = p-Y*20+d*3
            rod(p,q,.59,iron)
            rod(p,p.lerp(q,.45),1,grey)
            rod(q+Y*2,q,.82,carbon)
    for x in [-1,1]:
        for y in [-1,1]:
            a = atan2(x,-y)
            for j in range(3):
                p = radial(a+j*.025,36,s*17)
                q = radial(a+j*.025,62,s*13.6)
                rod(p,q,.38,pick([ash,iron]))
            for j in range(6):
                box(radial(a,39+j*4,s*(16.8-j*.56)),6,1.2,1.3,grey,a)
    if s<0:
        for x,y in [(-43,24),(43,24),(0,-57)]:
            box((x,y,-16),24,38,8,grey,b=2,name='Landing bay')
            for j in [-1,1]:
                box((x+j*5.6,y,-20),10.9,32,1.2,ash,b=.3)

group('09b • Open equipment bays')
for s in [-1,1]:
    for a,r in [(.56,51),(.9,71),(1.21,82),(1.97,64),(2.38,48)]:
        a *= s
        def local(x,y,h):
            return radial(a,r+y,height(r+y)+h)+radial(a+pi/2,x)
        box(local(0,0,.52),8,14,.65,carbon,a,slope=.14,name='Service recess')
        for k in [-1,1]:
            box(local(k*4,0,.86),.52,14,1,grey,a,slope=.14)
            rod(local(k*2,-7,1.38),local(k*2,7,1.38),.4,ash)
        for i in range(5):
            box(local(0,i*2.5-5,1.22),rand(2,5),1.85,rand(.4,1.6),pick([iron,grey,ash]),a)
        for j in range(2):
            angle = a+s*(.095+.017*j)
            rod(radial(angle,r-12,height(r-12)+.88),radial(angle,r+9,height(r+9)+.88),.37,iron)
    for i in range(6):
        y = -98+11*i
        z = 13.9+i*1.54
        box((s*6,y,z),3.6,7,.8,iron,slope=.14)
        for j in [-1,0,1]:
            box((s*6,y+j*1.8,z+.51+j*.25),3,.6,.56,grey)
    for i in range(6):
        x = s*(35+9*i)
        z = 19-i*1.26
        box((x,0,z),6,10,1.4,grey,b=.18)
        for k in [-1,1]:
            box((x,k*3,z+.72),4,.55,.32,carbon)
    for i in range(2):
        rod((s*(19+i*4),-150,2),(s*(19+i*4),-150.5,2),.58,lamp)
    for a in [1.18,1.84,2.03]:
        rod(radial(a*s,97,0),radial(a*s,100,0),.65,lamp)

group('00 • Flight control')
root = obj('Millennium Falcon',None)
bpy.context.view_layer.update()
for part in scene.objects:
    if part.type=='MESH':
        center = sum((V(corner) for corner in part.bound_box),V())/8
        part.data.transform(Matrix.Translation(-center))
        part.location = center
        part.parent = root
group('10 • Studio')
def camera(name,xyz,scale,target=(0,-20,0)):
    d = bpy.data.cameras.new(name)
    c = obj(name,d)
    c.location = Vector(xyz)
    c.rotation_euler = (pos(*target)-c.location).to_track_quat('-Z','Y').to_euler()
    d.type = 'ORTHO'
    d.ortho_scale = scale
    return c
scene.camera = camera('Three quarter',(17,-14,13),15.6,(0,-14,0))
camera('Plan',(0,-1.2,24),17,(0,-24,0)).rotation_euler = (0,0,pi/2)
camera('Rear',(13,19,10),16)
camera('Underside',(10,-13,-19),18)
camera('Head on',(0,-22,0),13)
for name,xyz,power,color,size in [
    ('Softbox',(-5,-6,10),2750,(1,.92,.81),7),
    ('Fill',(8,-3,4),1280,(.6,.76,1),6),
    ('Edge',(-3,9,4),2300,(.48,.75,1),5),
    ('Bounce',(2,-4,-7),1150,(.35,.56,1),5)]:
    d = bpy.data.lights.new(name,'AREA')
    d.energy,d.color,d.size = power,color,size
    o = obj(name,d)
    o.location = xyz
    o.rotation_euler = (-o.location).to_track_quat('-Z','Y').to_euler()
scene.world = bpy.data.worlds.new('Deep space')
scene.world.use_nodes = True
bg = next(n for n in scene.world.node_tree.nodes if n.type=='BACKGROUND')
bg.inputs[0].default_value = (.004,.009,.022,1)
scene.view_settings.exposure = -.55
scene.render.engine = 'CYCLES'
scene.cycles.device = 'GPU'
scene.cycles.samples = 24
scene.cycles.use_denoising = True
scene.render.resolution_x,scene.render.resolution_y = 2000,1400
scene.render.resolution_percentage = 100
scene.frame_end = 1
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            v = area.spaces.active
            v.overlay.show_overlays = False
            v.shading.color_type = 'MATERIAL'
            v.region_3d.view_rotation = scene.camera.rotation_euler.to_quaternion()
            v.region_3d.view_distance = 14
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
