"""Kitchen counter automaton. Rebuild with build.ps1 the-impossible-machine."""
import sys,time,random
from pathlib import Path
from math import tau,pi,sin,cos,sqrt
import bpy
from mathutils import Vector
start=time.perf_counter()
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here),str(here.parent)]
from scene_tools import Stage,key
from motion import (Y,Z,R,W,H,N,LAST,BALL,CUP,POT,PZ,TURN,DROP,
                    clamp,ease,spiral,spoon_angle,ball,pivot,sugar,travel,tilt,surface,spout,pose,camera)
bpy.ops.wm.read_factory_settings(use_empty=True)
a=Stage('The Impossible Machine | First Light')
s=a.scene
bpy.context.window.scene=s
s.cycles.max_bounces=3
s.cycles.diffuse_bounces=1
s.cycles.glossy_bounces=2
s.render.use_persistent_data=True
s.view_settings.look='AgX - Medium High Contrast'
rng=random.Random(724)
U=rng.uniform
brass=a.mat('Brushed brass',(.84,.44,.095),.27,.81)
satin=a.mat('Honey brass',(.83,.38,.08),.39,.56)
steel=a.mat('Spoon silver',(.72,.79,.83),.2,.89)
black=a.mat('Blued steel',(.018,.038,.058),.28,.57)
teal=a.mat('Deep peacock enamel',(.014,.19,.2),.26,.21)
green=a.mat('Celadon',(.17,.56,.47),.29,.15)
ivory=a.mat('Vanilla porcelain',(.97,.84,.59),.22,.03)
red=a.mat('Vermilion lacquer',(.85,.013,.006),.14,.15)
a.shader(red).inputs['Coat Weight'].default_value=.8
wood=a.mat('Oiled oak',(.51,.198,.062),.47,texture=3,stretch=(.2,4,3))
walnut=a.mat('Walnut',(.15,.048,.021),.38,texture=4,stretch=(.24,3,2))
sugar_mat=a.mat('Cane sugar',(1,.95,.81),.72,texture=36)
coffee=a.mat('Espresso',(.089,.019,.004),.19)
foam=a.mat('Crema',(.52,.174,.036),.38)
cord=a.mat('Waxed linen',(.14,.048,.016),.73)
tile=a.mat('Sea glass tiles',(.072,.275,.293),.37)
grout=a.mat('Grout',(.31,.39,.36),.76)
def box(name,p,d,m,b=.03,par=None,rot=(0,0,0)):
    return a.box(name,p,d,m,b,par,rot)
def cyl(name,p,r,h,m,par=None,ax='Z',n=40):
    obj=a.lathe(name,p,[(.94*r,-h/2),(r,-h/2+min(.024,h/4)),(r,h/2-min(.024,h/4)),(.94*r,h/2)],m,n,parent=par)
    obj.rotation_euler={'Z':(0,0,0),'Y':(pi/2,0,0),'X':(0,pi/2,0)}[ax]
    return obj
def hoop(name,p,r,w,m,par=None,ax='Z'):
    pts=[]
    for i in range(65):
        u,v=r*cos(tau*i/64),r*sin(tau*i/64)
        pts.append(Vector(p)+Vector({'Z':(u,v,0),'Y':(u,0,v),'X':(0,u,v)}[ax]))
    return a.tube(name,pts,w,m,par)
def post(x,y,h,r=.079):
    cyl('Column',(x,y,.34+h/2),r,h,brass)
    cyl('Ferrule',(x,y,.51),r*1.85,.34,black)
    cyl('Collar',(x,y,h+.27),r*1.6,.14,satin)
def axle(p,l,r=.078):
    cyl('Axle',p,r,l,brass,None,'Y')
    cyl('Screw',(p[0],p[1]-l/2,p[2]),r*1.39,.083,black,None,'Y')
    box('Slot',(p[0],p[1]-l/2-.044,p[2]),(r*1.55,.014,.023),steel,.004)
