"""Voyager. Construction coordinates follow the 740 px plan, bow at station 13."""
import bpy
from math import sin, cos, pi, radians, copysign, sqrt, atan
from mathutils import Vector
from pathlib import Path
import random

out = Path(__file__).resolve().parents[2]/'scenes/uss-voyager/uss-voyager-generated.blend'
if out.exists():
    raise FileExistsError(out)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
rng = random.Random(74656)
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
    return Vector((x,y-370,z))*.02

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

shell = paint('Pearl titanium',(.46,.54,.59))
plates = [paint('Alloy '+str(i),(.42+i*.025,.5+i*.025,.55+i*.025)) for i in range(5)]
steel = paint('Slate',(.19,.25,.3))
dark = paint('Recess',(.025,.044,.065))
ink = paint('Registry',(.006,.009,.015),.1)
gold = paint('Champagne',(.65,.37,.115))
brass = paint('Phaser bronze',(.33,.21,.135),.68)
red = paint('Vermilion',(.48,.012,.008))
hot = paint('Bussard',(.85,.004,.002),.2,1.45)
blue = paint('Warp plasma',(.018,.32,1),.2,3)
white = paint('Cabin',(.76,.93,1),.1,2.6)
amber = paint('Warm cabin',(1,.6,.21),.1,2)

def mesh(name,verts,faces,m,smooth=False,bevel=0):
    d = bpy.data.meshes.new(name)
    d.from_pydata([pos(*v) for v in verts],[],faces)
    d.materials.append(m)
    d.update()
    for p in d.polygons:
        p.use_smooth = smooth
    o = obj(name,d)
    if bevel:
        b = o.modifiers.new('Edge radius','BEVEL')
        b.width = bevel*.02
        b.segments = 3
        b.harden_normals = True
    return o

def strip(name,rows,m,closed=False,caps=False,smooth=True,bevel=0):
    n = len(rows[0])
    faces = []
    for i in range(len(rows)-1):
        for j in range(n if closed else n-1):
            a,b = i*n+j,i*n+(j+1)%n
            faces.append((a,b,b+n,a+n))
    if caps:
        faces.extend([tuple(reversed(range(n))),tuple(range((len(rows)-1)*n,len(rows)*n))])
    return mesh(name,sum(rows,[]),faces,m,smooth,bevel)

def box(name,x,y,z,w,l,h,m,r=0,angle=0,slope=0):
    def corner(u,v,t):
        a,b = u*w/2,v*l/2
        return x+a*cos(angle)-b*sin(angle), y+a*sin(angle)+b*cos(angle),z+t*h/2+b*slope
    return strip(name,[[corner(u,v,t) for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]] for t in [-1,1]],m,True,True,False,r)

def power(x,e):
    return copysign(abs(x)**e,x)

# Cross sections along the keel. Each station gives y, beam radius, bottom and top.
def loft(name,x,stations,m,e=.8,n=64):
    return strip(name,[[(x+w*power(cos(a*tau/n),e),y,(lo+hi)/2-(hi-lo)/2*power(sin(a*tau/n),e)) for a in range(n)] for y,w,lo,hi in stations],m,True,True)

def deck(name,x,y,w,l,levels,m,e=.8):
    return strip(name,[[(x+w*k*power(cos(a*tau/96),e),y+l*k*power(sin(a*tau/96),e),z) for a in range(96)] for z,k in levels],m,True,True)

group('01   Primary hull')
def point(a,r,z):
    return (135*sin(a)*(1-.23*cos(a))*r,254-241*r*cos(a),z)

def height(r):
    return 46-36*r**1.55

def ring(name,levels,m,start=0,end=tau,n=192,full=True):
    return strip(name,[[point(start+(end-start)*i/n,r,z) for i in range(n+int(not full))] for r,z in levels],m,full,full)

ring('Saucer • pressure hull',[(.06,-15),(.38,-14),(.7,-9),(.95,-3),(.996,0),(1,2),(1,8),(.998,9)]+[(r,height(r)) for r in [1-i/80 for i in range(80)]],steel)
ring('Deck six • window band',[(1.001,2),(1.001,8)],dark,full=False)
for z in [1,8]:
    ring('Rim armor',[(.997,z-1),(1.004,z),(1.004,z+1),(.998,z+2)],shell,full=False)
