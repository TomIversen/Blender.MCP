"""After rain. Run with Blender 5.2 in factory startup."""
import bpy as B
import bmesh, os, random, sys
from math import sin, cos, pi, atan2, radians, exp
from mathutils import Vector as V, Matrix
from pathlib import Path
from random import uniform as U, choice as pick

random.seed(94)
B.ops.wm.read_factory_settings(use_empty=True)
D=B.data
S=B.context.scene
S.name="After rain"
R=S.render
R.engine='CYCLES'
S.cycles.device='GPU'
R.resolution_x,R.resolution_y,R.fps=1920,1080,24
S.frame_end=432
S.cycles.samples=3
S.cycles.max_bounces=0
S.cycles.use_denoising=True
try:
    S.cycles.denoiser='OPTIX'
except TypeError:
    # The CPU-only Docker build service exposes no OptiX device.
    S.cycles.denoiser='OPENIMAGEDENOISE'
R.use_persistent_data=True
S.view_settings.view_transform='AgX'
S.view_settings.look='AgX - Medium High Contrast'
S.world=D.worlds.new('Pearl sky')
S.world.color=(1.23,1.65,1.57)
def group(n):
    global col
    col=D.collections.new(n)
    S.collection.children.link(col)
def obj(n,data=None):
    o=D.objects.new(n,data)
    col.objects.link(o)
    return o
def key(o,f,**props):
    for k,v in props.items():
        setattr(o,k,v)
        o.keyframe_insert(data_path=k,frame=f)
def color(h):
    return tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
def mat(n,h,scale=0,glow=False):
    m=D.materials.new(n)
    m.diffuse_color=color(h)
    m.use_nodes=True
    t=m.node_tree
    t.nodes.clear()
    def node(kind,x,y,*args):
        q=t.nodes.new('ShaderNode'+kind)
        q.location=x,y
        for i,a in enumerate(args):
            if a is None: continue
            if isinstance(a,B.types.NodeSocket): t.links.new(a,q.inputs[i])
            else: q.inputs[i].default_value=a
        return q.outputs[0] if q.outputs else None
    def math(op,x,y,a,b):
        out=node('Math',x,y,a,b)
        out.node.operation=op
        return out
    pos=node('NewGeometry',-1150,480)
    base=color(h)
    if scale:
        coords=pos
        if n=='Cascade':
            flow=node('VectorMath',-1340,830,pos,(0,0,0))
            socket=flow.node.inputs[1]
            for f in range(1,434,12):
                socket.default_value=(0,0,f*.47)
                socket.keyframe_insert(data_path='default_value',frame=f)
            coords=node('VectorMath',-1120,860,flow,(1,1,.18))
            coords.node.operation='MULTIPLY'
        tex=node('TexNoise',-930,550,coords)
        tex.node.inputs['Scale'].default_value=scale
        tex.node.inputs['Detail'].default_value=4
        base=node('MixRGB',-640,530,math('MULTIPLY_ADD',-780,820,tex,2.6),tuple(v*.34 for v in base),tuple(v*1.45 for v in base))
        base.node.inputs[0].links[0].from_node.inputs[2].default_value=-.83
    depth=node('CameraData',-1160,-200).node.outputs['View Distance']
    z=node('SeparateXYZ',-940,-420,pos).node.outputs[2]
    haze=math('MULTIPLY',-700,-220,depth,.0033)
    low=math('MULTIPLY',-710,-430,z,-.0026)
    mist=math('ADD',-490,-260,haze,low)
    mist.node.use_clamp=True
    if m.name.startswith(('Cascade','Basalt','Jade','Foam','Glacial','Canopy','Moss')):
        shift=node('VectorMath',-910,-740,pos,(0,0,0))
        shift.node.operation='ADD'
        socket=shift.node.inputs[1]
        for frame,x in [(1,0),(432,-29)]:
            socket.default_value=(x,0,0)
            socket.keyframe_insert(data_path='default_value',frame=frame)
        cloud=node('TexNoise',-620,-690,shift)
        cloud.node.inputs['Scale'].default_value=.061
        cloud.node.inputs['Detail'].default_value=3
        density=math('SUBTRACT',-395,-640,cloud,.37)
        height=math('MULTIPLY',-410,-840,z,-.075)
        height.node.use_clamp=True
        extra=math('MULTIPLY',-190,-510,density,height)
        mist=math('ADD',25,-270,mist,math('MULTIPLY',-90,-730,extra,1.06))
        mist.node.use_clamp=True
    veil=node('Emission',-260,-90,color('aad9d5'),1.16)
    ambient=node('Emission',-380,260,base,1.7 if glow else .62)
    lit=node('BsdfDiffuse',-380,460,base)
    light=ambient if glow else node('AddShader',-120,360,ambient,lit)
    mix=node('MixShader',140,140,mist,light,veil)
    node('OutputMaterial',400,140,mix)
    return m