def gear(name,pos,r,n,material=brass):
    g=a.obj(name,location=pos)
    hoop('Flywheel rim',(0,0,0),r-.155,.065,material,g,'Y')
    for j in range(n):
        b=tau*j/n
        box('Tooth',((r-.023)*sin(b),0,(r-.023)*cos(b)),(.41*tau*r/n,.14,.188),material,.018,g,(0,b,0))
    for j in range(6):
        b=tau*j/6
        box('Spoke',(.43*r*sin(b),0,.43*r*cos(b)),(.082,.102,.87*r),material,.022,g,(0,b,0))
    cyl('Hub',(0,0,0),.174,.248,black,g,'Y')
    cyl('Locknut',(0,-.14,0),.11,.052,brass,g,'Y',6)
    return g
def line(name,p,q,r=.021,m=cord):
    return a.tube(name,[p,q],r,m)
def strand(name,p,axis,r=.025):
    ob=line(name,(0,0,0),axis,r)
    ob.location=p
    return ob

a.group('01 | The breakfast counter')
box('Butcher block',(0,0,-.29),(48,19,.58),wood,.12)
for j in range(-4,5):
    box('Board seam',(0,j*2.1,-.004),(48,.015,.014),walnut,.004)
box('Backsplash',(0,7.48,6),(54,.2,15),grout,0)
for j in range(13):
    for i in range(-10,11):
        box('Glazed tile',(2.1*i+(j%2)*1.05,7.32,j*1.04+.51),(2.07,.12,1.01),tile,.036)
for x in [-11.5,11.5]:
    box('Cabinet',(x,6.62,9.36),(11,1.3,5.3),walnut,.1)
    for k in range(-1,2):
        box('Panel',(x+k*3.54,5.89,9.36),(3.46,.2,5.09),green,.07)
        cyl('Pull',(x+k*3.54+1.23,5.68,7.43),.096,.23,brass,None,'Y')
for x in (-10.5,-8.34,8.7,11.1):
    h=U(2.1,3.5)
    cyl('Stoneware jar',(x,4.7,h/2),.93,h,ivory)
    cyl('Wooden lid',(x,4.7,h+.08),.95,.19,walnut)
    cyl('Knob',(x,4.7,h+.25),.21,.24,brass)
    for dz in [.28,.4,h-.36]:
        hoop('Slip stripe',(x,4.7,dz),.93,.038,teal)
for x in (-4.6,4.6):
    box('Window jamb',(x,7,7.27),(.27,.41,9.8),ivory)
box('Window light',(0,7.14,7.27),(9,.12,9.65),a.mat('Dawn',(.94,.69,.37),emission=2.8))
for x in [-2.3,0,2.3]:box('Mullion',(x,6.98,7.27),(.14,.2,9.75),ivory)
for z in [2.46,5.6,8.73,12]:box('Crossbar',(0,6.93,z),(9.4,.25,.16),ivory)
box('Sill',(0,6.71,2.31),(10,1.21,.22),ivory)
for x in [-3.6,2.7]:
    a.lathe('Herb pot',(x,6.45,2.42),[(.34,0),(.49,.86),(.55,.86),(.55,1)],walnut)
    for i in range(12):
        t=U(0,tau)
        a.oval('Basil',(x+.38*sin(t),6.45+.38*cos(t),3.85),(.19,.095,U(.6,1.05)),green,rot=(-.56,0,-t))
box('Lacquered plinth',(0,0,.22),(20.4,5.95,.39),teal,.16)
box('Champagne reveal',(0,0,.19),(20.43,5.99,.081),brass,.036)
box('Walnut inset',(0,0,.425),(20,5.57,.09),walnut,.04)
for side in [-1,1]:
    box('Inlay',(0,side*2.63,.48),(19.67,.031,.015),brass,0)
for x in [-9.7,-5,0,5,9.7]:
    for y in [-2.45,2.45]:cyl('Stud',(x,y,.49),.07,.04,brass)