for i in range(144):
    a = tau*i/144
    ring('Rim plate',[(1.002,2),(1.002,8)],shell,a,a+.042,3,False)
    if i%4!=1:
        for j in range(3):
            b = a+.009+j*.009
            ring('Rim port',[(1.003,3.8),(1.003,6.2)],rng.choice([ink,ink,white,amber]),b,b+.006,2,False)

group('02   Radial plating and escape pods')
def patch(name,a,b,r,t,m,lift=.24,n=6):
    ring(name,[(u,height(u)+lift) for u in [t,(t+r)/2,r]],m,a,b,n,False)

for k,(lo,hi,count) in enumerate(zip([.02,.34,.49,.63,.74,.83,.92],[.34,.49,.63,.74,.83,.92,.996],[24,32,40,48,56,64,72])):
    for i in range(count):
        a,b = (i-.5)*tau/count,(i+.5)*tau/count
        patch('Aztec panel',a+.001,b-.001,lo+.001,hi-.001,rng.choice(plates),.29,12)
        c = (a+b)/2
        if abs(sin(c))<.21 or k==0:
            continue
        if k in (2,4,6) and i%3:
            for j in range(3):
                d = c+(j-1)*.014
                patch('Observation slit',d-.004,d+.004,lo+.026,lo+.052,rng.choice([ink,ink,dark,white]),.55,2)
        if k==5 and i%3==0 or k==3 and i%7==0:
            for size,m,h in [(.033,steel,.62),(.027,gold,.84),(.019,plates[4],1.03)]:
                u = (lo+hi)/2
                patch('Lifeboat hatch',c-size,c+size,u-size*.74,u+size*.74,m,h,5)
        if k in (1,3,5) and i%4!=0:
            patch('Deck joint',a+.006,b-.006,hi-.014,hi-.008,dark,.52,8)
for s in [-1,1]:
    for w,m,h in [(.029,steel,.6),(.019,brass,1.1),(.005,gold,1.3)]:
        patch('Phaser strip',min(s*.28,s*1.99),max(s*.28,s*1.99),.64-w,.64+w,m,h,120)
    for a in [.28,1.99]:
        x,y,z = point(a*s,.64,height(.64))
        deck('Emitter',x,y,3.6,3.6,[(z-2,1),(z+1,1),(z+1.5,.7)],brass)

group('03   Bow sensors and identification')
for y,w,l,m in [(57,9,30,gold),(119,10,74,dark)]:
    for i in range(20):
        v = y-l/2+l*(i+.5)/20
        t = (v-y)*2/l
        r = (254-v)/241
        box('Sensor grille',0,v,height(r)+.36,w*2*sqrt(1-t*t),l/20*.94,1,m if i%3 else steel,.15,slope=.23*r**.55)
for title,y,size,m,dy in [('NCC-74656',177,16,red,1),('NCC-74656',177,16,ink,0),('U.S.S.  V O Y A G E R',189,5.4,ink,0)]:
    d = bpy.data.curves.new(title,'FONT')
    d.body = title
    d.align_x = d.align_y = 'CENTER'
    d.size = size*.02
    d.extrude = .001
    d.materials.append(m)
    o = obj(title,d)
    o.location = pos(0,y-dy,height((254-y)/241)+1.35-dy*.23)
    o.rotation_euler.x = .13
    o.scale.x = .83
    # Conform the lettering to the compound curvature of the foredeck.
    import bmesh
    bpy.context.view_layer.update()
    bm = bmesh.new()
    bm.from_mesh(o.to_mesh())
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=4,use_grid_fill=True)
    for v in bm.verts:
        x,v_y,z = (o.matrix_world @ v.co)/.02
        f = (-116-v_y)/241
        r = sqrt(f*f+(x/135)**2)
        for _ in range(5):
            r = sqrt(f*f+(x/135/(1-.23*f/r))**2)
        v.co = Vector((x,v_y,height(r)+.53-dy*.09+v.co.z/.02))*.02
    data = bpy.data.meshes.new(title)
    bm.to_mesh(data)
    bm.free()
    data.materials.append(m)
    obj(title+' • inlay',data)
    bpy.data.objects.remove(o,do_unlink=True)

