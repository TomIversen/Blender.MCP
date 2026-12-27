"""Refit at orbital berth 07. Bow faces negative Y."""
import bpy
from math import sin, cos, pi, radians
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
from pathlib import Path
import random

out = Path(__file__).resolve().parents[2]/'scenes/enterprise-drydock/enterprise-drydock-generated.blend'
if out.exists():
    raise FileExistsError(out)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
rng = random.Random(1701)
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


pearl = paint('Porcelain',(.65,.69,.73))
tiles = [paint('Aztec '+str(i),(v*.95,v,v*1.05),.28+i*.04) for i,v in enumerate([.43,.49,.55,.59,.63,.67,.71])]
steel = paint('Blue steel',(.21,.28,.34))
navy = paint('Dock graphite',(.066,.094,.143))
dark = paint('Carbon',(.009,.015,.024))
next(n for n in dark.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Specular IOR Level'].default_value = .09
copper = paint('Burnished brass',(.53,.25,.085),.65)
orange = paint('Safety yellow',(.95,.43,.04))
red = paint('Pennant',(.45,.019,.015))
ice = paint('Cold tubes',(.47,.83,1),.1,5)
warm = paint('Work lamps',(1,.63,.26),.1,6)
blue = paint('Warp coils',(.045,.33,1),.15,3.4)
ruby = paint('Port light',(1,.012,.004),.1,6)
green = paint('Starboard light',(.01,1,.41),.1,5)
glass = paint('Polarized',(.011,.042,.085),.6)
O = V((0,0,0))

# Consolidate repeated panel and truss pieces, retaining separate material slots.
def combine(name):
    parts = [o for o in collection.objects if o.type=='MESH' and not o.modifiers]
    verts,faces,ids,mats = [],[],[],[]
    for part in parts:
        data = part.data
        mat = data.materials[0]
        if mat not in mats:
            mats.append(mat)
        off = len(verts)
        verts.extend(v.co[:] for v in data.vertices)
        faces.extend(tuple(i+off for i in p.vertices) for p in data.polygons)
        ids.extend([mats.index(mat)]*len(data.polygons))
    bpy.data.batch_remove(ids=parts+[p.data for p in parts])
    d = bpy.data.meshes.new(name)
    d.from_pydata(verts,[],faces)
    for m in mats:
        d.materials.append(m)
    d.polygons.foreach_set('material_index',ids)
    d.update()
    return obj(name,d)

def letters(text,c,size,m,rot=(0,0,0)):
    data = bpy.data.curves.new(text,'FONT')
    data.body = text
    data.align_x = data.align_y = 'CENTER'
    data.size = size*.05
    data.extrude = .00065
    data.materials.append(m)
    o = obj(text,data)
    o.location = pos(*c)
    o.rotation_euler = rot
    return o

def paint_registry(plating):
    """Cut projected type into the top faces so the paint has zero thickness."""
    glyphs = []
    for text, radius, size in [('NCC-1701',49,9.4),('U.S.S. ENTERPRISE',39,2.6)]:
        for i,ch in enumerate(text):
            if ch == ' ':
                continue
            a = (i-(len(text)-1)/2)*size*.735/radius
            glyph = letters(ch,radial(a,radius),size,dark,(.073,0,a))
            glyph.data.extrude = 0
            glyphs.append(glyph)
    bpy.context.view_layer.update()

    def bounds(points):
        xs,ys = zip(*points)
        return min(xs),min(ys),max(xs),max(ys)

    outlines = []
    for glyph in glyphs:
        ink = glyph.to_mesh()
        points = [(glyph.matrix_world @ v.co).xy for v in ink.vertices]
        outlines.append((bounds(points),points,[list(p.vertices) for p in ink.polygons]))
        glyph.to_mesh_clear()
    bpy.data.batch_remove(ids=glyphs+[g.data for g in glyphs])

    mesh = plating.data
    verts = [v.co.copy() for v in mesh.vertices]
    faces,materials = [],[]
    paint_index = len(mesh.materials)
    mesh.materials.append(dark)
    for face in mesh.polygons:
        ids = list(face.vertices)
        corners = [verts[i].xy for i in ids]
        xmin,ymin,xmax,ymax = bounds(corners)
        shapes = [list(range(len(ids)))]
        if face.normal.z > .98:
            for (x0,y0,x1,y1),points,tris in outlines:
                if x1 < xmin or x0 > xmax or y1 < ymin or y0 > ymax:
                    continue
                offset = len(corners)
                shapes.extend([[i+offset for i in tri] for tri in tris])
                corners.extend(points)
        if len(shapes)==1:
            faces.append(ids)
            materials.append(face.material_index)
            continue
        # Keep only triangles inside this panel. Overlap with any glyph is ink.
        xy,_,tris,original,_,sources = delaunay_2d_cdt(corners,[],shapes,0,1e-7)
        origin,normal = verts[ids[0]],face.normal
        remap = {}
        for tri,owners in zip(tris,sources):
            if 0 not in owners:
                continue
            for j in tri:
                if j in remap:
                    continue
                old = next((k for k in original[j] if k<len(ids)),None)
                if old is not None:
                    remap[j] = ids[old]
                else:
                    # Lift each cut back onto this panel's own plane.
                    z = origin.z - (xy[j]-origin.xy).dot(normal.xy)/normal.z
                    remap[j] = len(verts)
                    verts.append(Vector((*xy[j],z)))
            faces.append(tuple(remap[j] for j in tri))
            materials.append(paint_index if len(owners)>1 else face.material_index)
    if paint_index not in materials:
        raise RuntimeError('Registry did not intersect the dorsal plating')
    mesh.clear_geometry()
    mesh.from_pydata(verts,[],faces)
    mesh.polygons.foreach_set('material_index',materials)
    mesh.update()

group('01   Primary hull')
lathe('Deck structure',O,Z,[(-10,9),(-7,25),(-3,66),(-2.5,70),(2.5,70),(3,66),(6,25),(9,15)],steel,224)
for s in [-1,1]:
    group('02   '+('Dorsal' if s>0 else 'Ventral')+' mosaic')
    def h(r):
        return (3+(66-r)*(3 if s>0 else 4)/41) if r>=25 else ((6 if s>0 else 7)+(25-r)*(.3 if s>0 else .1875))
    def patch(a,b,r,t,m,depth=.24,n=4):
        z = [(s*(h(r)+v),s*(h(t)+v)) for v in [-.28,depth]]
        sector('Plating',a,b,r,t,*z[::s],m,n)
    for j,(r,t,count) in enumerate([(15,25,44),(25,34,60),(34,43,72),(43,52,84),(52,60,100),(60,66,112)]):
        for i in range(count):
            a,b = (i-.5)*tau/count+.0007,(i+.5)*tau/count-.0007
            patch(a,b,r,t-.09,pick(tiles[1:]))
            mid = (a+b)/2
            patch(a,mid,r+.25,t-3,pick(tiles),.29,3)
            patch(mid,b,t-3,t-.2,pick(tiles),.29,3)
            if i%3==0 and j in [1,3,5] and abs(sin(mid))>.35:
                for k in [-1,0,1]:
                    u = mid+k*.012
                    patch(u-.003,u+.003,r+1,r+1.85,pick([dark,dark,warm]),.33,1)
    for r in [26,43,59]:
        patch(0,tau,r,r+.22,steel,.34,320)
    for i in range(16):
        a = i*tau/16
        patch(a-.012,a+.012,61,65,red,.38)
    plating = combine('Pearlescent hull plating')
    if s>0:
        paint_registry(plating)
    lathe('Rim bevel',O,Z*s,[(2.3,70.2),(2.85,70),(3.3,66)],pearl,224,False)

group('03   Observation deck')
for i in range(144):
    a = i*tau/144
    sector('Edge',a,a+.043,69.8,70.14,(-2.37,-2.37),(2.37,2.37),pick(tiles),2)
    for j in [-1,0,1]:
        u = a+.021+j*.011
        for z in [-.92,.87]:
            sector('Cabin',u-.003,u+.003,70,70.21,(z-.35,)*2,(z+.35,)*2,pick([dark,dark,ice,warm,navy]),1)
combine('Two decks of viewports')
for s in [-1,1]:
    rod((s*69,0,2),(s*69,0,3.5),.82,green if s==1 else ruby)
    box((s*15,62,.2),25,10,6.4,navy,b=1)
    for j in range(7):
        box((s*(5+j*3),67,.3),2.4,1.5,3,ruby,b=.24)

group('04   Bridge and registry')
for s in [-1,1]:
    lathe('Command platform' if s>0 else 'Lower sensor array',O,Z*s,[(8,16),(10,14),(11,11),(11.5,8),(13,7.4),(13.4,6)],pearl,96)
    rim(Z*s*10.8,Z*s,10.8,.8,.55,steel)
    rim(Z*s*12,Z*s,7.8,.5,.8,navy)
    lathe('Dome',O,Z*s,[(13.4,5.5),(14.6,4),(15.2,2)],ice if s<0 else steel)
    for j in range(40):
        a = j*tau/40
        box(radial(a,7.8,s*12.4),.67,.32,.53,pick([warm,ice,navy]),a)
box((0,12,10),8,15,4,pearl,b=1.6)
for s in [-1,1]:
    for y in [-26,24]:
        rod((s*23,y,5),(s*23,y,6.2),1.65,copper,32)

group('05   Engineering and dorsal')
K = V((0,0,-39))
lathe('Stardrive',K,Y,[(29,12),(35,16),(48,18),(68,18),(100,15),(127,12),(153,10),(166,8)],pearl,96)
for y,r in [(36,16.5),(49,18),(67,18),(99,15.3),(128,12.2),(152,10.2)]:
    rim(K+Y*y,Y,r+.16,.7,.57,steel)
lathe('Dish surround',K,Y,[(27,12),(30,14),(34,15.6)],steel,96)
lathe('Main deflector',K,Y,[(25,2),(26,7),(27,11.5)],blue,96)
for i in range(5):
    rim(K+Y*(24.6+i*.39),Y,2+i*2,.32,.65,copper)
for s in [-1,1]:
    for j in range(26):
        y = 40+j*3.9
        x = min(18,16+(y-35)*.16,18-(y-68)*.103)
        box((s*x,y,-39),1,1.9,.98,pick([warm,ice,navy]))
solid('Neck',[[(-w,a,z),(w,a,z),(w,b,z),(-w,b,z)] for z,w,a,b in [(-31,6,44,86),(-17,5,39,77),(-4,4,30,60)]],pearl,.7)
box((0,49,-20),13,28,6,steel,b=2)
for s in [-1,1]:
    rod((s*3,34,-20),(s*3,36,-20),1.4,ruby)
    for i in range(5):
        box((s*5,55+i*3,-14),1,1.5,.88,ice)
box((0,153,-36),15,28,14,steel,b=3)
box((0,167,-36),12,1,9,navy,b=.45)

for s,side in [(-1,'Port'),(1,'Starboard')]:
    group('06   '+side+' warp assembly')
    solid('Swept support',[[ (s*x,y,z) for x,y in [(u-2,v),(u+2,v),(u+2,v+l),(u-2,v+l)]][::s] for u,v,l,z in [(9,78,37,-39),(32,97,28,-15),(56,110,25,18)]],pearl,.6)
    rod((s*14,83,-34),(s*54,110,14),1.1,steel)
    x = 56*s
    box((x,142,19),16,180,18,pearl,b=5,name='Warp nacelle')
    box((x,141,27),12,157,4,steel,b=1.9)
    box((x,57,19),16.6,17,17.7,steel,b=3)
    box((x,48,20),13,2,10,dark,b=.88)
    for j in range(6):
        box((x,46.95,16+j*1.55),11,.4,.66,copper,b=.14)
    box((x,54,27.5),11,16,4,pearl,b=1.6)
    box((x,48,27.5),8,4,1.9,ice,b=.7)
    for k in [-1,1]:
        box((x+k*7.93,145,19),.7,150,9,navy,b=.3)
        for j in range(3):
            box((x+k*8.32,145,17+j*2),.4,146,1.14,blue if k==-s else steel)
        for j in range(12):
            box((x+k*8.5,81+j*12,19),.42,.55,8,dark)
        box((x+k*6,140,26),1.5,139,1.3,red)
    box((x,231,22),14,7,14,navy,b=2.4)
    box((x,235,23),10,1,6,blue,b=.42)
    letters('NCC-1701',(x,110,29),2.4,pearl,(0,0,pi/2))

group('00   Ship control')
ship = obj('USS Enterprise • NCC-1701',None)
for o in scene.objects:
    if o!=ship:
        o.parent = ship

group('07   Orbital dock • bay 07')
for s in [-1,1]:
    for z in [-62,-15,34,65]:
        for dx in [0,5]:
            rod((s*(91+dx),-76,z),(s*(91+dx),237,z),1.5,navy,8)
        for i in range(31):
            y = -75+i*10
            rod((s*91,y,z),(s*96,y+10,z),.61,steel,6)
            if i%3==0:
                box((s*90,y,z),1,6,.8,warm)
    for i in range(9):
        y = -64+i*36
        for k in [-1,1]:
            rod((s*94,y+4*k,-66),(s*94,y+4*k,68),1.6,steel,8)
            rod((s*94,y+4*k,33),(s*65,y+4*k,65),1.5,navy,8)
            rod((s*94,y+4*k,-28),(s*62,y+4*k,-65),1.5,navy,8)
        for j in range(15):
            z = -65+j*9
            k = (-1)**j
            rod((s*94,y+4*k,z),(s*94,y-4*k,z+9),.8,navy,6)
        for z in [-35,9,44]:
            box((s*87,y,z),11,14,9,navy)
            box((s*81,y,z),2,10,7,steel)
            for j in [-1,0,1]:
                box((s*79.9,y+j*3,z),.5,2.25,5.8,ice if z!=9 else warm)
            box((s*86,y-7.2,z),8,.6,2,orange)
            box((s*86,y-7.6,z),4,.4,.54,warm)
        for z in [-65,65]:
            for k in [-1,1]:
                rod((0,y+k*4,z),(s*95,y+k*4,z),1.5,steel,8)
            for j in range(10):
                x = j*9*s
                rod((x,y-4,z),(x+9*s,y+4,z),.74,navy,6)
                if j%3==1:
                    box((x,y,z),7,7,5,navy)
                    box((x,y,z-2.7*(1 if z>0 else -1)),5,5,.7,warm)
                    box((x,y-3.55,z),5,.4,.71,ice)
        for z in [-4,20]:
            rod((s*94,y,z),(s*94,y+36,z+14),.5,steel,6)
            rod((s*94,y,z+14),(s*94,y+36,z),.5,steel,6)
combine('Trusses and work lamps')
for s in [-1,1]:
    for i in range(5):
        y = -63+i*72
        box((s*90,y,-13),17,15,13,navy,b=1)
        letters('07',(s*90,y-7.6,-13),8,orange,(pi/2,0,0))
        for j in range(4):
            box((s*(86+j*2.6),y-7.63,-17),1.4,.38,.6,warm)

group('08   Star field')
stars = [paint('Starlight '+str(i),rgb,0,2.5) for i,rgb in enumerate([(.44,.68,1),(.95,.87,.76),(.65,.73,.9)])]
for i in range(4200):
    q = V((rand(-1,1),rand(.05,1),rand(-1,1))).normalized()*720
    w = .4+1.1*rng.random()**5
    box(q,w,w,w,pick(stars))
combine('Stars')

def light(name,kind,c,target,power,color,size):
    data = bpy.data.lights.new(name,kind)
    data.energy = power
    data.color = color
    if kind=='AREA':
        data.shape = 'DISK'
        data.size = size*.05
    elif kind=='SPOT':
        data.spot_size = radians(size)
        data.spot_blend = .55
        data.shadow_soft_size = .035
    else:
        data.shadow_soft_size = size*.05
    o = obj(name,data)
    o.location = pos(*c)
    o.rotation_euler = (V(target)-V(c)).to_track_quat('-Z','Y').to_euler()
    return o

group('09   Dock lighting')
light('Soft overhead','AREA',(-36,-38,54),O,320,(.74,.87,1),68)
light('Grazing light','AREA',(77,-54,20),O,270,(1,.69,.43),36)
light('Underside','AREA',(-48,-37,-54),O,65,(.34,.56,1),42)
light('Engineering','AREA',(55,28,-49),(0,50,-33),155,(.49,.75,1),32)
light('Bow','AREA',(0,-105,15),O,195,(.83,.94,1),32)
for s in [-1,1]:
    light('Rim light','AREA',(s*75,72,53),(0,52,0),660,(.43,.66,1),40)
    light('Stern','AREA',(s*74,172,4),(0,120,-10),380,(1,.55,.27),42)

group('10   Inspection pod')
pod = obj('Workbee • pilot control',None)
box(O,5,7.5,3.8,orange,b=.72,name='Cabin')
box((0,1,1.6),4.6,5.3,3.7,glass,b=1,name='Canopy')
box((0,.36,3.41),4.1,4.2,.55,orange,b=.23)
box((0,-3.6,.35),4.7,1.4,3.5,navy,b=.38)
box((0,-4.32,.59),3.8,.16,1.76,glass,b=.06)
for s in [-1,1]:
    box((s*2.5,-.8,-.44),1.38,6.7,2.86,orange,b=.46)
    rod((s*2.5,-4.4,-.5),(s*2.5,-3.8,-.5),.68,navy,24)
    rod((s*2.5,-4.48,-.5),(s*2.5,-4.4,-.5),.44,ice,24)
    box((s*2.9,1,.51),.7,2,.33,navy)
    box((s*2.97,2,.92),.54,.7,.4,ruby if s<0 else green)
    for j in range(3):
        box((s*2.25,j*1.6-.8,2),.22,.25,2.4,orange)
    for j in range(4):
        box((s*3.19,j*.64-3,-.48),.12,.36,1.45,navy)
    rod((s*1.65,-3.2,1),(s*1.65,-3.2,3.6),.16,steel)
    rod((s*1.65,-3.2,3.6),(s*1.65,-3.2,4),.21,warm)
box((0,-4.4,-.78),2.4,.18,.26,warm)
box((0,0,-1.91),3.7,5.6,.44,navy,b=.18)
for j in range(6):
    box((0,-1.9+j*.72,-2.14),2.9,.36,.21,steel,b=.07)
for s in [-1,1]:
    rod((s*2,-2.8,-1.9),(s*2,3,-1.9),.18,steel)
    box((s*3.19,0,-.48),.14,1.85,1.09,steel,b=.05)
    box((s*3.27,0,-.48),.067,1.3,.6,navy)
    box((s*2.47,-3.4,-1.86),.47,.42,.17,warm)
letters('07',(0,-4.44,.53),1.77,pearl,(pi/2,0,0))
rod((0,0,3.4),(0,0,4.3),.86,navy,24)
rod((0,0,4.3),(0,0,4.48),.68,ice,24)
beam = light('Scanning beam','SPOT',(0,0,4.6),(0,0,20),280,(1,.88,.64),54)
light('Pod fill','POINT',(-5,-6,5),O,5,(1,.67,.33),2)
for o in collection.objects:
    if o!=pod:
        o.parent = pod

group('11   Tracking camera')
cam = obj('Inspection run',bpy.data.cameras.new('Inspection optics'))
cam.data.clip_start = .025
cam.data.clip_end = 100
scene.camera = cam
scene.frame_start,scene.frame_end = 1,288
scene.render.fps = 24
def ease(t):
    t = max(0,min(1,t))
    return t*t*(3-2*t)
for f in range(1,289):
    t = (f-1)/287
    k = ease((t-.035)/.38)
    p = V((-23+62*t,-72+66*t,-10-17*ease(t*1.9)))
    pod.location = pos(*p)
    pod.rotation_euler.z = -.52-.18*sin(t*pi)
    for prop in ['location','rotation_euler']:
        pod.keyframe_insert(prop,frame=f)
    beam.rotation_euler = V((.48*sin(t*4*pi),.24,1)).to_track_quat('-Z','Y').to_euler()
    beam.keyframe_insert('rotation_euler',frame=f)
    eye = V((15,-154+39*t,31-77*t)).lerp(p+V((-25+32*t,-37,-17)),k)
    target = V((0,-12,-3)).lerp(p+V((1,3,8)),k)
    cam.location = pos(*eye)
    cam.rotation_euler = (target-eye).to_track_quat('-Z','Y').to_euler()
    cam.data.lens = 31-2*k
    cam.data.keyframe_insert('lens',frame=f)
    for prop in ['location','rotation_euler']:
        cam.keyframe_insert(prop,frame=f)

scene.frame_set(1)
scene.world = bpy.data.worlds.new('Orbit')
scene.world.use_nodes = True
next(n for n in scene.world.node_tree.nodes if n.type=='BACKGROUND').inputs[0].default_value = (.001,.003,.009,1)
scene.render.engine = 'CYCLES'
scene.cycles.device = 'GPU'
scene.cycles.samples = 28
scene.cycles.max_bounces = 2
scene.cycles.use_denoising = True
scene.render.use_persistent_data = True
scene.render.resolution_x,scene.render.resolution_y = 1920,1080
scene.render.resolution_percentage = 100
scene.view_settings.exposure = -.6
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            v = area.spaces.active
            v.overlay.show_overlays = False
            v.shading.color_type = 'MATERIAL'
            v.region_3d.view_perspective = 'CAMERA'
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