a.group('02 | Release spoon and maple helix')
post(-7.84,Y+.55,6.56,.12)
axle((-7.84,Y+.18,6.9),1.14)
spoon=a.obj('Release lever',location=(-7.84,Y,6.9))
box('Spoon shank',(-.31,0,-.029),(2.22,.18,.081),steel,.038,spoon)
a.oval('Handle finial',(-1.34,0,-.02),(.41,.18,.061),steel,spoon)
# A shallow pressed bowl with a level exit to the first rail.
a.lathe('Spoon bowl',(1.2,0,0),[(.04,-.068),(.33,-.056),(.52,.002),(.52,.046),(.31,.014),(.05,0)],steel,48,parent=spoon,scale=(1.18,.68,1))
for f in range(1,35):
    pose(spoon,f,rot=(0,spoon_angle(f),0))
marble=a.oval('Red marble',ball(1),(R,)*3,red,sides=42)
for f in list(range(1,208))+list(range(995,1040)):
    pose(marble,f,ball(f))
box('Spoon landing',(-5.913,Y,6.84),(.326,.52,.12),wood,.012)
post(-5.75,0,6.78,.158)
a.oval('Finial',(-5.75,0,7.26),(.22,)*3,brass)
v=[]
faces=[]
for i in range(321):
    u=i/320
    x,y,z=spiral(u)
    for w,dz in [(-.364,0),(.364,0),(.364,-.14),(-.364,-.14)]:
        v.append((x+w*sin(4*pi*u),y-w*cos(4*pi*u),z+dz))
    if i:
        for k in range(4):
            j=(i-1)*4+k
            l=(i-1)*4+(k+1)%4
            faces.append((j,l,l+4,j+4))
faces.extend([(0,3,2,1),(1280,1281,1282,1283)])
a.mesh('Maple spiral',v,faces,wood)
for side in (-1,1):
    pts=[]
    for i in range(321):
        u=i/320
        x,y,z=spiral(u)
        pts.append((x+side*.34*sin(4*pi*u),y-side*.34*cos(4*pi*u),z+.085))
    a.tube('Brass guard',pts,.042,brass)
for i in range(16):
    x,y,z=spiral(i/16)
    a.beam('Helix bracket',(-5.75,0,z-.18),(x,y,z-.18),.102,.09,black)
    cyl('Boss',(-5.75,0,z-.18),.205,.11,brass)
# A gap in the exit rail opens over the saucer after the brew.
for lo,hi in [(-5.75,BALL-.32),(BALL+.32,LAST)]:
    box('Runout',((lo+hi)/2,Y,Z-.1),(hi-lo,.78,.2),wood,.021)
gate=box('Sliding escapement',(BALL,Y,Z-.083),(.64,.78,.166),satin,.019)
for f in [1,992,1003,1007]:
    pose(gate,f,(BALL,Y+(.39 if f==1003 else .82 if f==1007 else 0),Z-.083))
for x in [-3.25,-.08]:
    post(x,Y,3.19,.1)
for y in [Y-.32,Y+.32]:
    line('Safety rail',(-5.76,y,Z+.064),(BALL+.23,y,Z+.064),.024,brass)
a.lathe('Catch saucer',(BALL,Y,.47),[(.52,0),(.6,.02),(.99,.2),(1,.246),(.92,.247),(.54,.07),(.01,.07)],ivory,64)
hoop('Gold edge',(BALL,Y,.711),.973,.023,brass)
for i in range(N):
    hinge=a.obj('Sugar hinge %d'%i,location=(pivot(i),Y,Z))
    box('Sugar block',(-W/2,0,H/2),(W,.57,H),sugar_mat,.014,hinge)
    for f in range(204+i*12,326):
        pose(hinge,f,rot=(0,sugar(i,f),0))


a.group('03 | Balance, fusee and haulage')
post(LAST,Y+.45,Z-.51)
axle((LAST,Y-.464,Z),.19,.052)
axle((LAST,Y+.464,Z),.19,.052)
lever=a.obj('Balance',location=(LAST,Y,Z))
# Leave the top face at the pivot height. Two brass feet carry the pan
# above the beam, so their top faces never compete in the render.
box('Scale beam',(.78,0,-.26),(1.36,.67,.16),teal,.028,lever)
box('Scale pan',(.53,0,-.04),(1.04,.81,.08),brass,.014,lever)
for x in (.21,.84):
    cyl('Pan foot',(x,0,-.13),.075,.10,brass,lever)