group('04   Bridge and command decks')
deck('Command island',0,314,44,100,[(22,1),(36,1),(44,.94),(48,.87)],shell,.65)
deck('Upper platform',0,306,30,60,[(47,1),(50,.95),(51,.86)],steel)
deck('Briefing rooms',0,307,28,58,[(50,1),(54,.93),(55,.8)],plates[4])
deck('Bridge glass',0,299,19,21,[(54,1),(61,.93)],dark)
deck('Bridge crown',0,299,19,21,[(60,1),(62,.94),(65,.6),(65,.4)],shell)
deck('Dome',0,299,8,9,[(65,1),(68,.78),(69,.3)],steel)
for i in range(30):
    a = tau*i/30
    box('Bridge mullion',18.5*sin(a),299-20.4*cos(a),58,1.3,3,6,shell,.25,a)
for s in [-1,1]:
    box('Side module',s*20,301,55,12,21,9,shell,3)
    box('Running light',s*20,291,56,7,2,2,white,.6)
    for i in range(4):
        box('Hatch',s*32,276+i*13,48,7,9,1.7,gold,.6)
    for i in range(10):
        box('Officers quarters',s*22,320+i*3.6,51,3,1.7,1.6,dark,.35)
    box('Impulse exhaust',s*88,420,14,14,57,14,steel,4,s*.65)
    box('Impulse core',s*88,420,21,6,45,1.6,hot,.7,s*.65)
box('Aft console',0,335,55,19,35,4,brass,2)
for i in range(6):
    box('Louvre',0,324+i*4.5,57,16,2,1,dark,.3)

group('05   Engineering hull')
loft('Stardrive',0,[(235,16,-24,6),(240,38,-41,12),(275,54,-55,22),(320,62,-62,32),(380,67,-64,37),(435,65,-61,32),(480,57,-57,26),(530,51,-50,22),(610,47,-39,19),(665,42,-26,18),(706,34,-14,15),(722,26,-8,11),(727,17,-4,6)],shell)
loft('Dorsal spine',0,[(331,48,11,45),(390,56,7,43),(443,51,6,34),(500,41,3,29),(590,32,3,24),(665,25,3,21),(702,21,3,17)],plates[2],.58)
for i in range(27):
    y = 382+i*10
    z = 43-(min(y,443)-390)*.165-max(0,y-443)*.062
    box('Service trunk',0,y,z,30 if i<10 else 13,10,3,steel if i%4 else dark,.65,slope=-.08)
    for s in [-1,1]:
        box('Conduit',s*2,y,z+1.6,1.2,10,.7,red,.15,slope=-.08)
        if i%3==0:
            box('Access hatch',s*10,y,z-1,5,6,3,gold,.25)
box('Shuttle bay',0,691,16,45,43,9,steel,4)
for i in range(7):
    box('Hangar shutter',0,676+i*5,20.5,37,4,1,dark,.25)
for s in [-1,1]:
    box('Landing guide',s*13,693,21,2,28,1,gold)
    for i in range(23):
        y = 453+10*i
        x = 61-(min(y,518)-453)*.145-max(0,y-518)*.055
        box('Lower deck',s*x,y,-13,3,5,2.5,rng.choice([dark,dark,white]),.55)
deck('Ventral shield',0,350,40,86,[(-67,.61),(-64,.92),(-58,1),(-48,1)],steel)
deck('Lower array',0,348,21,31,[(-69,.76),(-67,1)],dark)

group('06   Navigational deflector')
def dish(a,k,y):
    return 46*k*cos(a)*(1+.24*sin(a)),y,-37+20*k*sin(a)
def band(name,profile,m):
    strip(name,[[dish(i*tau/128,k,y) for i in range(128)] for k,y in profile],m,True)