bark,wood,oak,rope,iron,stone,moss,soil=[mat(n,c,k) for n,c,k in [
('Bark','392322',3),('Teak','865038',7),('Fresh cedar','d98743',6),('Hemp','bc8857',13),
('Oxide','302527',0),('Basalt','293440',.56),('Moss','577736',1),('Earth','603627',1)]]
greens=[mat('Canopy',h,1.7) for h in '123937 115345 247647 568d38 98ae42 124439 34754a 1f5835'.split()]
pool=mat('Jade','147c82',1)
white=mat('Foam','d0ffef',0,True)
spray=mat('Glacial','79d4d2',2,True)
cascade=mat('Cascade','aceafb',1.4,True)
orange=mat('Ember','ff5604',0,True)
black=mat('Obsidian','101221')
yellow=mat('Mango','ffb414',0,True)
lime=mat('Lime','7ccc23')
cream=mat('Ivory','ffeac2')
Z=V((0,0,1))
X=V((1,0,0))
Y=V((0,1,0))
bulk=False
buffers={}
def flush():
    global bulk
    bulk=False
    for (m,smooth),(v,f) in buffers.items():
        shape(m.name,v,f,m,smooth)
    buffers.clear()

def shape(n,v,f,m,smooth=False):
    if bulk:
        vs,fs=buffers.setdefault((m,smooth),([],[]))
        offset=len(vs)
        vs.extend(v)
        fs.extend(tuple(i+offset for i in face) for face in f)
        return
    d=D.meshes.new(n)
    d.from_pydata(v,[],f)
    d.materials.append(m)
    if smooth: d.polygons.foreach_set('use_smooth',[True]*len(f))
    d.update()
    return obj(n,d)
def ball(p,r,m,n='Pebble',sub=1,rough=0):
    bm=bmesh.new()
    bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1)
    for v in bm.verts: v.co*=1+U(-rough,rough)
    if bulk:
        bm.verts.index_update()
        v=[tuple(a*b+c for a,b,c in zip(pt.co,r,p)) for pt in bm.verts]
        f=[tuple(pt.index for pt in face.verts) for face in bm.faces]
        bm.free()
        return shape(n,v,f,m)
    d=D.meshes.new(n)
    bm.to_mesh(d)
    bm.free()
    d.materials.append(m)
    if sub>=2 and not rough: d.polygons.foreach_set('use_smooth',[True]*len(d.polygons))
    o=obj(n,d)
    o.location=p
    o.scale=r
    return o