for y in (-.364,.364):
    box('Pivot cheek',(.096,y,-.115),(.112,.105,.325),teal,.015,lever,rot=(0,-.69,0))
for f in range(300,326):
    pose(lever,f,rot=(0,.19*ease(f,301,324),0))
for x in [1.9]:
    post(x,1.86,5.69,.137)
    axle((x,.05,5.92),3.98,.121)
pulley=a.obj('Main pulley',location=(1.9,Y,5.92))
cyl('Rope seat',(0,0,0),.588,.22,teal,pulley,'Y')
for y in [-.14,.14]:
    cyl('Sheave cheek',(0,y,0),.656,.061,brass,pulley,'Y')
for j in range(8):
    b=j*tau/8
    cyl('Scallop',(.404*sin(b),-.176,.404*cos(b)),.11,.02,black,pulley,'Y')
cyl('Axle nut',(0,-.21,0),.174,.086,steel,pulley,'Y',6)
cyl('Windlass',(0,1.36-Y,0),6.06*.59/DROP,.23,walnut,pulley,'Y')
for d in [-.14,.14]:
    hoop('Windlass flange',(0,1.36-Y+d,0),1.055,.05,satin,pulley,'Y')
weight=a.obj('Drive weight',location=(2.49,Y,4.44))
def bob(obj):
    a.lathe('Brass bob',(0,0,0),[(.24,-.39),(.32,-.31),(.32,.22),(.27,.29),(.13,.33),(.086,.46)],brass,36,parent=obj)
    for z in [-.24,-.15,.17]:
        hoop('Weight band',(0,0,z),.32,.022,black,obj)
bob(weight)
# A sprung swing shelf turns on a rear journal. The spindle ends below
# the rotating arm and the cap sits above it, never in the shelf path.
post(1.55,Y+.54,3.53)
cyl('Shelf bearing',(1.55,Y+.54,3.904),.135,.068,brass)
stop=a.obj('Shelf spindle',location=(1.55,Y+.54,3.992))
cyl('Rotating hub',(0,0,0),.14,.108,teal,stop)
cyl('Shelf bolt',(1.55,Y+.54,4.083),.096,.074,steel,None,'Z',6)
box('Shelf arm',(.27,-.31,0),(.82,.13,.10),teal,.018,stop,rot=(0,0,-.86))
box('Weight pawl',(.84,-.54,0),(.84,.53,.116),satin,.024,stop)
# The pin is fixed to the tipping beam and clears the arm before release.
box('Trip shoe',(1.39,.286,-.165),(.134,.095,.05),brass,.012,lever)
cyl('Lock pin',(1.435,.30,.097),.037,.474,steel,lever)
rope=strand('Lift rope',(2.49,Y,5.92),(0,0,-1))
# Rear return cable turns through two idlers behind the rails.
dr=6.06*.59/DROP
for x,z in [(1.9-dr+.2,1.35),(6.74,1.02)]:
    cyl('Idler',(x,1.36,z),.2,.134,brass,None,'Y')
    post(x,1.64,z-.32)
line('Belt lead',(1.9-dr,1.36,5.92),(1.9-dr,1.36,1.35))
line('Return line',(1.9-dr+.2,1.36,1.15),(6.74,1.36,1.22))
draw=strand('Draw line',(6.74,1.36,.82),(-1,0,0))
for f in range(319,335):
    pose(stop,f,rot=(0,0,1.43*ease(f,319,334)))
for y in [-.66,.66]:
    line('Rail',(-3.84,y,.574),(4.97,y,.574),.062,brass)
    for x in [-3.45,-.51,2.21,4.85]:
        box('Sleeper',(x,y,.51),(.26,.27,.092),black,.012)