band('Deflector housing',[(1.21,300),(1.15,242),(1.02,224),(.95,222),(.89,224)],steel)
band('Reflector',[(.91,223),(.74,226),(.65,224),(.6,225),(.01,232)],dark)
band('Inner dish',[(.58,224),(.45,226),(.1,231)],brass)
for i in range(92):
    a = tau*i/92
    strip('Radial coil',[[dish(a+d,k,y) for d in [0,.041]] for k,y in [(.87,222),(.7,224)]],blue)
for k in [.44,.55,.94]:
    band('Concentric trim',[(k,223),(k-.02,223)],gold)

for s,side in [(-1,'Port'),(1,'Starboard')]:
    group('07   '+side+' • variable geometry pylon')
    for a,b,z in [(33,71,-12),(75,122,-12)]:
        rows=[]
        for x in [a,b]:
            y = 554+max(0,x-75)*.47
            end = 688-max(0,x-40)*.37
            rows.append([(s*x,v,z+h) for v,h in [(y,-6),(end,-6),(end,5),(y,5)]])
        if s<0: rows.reverse()
        strip('Wing',rows,shell,True,True,False,3)
        for j in range(3):
            box('Inset',s*(a+b)/2,584+(b-71)*.29+j*26,-7,b-a-10,21,2,steel,.7)
    loft('Hinge',s*73,[(550,5,-17,-4),(556,8,-20,0),(676,8,-20,0),(681,4,-17,-4)],plates[4])
    box('Impulse housing',s*91,628,-5,18,77,14,shell,4)
    box('Impulse vent',s*91,632,2,9,45,2,dark,1)
    for i in range(6):
        box('Vent fin',s*91,615+i*6,3,10,2,2,steel,.35)
    group('08   '+side+' • warp nacelle')
    x = 123*s
    loft('Motor casing',x,[(504,5,-20,-12),(509,10,-23,-11),(516,12,-24,-9),(540,15,-27,5),(555,18,-29,8),(665,20,-30,9),(686,19,-28,8),(696,13,-23,3),(699,5,-17,-4)],shell,.7)
    loft('Bussard collector',x,[(498,3,-15,-7),(501,10,-20,-3),(510,13.6,-21,0),(528,15,-20,1),(536,14,-20,0)],hot,.7)
    loft('Upper cowling',x,[(499,4,-9,-6),(514,10,-7,3),(549,14,-5,8),(675,16,2,10),(690,10,0,7)],plates[3])
    for t in [-1,1]:
        box('Field grille',x+t*17,614,-10,5,142,19,dark,2.4)
        for i in range(4):
            box('Warp coil',x+t*19.4,614,-16+i*4,1.5,133,2.7,blue,.7)
        box('Pinstripe',x+t*1.6,612,9,1.1,126,.65,red,.2,slope=.016)
    box('Aft emitter',x,697,-10,20,4,13,dark,2)
    box('Aft light',x,699,-10,16,2,5,blue,.8)

group('00   Ship control')
root = obj('USS Voyager   •   NCC-74656',None)
for part in scene.objects:
    if part.type=='MESH':
        part.parent = root
group('09   Studio')
def camera(name,xyz,scale,target=(0,370,0)):
    d = bpy.data.cameras.new(name)
    c = obj(name,d)
    c.location = Vector(xyz)
    c.rotation_euler = (pos(*target)-c.location).to_track_quat('-Z','Y').to_euler()
    d.type = 'ORTHO'
    d.ortho_scale = scale
    return c
scene.camera = camera('Three quarter',(16,-14,10),14.6,(0,379,0))
camera('Plan',(0,0,24),16).rotation_euler.z = pi/2
camera('Head on',(0,-22,0),7)
for name,xyz,power,color,size in [
    ('Softbox',(-5,-6,10),2050,(1,.92,.81),7),
    ('Fill',(8,-3,4),930,(.6,.76,1),6),
    ('Edge',(-3,9,4),2300,(.48,.75,1),5),
    ('Bounce',(2,-4,-7),470,(.35,.56,1),5)]:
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
scene.cycles.samples = 18
scene.cycles.use_denoising = True
scene.render.resolution_x,scene.render.resolution_y = 1920,1200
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