def box(p,r,m,n='Slab',bevel=0):
    v=[(i*r[0]/2,j*r[1]/2,k*r[2]/2) for k in (-1,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    o=shape(n,v,[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],m)
    o.location=p
    if bevel:
        b=o.modifiers.new('Worn edges','BEVEL')
        b.width=bevel
        b.segments=2
        o.modifiers.new('Plane normals','WEIGHTED_NORMAL')
    return o
def line(points,r,m,n='Stem',sides=6):
    a=list(map(V,points))
    v,f=[],[]
    for i,p in enumerate(a):
        w=(a[min(len(a)-1,i+1)]-a[max(0,i-1)]).normalized()
        u=w.cross(X if abs(w.x)<.85 else Y).normalized() if not i else (u-w*u.dot(w)).normalized()
        b=w.cross(u)
        for j in range(sides):
            t=2*pi*j/sides
            v.append(p+(u*cos(t)+b*sin(t))*(r[i] if isinstance(r,list) else r))
            if i:
                l=i*sides+j
                q=i*sides+(j+1)%sides
                f.append((l-sides,q-sides,q,l))
    f.extend([tuple(reversed(range(sides))),tuple(range(len(v)-sides,len(v)))])
    return shape(n,v,f,m,True)
def batch(name):
    # Combine static detail within one collection by material.
    bins={}
    for o in list(col.objects):
        if o.type!='MESH' or o.parent or o.animation_data or o.modifiers: continue
        bins.setdefault(o.data.materials[0],[]).append(o)
    B.context.view_layer.update()
    for m,ls in bins.items():
        if len(ls)<2: continue
        with B.context.temp_override(active_object=ls[0],selected_editable_objects=ls):
            B.ops.object.join()
        ls[0].name=name+' • '+m.name

group('01 / Crossing')
def deck(t): return t-12*t*(1-t)
def pt(x,t,h=0): return V((x,42*t,deck(t)+h))
span=obj('Suspended assembly')
for i in range(168):
    t=(i+.5)/168
    o=box(pt(0,t,-.058),(U(1.24,1.33),.238,.115),oak if i==16 else pick([wood,wood,wood,bark]),'Tread',.009)
    o.rotation_euler.x=atan2(24*t-11,42)
    for x in [-.425,.425]:
        ball(pt(x,t),(.026,.026,.014),iron,'Stud')
for i in range(29):
    t=i/28
    box(pt(0,t,-.25),(1.74,.15,.18),bark)
for s in [-1,1]:
    for x,h,r,m in [(.42,-.16,.083,bark),(.61,1.1,.043,rope),(.71,1.36,.047,iron),(.61,.04,.027,rope),(.61,.57,.013,rope)]:
        line([pt(s*x,i/84,h+(.95*(2*i/84-1)**2 if x==.71 else 0)) for i in range(85)],r,m,'Sweep',10)
    for i in range(29):
        t=i/28
        line([pt(s*.71,t,-.29),pt(s*.71,t,1.36+.95*(2*t-1)**2)],.025,iron)
        line([pt(s*.61,t,.02),pt(s*.61,t,1.13)],.034,rope)
    for i in range(168):
        line([pt(s*.61,i/168,.05),pt(s*.61,(i+.5)/168,1.1),pt(s*.61,(i+1)/168,.05)],.009,rope)
batch('Span')
for o in col.objects:
    if o!=span: o.parent=span
# Shear the whole assembly using a lattice so both ends stay anchored.
lat=D.lattices.new('Gust')
lat.points_v=5
lat.interpolation_type_v='KEY_BSPLINE'
cage=obj('Side wind',lat)
cage.location=(0,21,0)
cage.scale=(3,10.5,9)
cage.shape_key_add(name='Still')
wind=cage.shape_key_add(name='Breeze')
for p in wind.data:
    p.co.x+=.022*max(0,1-abs(p.co.y))
wind.slider_min=-1
for f,v in [(1,0),(120,1),(186,-.7),(250,.6),(301,-.46),(369,.25),(432,0)]:
    key(wind,f,value=v)
for o in col.objects:
    if o.type=='MESH': o.modifiers.new('Side wind','LATTICE').object=cage
group('02 / Landings')
for t in [0,1]:
    for s in [-1,1]:
        p=pt(s*.71,t)
        box(p+Z*.86,(.28,.32,3.5),wood,'Gate',.025)
        for j in range(6):
            box(p+Z*(2.12+j*.059),(.33,.37,.052),rope,'Binding',.018)
        line([p+Z*2.32,p+V((s*.85,4*(2*t-1),.08))],.052,iron)
        for h in [.45,1,1.85]:
            ball(p+X*.145+Z*h,(.04,.062,.062),iron)
    for i in range(7):
        box((0,42*t+(2*t-1)*(.27+i*.54),t+i*.16*t-.11),(1.58,.57,.22),stone,'Steps',.045)
group('03 / Light and camera')
sun=obj('Cloud break',D.lights.new('Sun','SUN'))
sun.data.energy=6
sun.data.color=(1,.84,.57)
sun.data.angle=.09
sun.rotation_euler=V((-.36,.2,-1)).to_track_quat('-Z','Y').to_euler()
cam=obj('Drift',D.cameras.new('Drift'))
S.camera=cam
cam.data.clip_end=400
def shot(f,p,yaw,pitch,lens):
    key(cam,f,location=p,rotation_euler=(radians(90+pitch),0,radians(yaw)))
    key(cam.data,f,lens=lens)
shot(1,(0,-2,1.5),0,-8,36)
shot(38,(.03,-1.94,1.5),0,-7,36)
shot(61,(1.15,-1.54,2.17),10,-13,33)
shot(76,(1.92,-1.05,2.15),16,-11,31)
shot(136,(2.35,1.8,1.45),35,-23,28)
shot(180,(5,2,1.8),58,-30,25)
shot(238,(14,3,7),57,-31,23)
shot(289,(21,2,13),59,-30,23)
shot(432,(22,2,13.5),51,-28,23)


group('04 / Ravine')
for side in [-1,1]:
    for i in range(-15,11):
        x=i*4
        edge=(42 if side==1 else 0)+side*(.16*abs(x)+U(.6,2.2))
        top=(1 if side==1 else -2)+max(0,abs(x)-5)*U(.08,.38)*(side>0 or x<0)
        for j in range(5):
            h=top-13*j
            ball((x,edge+side*(7+j*.65),h-9),(U(4,7),12,11),stone,'Crag',2,.19)
        ball((x,edge+side*9,top-2.8),(6,11,3),moss,'Shelf',2,.16)
    box((0,21+side*26,side*.5-2),(5,10,5),soil)
    for j in range(55):
        x=U(-56,40)
        y=21+side*U(39,68)
        ball((x,y,U(-9,4)),(11,11,U(9,23)),pick(greens[:4]),'Ridge',2,.28)
for i in range(34):
    ball((-65,U(-10,70),-20),(U(10,23),12,U(30,64)),pick(greens[:4]),'Beyond',2,.21)
for side in (-1,1):
    for i in range(55):
        x=U(-56,38)
        y=21+side*(22+abs(x)*.06)
        h=U(0,6) if abs(x)>3 and (side>0 or x<0) else -2
        ball((x,y+side*5,h-15),(U(2,6),7,16),stone,'Spur',2,.13)
        ball((x,y+side*3,h-2),(4,5,2.4),moss,'Ledge',2,.13)
batch('Gorge')
group('05 / Whitewater')
box((0,20,-56),(150,85,1),pool)
for i in range(245):
    x=U(-59,40)
    y=22+5*sin(x*.13)+pick([-1,1])*U(5,18)
    ball((x,y,-55),(U(2,6),U(1,5),U(1,5)),stone,'Bank',1,.19)
for i in range(110):
    x=U(-53,22)
    y=22+5*sin(x*.13)+U(-5,5)
    ball((x,y,-55.2),(U(1,4),U(.15,.8),.45),pick([white,spray]),'Rapid')
for i in range(47):
    x=U(-35,-32)
    line([(x,48,7),(x,43,6),(x,40,4),(x,38,0),(x,37,-13),(x,36,-27),(x,35,-30),(x,32,-55)],U(.04,.19),pick([cascade,cascade]),'Cataract')
batch('Rapids')


group('06 / Rain garden')
bulk=True
def blade(p,w,length,width,rise,drop,m,n='Leaf',cuts=8):
    v,f=[],[]
    across=Z.cross(w)
    for j in range(cuts+1):
        t=j/cuts
        spine=p+w*(length*t)+Z*(rise*t-drop*t*t)
        d=width*(.006+sin(pi*t)**.72)
        v.extend([spine+across*i*d-Z*(abs(i)*d*.32) for i in [-1,0,1]])
        if j:
            for k in [0,1]:
                a=3*j+k
                f.append((a-3,a,a+1,a-2))
    return shape(n,v,f,m,True)
def direction(a): return V((cos(a),sin(a),0))
def palm(p,size,count=10):
    for i in range(count):
        u=direction(i*2.4+U(-.25,.25))
        l=size*U(.48,1.13)
        rise=U(.4,1.65)*l
        drop=U(.62,1.34)*l
        m=pick(greens)
        blade(p,u,l,.055*l,rise,drop,m)
        verts,faces=[],[]
        for j in range(1,18):
            t=j/18
            q=p+u*(l*t)+Z*(rise*t-drop*t*t)
            for s in [1,-1]:
                width=l*.22*(sin(pi*t)**.65)*U(.8,1.2)
                tip=q+(Z.cross(u)*s+u*(.36+t)-Z*(.35+t*.52))*width
                a=len(verts)
                verts.extend([q-u*l*.032,q+u*l*.032,(q+tip)*.5+Z*l*.038,tip])
                faces.extend([(a,a+1,a+2),(a,a+2,a+3),(a+1,a+3,a+2)])
        shape('Pinnae',verts,faces,m)
def fan(p,l):
    for j in range(11):
        blade(p,direction(j*2.4),l*U(.33,1),l*U(.09,.24),l*U(.7,2),l*U(.5,1.2),pick(greens))
def crown(p,l):
    for i in range(9):
        o=p+direction(i*2.4)*U(.1,.94)*l+Z*U(-.3,.45)*l
        ball(o,(l*.65,l*.67,l*.52),pick(greens), 'Crown',1,.35)
    v,f=[],[]
    for j in range(190):
        u=direction(j*2.4)
        a=U(.05,.99)
        q=p+l*(u*a*1.39+Z*(1-a*a+U(-.42,.24)))
        b=Z.cross(u)*l*.093
        tip=q+l*(u*U(.19,.43)-Z*U(.05,.36))
        k=len(v)
        v.extend([q,(tip+q)*.5+b,(tip+q)*.5-b,tip])
        f.extend([(k,k+1,k+2),(k+2,k+1,k+3)])
    shape('Foliage',v,f,pick(greens[1:5]))
def tree(p,h):
    u=direction(U(0,6.28))
    q=p+Z*h+u*h*.17
    line([p-Z*3,p+Z*h*.28,q],[h*.086,h*.039,h*.014],bark)
    for i in range(4):
        tip=q+direction(i*2.4)*h*.25-Z*h*U(0,.45)
        line([p.lerp(q,.47),tip-Z*h*.14,tip],[h*.031,h*.013,.03],bark)
        crown(tip,h*.21)
    if h>11: palm(q,h*.29)
for side in [-1,1]:
    for i in range(33):
        x=U(-47,35)
        if (side==-1 and x>-7) or -5<x<5: continue
        y=21+side*(U(24,38)+abs(x)*.08)
        tree(V((x,y,0)),U(6,23))
    for i in range(116):
        x=U(-48,38)
        if (side==-1 and x>-4) or -3<x<3: continue
        p=V((x,21+side*(U(18,23)+abs(x)*.08),U(-1,4)))
        crown(p,U(.75,3))
        if i%3==0: palm(p+Z*1.25,U(2,5))
        else: fan(p+Z,U(1,3))
        t=U(4,23)
        line([p,p-Z*t*.34+X*.6,p-Z*t*.66-X*.25,p-Z*t],[.093,.074,.04,.007],pick([bark,greens[0]]))
        for j in range(6):
            blade(p-Z*U(0,t*.6),direction(j),.48,.16,.35,.48,pick(greens))
    if side==1:
        for (m,sm),(verts,faces) in buffers.items():
            for k,v in enumerate(verts):
                x,y,z=v
                if -2<x<7 and 34<y<45 and z>0:
                    verts[k]=(x,y+max(0,4.5-abs(x-2.5))*1.8,z)
    flush()
    bulk=True
for i in range(48):
    p=V((pick([-1,1])*U(1.35,5),pick([U(-5,-.4),U(42.3,47)]),0))
    if p.y>0:p.z=1
    if p.x>0 and p.y<0: continue
    if p.y<0:p.x-=2.5
    else:p.y+=3
    fan(p,U(.4,2))
    if i%3==0:palm(p,U(1,3))

for j in range(80):
    p=V((U(-46,32),U(35,43),U(-43,-5)))
    if -37<p.x<-26: continue
    ball(p,(4,3,U(4,9)),stone,'Rib',1,.35)
    crown(p+Z*3,U(1.4,4))
    if j%3==0:palm(p+Z*4,3)
for j in range(34):
    p=V((U(-53,-42),U(-8,33),U(-29,14)))
    crown(p,U(3,8))
for j in range(22):
    p=V((U(-34,-27),U(30,35),U(-55,-52)))
    ball(p,(U(1,4),3,U(1,2)),spray,'Spindrift',2,.22)
for j in range(55):
    p=V((U(-7,-3.6),U(-4,1),U(-2,1)))
    fan(p,U(.7,2.1))
for j in range(35):
    p=V((U(1.5,3.3),U(-5,-.5),-.32))
    ball(p,(.93,.66,.42),pick([moss,stone]),'Verge',1,.23)
    fan(p,U(.24,.88))
for j in range(16):
    p=V((U(2,4),U(41,44),.7))
    fan(p,U(.8,1.4))
line([(21,-5,-12),(20,1,-2),(18,11,4)],[1.2,.54,.17],bark)
palm(V((18,11,4)),4.6)
for j in range(9):
    fan(V((18,11,4))+direction(j)*1.2,U(.8,2.1))
flush()


group('07 / Tree frog')
leaf=obj('Leaf spring')
leaf.location=(-.065,-1.49,1.396)
def child(parent,o):
    o.parent=parent
    return o
def part(parent,p,r,m,n='Detail'):
    return child(parent,ball(p,r,m,n,3))
child(leaf,blade(-X*.29,X,.51,.13,.12,.16,greens[2],'Rain catcher',28))
for i in range(25):
    t=i/25
    p=X*(.51*t-.29)+Z*(.12*t-.16*t*t+.001)
    for k in [-1,1]:
        child(leaf,line([p,p+V((.006,k*.104*sin(t*pi),-.031*sin(t*pi)))],.00075,greens[4]))
    if i:
        child(leaf,line([last,p],.002,greens[4]))
    last=p
child(leaf,line([(-.28,0,0),(-.6,.1,-.25),(-.83,.2,-1.5)],[.008,.017,.035],greens[3]))
for f,a in [(1,0),(22,.034),(27,-.028),(34,.012),(42,0)]:
    key(leaf,f,rotation_euler=(0,a,0))
drop=ball((0,0,0),(.008,.008,.013),spray,'Dew',3)
for f in [1,22,24,27,31,36]:
    key(drop,f,location=(.155,-1.49,1.344-4.9*(max(0,f-22)/24)**2))
drop.hide_render=True
drop.keyframe_insert('hide_render',frame=37)
drop.hide_render=False
drop.keyframe_insert('hide_render',frame=36)
frog=child(leaf,obj('Glass green'))
frog.location=(0,0,.022)
frog.rotation_euler.z=.52
part(frog,(0,.012,.018),(.028,.046,.024),lime,'Back')
part(frog,(0,-.022,.036),(.037,.031,.025),lime,'Head')
chin=part(frog,(0,-.028,.021),(.029,.026,.014),cream,'Throat')
for f in range(1,76,9):
    key(chin,f,scale=(.029,.026,.014+.004*sin(f*.17)))
for s in [-1,1]:
    part(frog,(s*.025,-.035,.053),(.013,.012,.014),lime)
    part(frog,(s*.026,-.041,.054),(.010,.010,.011),yellow)
    part(frog,(s*.027,-.048,.054),(.006,.005,.009),black)
    part(frog,(s*.028,-.052,.058),(.002,)*3,white)
    part(frog,(s*.011,-.05,.039),(.0015,)*3,black)
    part(frog,(s*.026,.024,.012),(.015,.026,.014),lime)
    for y in [-.042,.02]:
        ankle=V((s*.04,y,-.011))
        child(frog,line([(s*.024,y+.024,.019),(s*.043,y+.026,.006),ankle],[.007,.006,.004],lime))
        for j in range(-1,2):
            end=ankle+V((s*j*.011,-.016,-.006))
            child(frog,line([ankle,end],.0018,lime))
            part(frog,end,(.003,.004,.002),yellow)
group('08 / Windfall')
fall=obj('Copper leaf')
child(fall,blade(-Y*.14,Y,.28,.068,.067,.046,orange,'Curl',16))
child(fall,line([(-.002,-.18,0),(0,.1,.025)],.003,oak))
for f,x,y,z,a in [(1,.12,4.1,0,0),(95,.12,4.1,0,0),(111,.31,4.14,.19,2),(126,.427,4.16,.04,3.1),(141,.43,4.16,.05,3),(150,.605,4.13,.19,4.7),(163,1.12,4,.04,7),(177,1.4,4.4,-.87,9),(204,1,5,-3,14),(236,2.4,5,-7,19),(289,3,6,-16,32),(432,2,10,-40,64)]:
    key(fall,f,location=(x,y,deck(4.1/42)+.034+z),rotation_euler=(.23*sin(a),a,.28*a))
group('09 / Toucans')
line([(6,45,0),(5,43,4),(4,41,3),(2,40,3.3),(1,39.6,3.62)],[.68,.42,.18,.078,.027],bark)
for i in [0,1]:
    bird=obj('Lookout' if i==0 else 'Flight')
    start=V((2.4-i*1.1,40.2-.48*i,3.32+i*.29))
    bird.location=start
    bird.scale=(1.85,)*3
    part(bird,(0,0,.18),(.12,.135,.18),black)
    part(bird,(0,0,.335),(.112,.12,.114),black)
    part(bird,(-.043,-.065,.286),(.09,.08,.122),cream)
    child(bird,line([(0,-.07,.36),(0,-.22,.375),(0,-.35,.35),(0,-.39,.304)],[.076,.075,.044,.004],yellow,'Bill',12))
    part(bird,(0,-.332,.35),(.047,.043,.043),orange)
    child(bird,line([(0,.06,.15),(0,.35,-.034)],[.07,.035],black))
    for s in [-1,1]:
        part(bird,(s*.102,-.05,.36),(.016,)*3,white)
        part(bird,(s*.113,-.052,.36),(.009,)*3,black)
        part(bird,(s*.048,0,0),(.023,.044,.026),iron)
        wing=child(bird,obj('Wing'))
        wing.location=(s*.089,0,.24)
        part(wing,(s*.139,.036,0),(.189,.109,.038),black)
        for j in range(6):
            quill=part(wing,(s*(.217+j*.021),.16-j*.038,0),(.152,.026,.016),black)
            quill.rotation_euler.z=-s*.41
        for f,a in [(1,1.36),(366,1.36),(372,-.92),(378,.78),(384,-.85),(390,.66),(396,-.22)]:
            key(wing,f,rotation_euler=(0,s*(a if i else 1.36),0))
    if i:
        for f,p in [(365,(0,0,0)),(371,(0,0,-.052)),(378,(.23,.46,.82)),(396,(1,3,2.1)),(432,(2,13,4))]:
            key(bird,f,location=start+V(p),rotation_euler=(0,0,0 if f<371 else 2.83))
    else:
        for f,a in [(370,0),(398,1.6)]:
            key(bird,f,rotation_euler=(0,0,a))


S.frame_set(289)
for a in B.context.screen.areas:
    if a.type=='VIEW_3D':
        a.spaces.active.region_3d.view_perspective='CAMERA'
        a.spaces.active.overlay.show_overlays=False
        a.spaces.active.shading.color_type='MATERIAL'
out=Path(os.getenv('BLENDER_SCENE_OUTPUT','scenes/rainforest-suspension-bridge/rainforest-suspension-bridge-generated.blend')).resolve()
if out.exists(): raise FileExistsError(out)
B.ops.wm.save_as_mainfile(filepath=str(out),compress=True)