cart=a.obj('Cup carriage',location=(-2.3,0,.76))
box('Trolley',(0,0,0),(1.92,1.64,.18),teal,.077,cart)
box('Cable lug',(.62,1.04,0),(.17,.78,.144),satin,.025,cart)
wheels=[]
for side in [-1,1]:
    for x in [-.65,.65]:
        wh=a.obj('Bogey',parent=cart,location=(x,.66*side,-.02))
        cyl('Roller',(0,0,0),.138,.23,brass,wh,'Y')
        cyl('Bearing',(0,side*.13,0),.063,.061,black,wh,'Y')
        wheels.append(wh)
a.lathe('Cup',(0,0,0),[(.45,.09),(.51,.11),(.52,.18),(.67,.31),(.76,.57),(.82,1.25),(.81,1.31),(.745,1.31),(.735,1.24),(.67,.58),(.56,.38),(.43,.24),(.015,.24)],ivory,80,parent=cart)
hoop('Cup rim',(0,0,1.31),.776,.038,brass,cart)
for h,r in [(1.15,.811),(1.076,.804),(.38,.708)]:
    hoop('Cafe stripe',(0,0,h),r,.021,teal,cart)
a.tube('Cup ear',[(-.68-.51*sin(i*pi/32),0,.76+.365*cos(i*pi/32)) for i in range(33)],.101,ivory,cart)
# A stylised sun on the cup.
cyl('Medallion',(0,-.775,.781),.212,.028,teal,cart,'Y')
hoop('Medallion edge',(0,-.796,.781),.201,.017,brass,cart,'Y')
for k in range(8):
    b=k*pi/4
    box('Ray',(.105*sin(b),-.802,.781+.105*cos(b)),(.017,.018,.111),brass,.004,cart,(0,b,0))
cyl('Sun',(0,-.807,.781),.06,.016,brass,cart,'Y')
for f in range(333,626,2):
    d=travel(f)
    pose(cart,f,(-2.3+6.06*d,0,.76))
    pose(pulley,f,rot=(0,DROP*d/.59,0))
    pose(weight,f,(2.49,Y,4.44-DROP*d))
    pose(rope,f,scale=(1,1,1.02+DROP*d))
    pose(draw,f,scale=(6.74-(-2.3+6.06*d+.62),1,1))
    for wh in wheels:pose(wh,f,rot=(0,6.06*d/.138,0))

a.group('04 | Latch and differential')
post(4.79,.93,1.32)
axle((4.79,.11,1.55),1.81)
trip=a.obj('Cup latch',location=(4.79,-.672,1.55))
box('Trip arm',(0,0,-.11),(.14,.135,1.49),satin,.035,trip)
a.oval('Trip jewel',(0,0,.64),(.099,)*3,red,trip)
a.tube('Detent',[(0,0,.64),(.36,-.54,1.18),(.434,-.56,1.18)],.049,brass,trip)
for f in range(625,648):
    pose(trip,f,rot=(0,-.37*ease(f,625,647),0))
post(POT,1.41,PZ-.25,.19)
post(POT+1.8,1.41,PZ-.25,.133)
axle((POT,.09,PZ),3.11,.15)
axle((POT+1.8,.09,PZ),3.11,.084)
for x in [POT,POT+1.8]:
    box('Bearing foot',(x,1.37,.553),(.97,.98,.18),satin)
box('Crown beam',(POT+.9,1.39,PZ), (2.41,.36,.38),teal,.08)
cog=gear('Cradle wheel',(POT,-1.24,PZ),1.2,32)
pinion=gear('Escapement pinion',(POT+1.8,-1.24,PZ),.6,16,satin)
pot=a.obj('Hinged pot',location=(POT,0,PZ))
a.lathe('Enamel pot',(0,0,0),[(.73,-1.28),(.91,-1.2),(.99,-.88),(.97,-.28),(.83,.65),(.74,.86),(.72,1),(.64,1.03),(.62,.82)],teal,72,parent=pot)
for h,r in [(-1.16,.94),(-1.08,.967),(.67,.83),(.89,.753)]:
    hoop('Pot trim',(0,0,h),r,.039,brass,pot)
a.lathe('Lid',(0,0,1),[(.79,0),(.78,.065),(.61,.15),(.39,.25),(.05,.28)],ivory,56,parent=pot)
cyl('Lid bolt',(0,0,1.34),.11,.19,brass,pot)
a.oval('Walnut handle',(0,0,1.47),(.245,.245,.151),walnut,pot)
a.tube('Bakelite grip',[(.74+.96*sin(pi*i/40),0,.01+.84*cos(pi*i/40)) for i in range(41)],.139,walnut,pot)
for z in [-.8,.84]:
    cyl('Lug',(.84,0,z),.18,.35,brass,pot,'X')
# Loft a hollow swan neck through sections normal to its tangent.
V=[]
F=[]
profile=[(-.76,-.54,.37),(-1.07,-.39,.315),(-1.28,-.12,.245),(-1.43,.34,.202),(-1.59,.8,.17),(-1.77,1.07,.15),(-2,1.19,.134),(-2.17,1.21,.145)]
for j,(x,z,r) in enumerate(profile):
    prev=profile[max(j-1,0)]
    nxt=profile[min(j+1,len(profile)-1)]
    d=Vector((nxt[0]-prev[0],0,nxt[1]-prev[1])).normalized()
    for k in range(32):
        b=tau*k/32
        V.append((x-d.z*r*sin(b),r*cos(b),z+d.x*r*sin(b)))
        if j:
            n=(j-1)*32+k
            l=(j-1)*32+(k+1)%32
            F.append((n,l,l+32,n+32))
neck=a.mesh('Pouring spout',V,F,teal,pot)
for p in neck.data.polygons:p.use_smooth=True
neck.modifiers.new('Wall','SOLIDIFY').thickness=.025
hoop('Lip',(-2.17,0,1.21),.145,.026,brass,pot,'X')
# Ratcheting return drum and a second gravity drive.
post(9.15,.06,5.65)
axle((9.15,-.65,5.98),1.65)
drum=gear('Return drum',(9.15,-1.24,5.98),.416,12)
return_bob=a.obj('Return weight',location=(9.565,-1.24,5.18))
bob(return_bob)
return_line=strand('Return rope',(9.565,-1.24,5.98),(0,0,-1))
for delta in [-.24,.24]:
    line('Clutch belt',(7.88+delta,-1.07,PZ),(9.15+delta,-1.07,5.98),.039,black)
for f in list(range(647,797))+list(range(913,990)):
    t=tilt(f)
    pose(pot,f,rot=(0,t,0))
    pose(cog,f,rot=(0,t,0))
    pose(pinion,f,rot=(0,-2*t+pi/16,0))
    d=3.68*ease(f,913,988)
    pose(drum,f,rot=(0,d/.416,0))
    pose(return_bob,f,(9.565,-1.24,5.18-d))
    pose(return_line,f,scale=(1,1,.34+d))


a.group('05 | Pour, crema and settling waves')
# Two moving endpoints bound a tapered stream. The last segment drains
# while the kettle is rising. All radial coordinates are inside the cup.
flow=a.tube('Coffee stream',[(0,0,0)]*25,.084,coffee)
points=flow.data.splines[0].points
pool=cyl('Coffee level',(CUP,0,1),1,.046,coffee)
crema=hoop('Crema',(0,0,0),1,.042,foam)
waves=[hoop('Ripple %d'%i,(0,0,0),1,.03,foam) for i in range(3)]
for obj in [pool,crema,*waves]:
    for f in (1,760,761):
        for prop in ('hide_render','hide_viewport'):
            key(obj,prop,f,f<761)
for f in [1,752,753,935,936,1080]:
    flow.hide_render=flow.hide_viewport=f<753 or f>935
    for prop in ['hide_render','hide_viewport']:flow.keyframe_insert(data_path=prop,frame=f)
for f in range(753,936):
    x,y,z=spout(min(f,926))
    first=clamp((f-926)/9)**1.5
    last=clamp((f-753)/8)**1.5
    for i,p in enumerate(points):
        u=first+(last-first)*i/24
        xx=x+(CUP-x)*u-.091*sin(pi*u)
        p.co=(xx,.009*sin(f*.43-u*6)*u,z+(max(1.002,surface(f))-z)*u,1)
        p.radius=(1.23-.56*u+.063*sin(u*13-f*.33))*max(.01,min(1,(f-753)/4,(935-f)/5))
        p.keyframe_insert(data_path='co',frame=f)
        p.keyframe_insert(data_path='radius',frame=f)
for f in range(754,1081):
    z=surface(f)
    radius=.43+.13*clamp((z-1)/.14)+.11*clamp((z-1.14)/.20)+.065*clamp((z-1.34)/.66)
    pose(pool,f,(CUP,0,z-.023),scale=(radius,radius,1))
    pose(crema,f,(CUP,0,z-.009),scale=(radius*.943,radius*.943,1))
    for j,wave in enumerate(waves):
        t=((f-760+j*19)%57)/57
        r=(.05+t*.8)*radius
        fade=ease(f,760,778)*(1-ease(f,935,1064))*sin(pi*t)
        pose(wave,f,(CUP,0,z-.012+.015*fade),scale=(r,r,.58*fade+.01))

# Fluted coffee beans scattered near the jars and on the board.
for i in range(35):
    x=U(7.8,9.7) if i<14 else U(-8.4,-6.4)
    y=U(-2.34,-1.4) if i<14 else U(1.48,2.44)
    bean=a.obj('Bean',location=(x,y,.545))
    bean.rotation_euler.z=U(0,pi)
    for d in [-.044,.044]:
        a.oval('Roast',(d,0,0),(.063,.153,.073),coffee,bean,sides=12)
# A shallow dial above the return weight shows the last part of the cycle.
dial=(9.15,-1.035,5.98)
cyl('Timing dial',dial,.72,.12,ivory,None,'Y')
hoop('Dial bezel',(9.15,-1.103,5.98),.708,.046,brass,ax='Y')
for i in range(24):
    b=i*tau/24
    box('Graduation',(9.15+.608*sin(b),-1.106,5.98+.608*cos(b)),(.026,.02,.118 if i%3==0 else .058),black,.004,rot=(0,b,0))
box('Needle',(0,-.157,.32),(.046,.023,.6),red,.01,drum)
# A brass clevis behind the rail links the escapement to the under-counter cam.
a.tube('Escapement rod',[(BALL,.34,.47),(BALL,.34,3.62),(BALL,-.22,3.62)],.046,brass)
box('Slide bar',(0,.78,0),(.11,.94,.08),steel,.01,gate)
# A dial of brass dots surrounds each tray bolt.
for i in range(12):
    t=i*tau/12
    cyl('Saucer detail',(BALL+.815*sin(t),Y+.815*cos(t),.683),.026,.018,brass)
a.group('06 | Window and camera')
a.world((.25,.31,.43),.49)
a.light('Apricot morning',(-7,3,12),(0,0,1),2400,(1,.71,.47),6)
a.light('Broad fill',(5,-7,10),(2,0,1),1540,(.81,.94,1),7)
a.light('Strip',(-9,-5,6),(-4,0,4),520,(1,.79,.63),4)
a.light('Rim',(7,4,8),(6,0,3),1150,(1,.69,.37),3)
camera(a)
s.camera.data.dof.use_dof=True
s.camera.data.dof.focus_object=s.objects['Follow the handoff']
s.camera.data.dof.aperture_fstop=.62
s.camera.data.dof.aperture_blades=8
a.finish(here.parents[1]/'scenes/the-impossible-machine/the-impossible-machine-generated.blend',hero=841,end=1080,size=(2560,1440),samples=24)
print('Build seconds',round(time.perf_counter()-start,2),len(s.objects),'objects')

