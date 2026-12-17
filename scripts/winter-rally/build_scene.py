"""Build a two-lane die-cast winter rally. One unit is about 35 mm on the floor."""
import sys
from pathlib import Path
from math import pi, sin, cos, atan, sqrt
from random import Random
from mathutils import Vector
import bpy

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from scene_tools import Stage, key

t = Stage("Winter Rally")
sc = t.scene
# Preserve the original 24 fps cue times and sample motion twice as often.
def tick(cue):
    return 1 + 2*(cue-1)


END = 384
rng = Random(714)
U = rng.uniform
B, M, T, O = t.box, t.mat, t.tube, t.oval
Z = pi/2
white = M("Warm white", (.94,.89,.74), .29)
black = M("Satin black", (.009,.012,.017), .37)
rubber = M("Tire rubber", (.015,.018,.022), .62, texture=65)
chrome = M("Polished alloy", (.61,.67,.72), .21,.89)
red = M("Cherry enamel", (.66,.009,.015), .22,.34)
green = M("Forest enamel", (.012,.156,.082), .24,.36)
glass = M("Smoked glazing", (.012,.042,.069), .135,.46)
orange = M("Tangerine plastic", (.99,.155,.009), .32)
gold = M("Amber", (1,.39,.026), .25,.33)
lamp = M("Headlamps", (1,.79,.44), .19,.18,1.45)
dust = M("Road salt", (.45,.35,.24), .8)
for mat in [green,red,glass]:
    t.shader(mat).inputs["Coat Weight"].default_value = .55


def disc(name, parent, pos, r, thickness, mat, side=1):
    h = thickness/2
    ob = t.lathe(name,pos,[(r*.92,-h),(r,-.8*h),(r,.8*h),(r*.92,h)],mat,40,parent=parent)
    ob.rotation_euler.x = -side*Z
    return ob


def shell(parent, name, sections, material, edge):
    verts, faces = [], []
    for i,(x,w,b,h) in enumerate(sections):
        verts.extend([(x,-w,b),(x,w,b),(x,w,h),(x,-w,h)])
        if i:
            for j in range(4):
                a,b = 4*i+j,4*i+(j+1)%4
                faces.append((a-4,b-4,b,a))
    faces.extend([(3,2,1,0), tuple(range(len(verts)-4,len(verts)))])
    return t.bevel(t.mesh(name,verts,faces,material,parent),edge,4)


def build_car(suv):
    name = "24   /   Alpine 4x4" if suv else "7   /   Rally GT"
    t.group(name)
    root = t.obj(name)
    body = t.obj("Suspension",parent=root)
    paint = green if suv else red
    r = .246 if suv else .203
    h = .685 if suv else .515
    top = h+(.434 if suv else .336)
    base = .245 if suv else .16
    rear,back,front,nose = (-.91,-.82,.24,.49) if suv else (-.83,-.48,.128,.55)
    B("Floor pan",(0,0,base), (1.87,.74,.089),black,.033,body)
    shell(body,"Die-cast body",[(-1,.446,base,h-.012),(-.79,.48,base,h),
          (.55,.48,base,h),(1,.446,base,h-.036)],paint,.06)
    shell(body,"Glasshouse",[(rear,.409,h-.04,h+.015),(back,.394,h-.04,top),
          (front,.394,h-.04,top),(nose,.409,h-.04,h+.015)],glass,.022)
    B("Roof",((front+back)/2,0,top), (front-back+.1,.82,.056),white if suv else paint,.027,body)
    if suv:
        for y in [-.31,.31]:
            B("Roof rack",(-.24,y,top+.058),(.96,.041,.068),black,.012,body)
        spare = t.obj("Spare tire",parent=body,location=(-.25,0,top+.166))
        spare.rotation_euler.x=Z
        disc("Spare",spare,(0,0,0),r,.165,rubber)
        disc("Steel rim",spare,(0,.087,0),.142,.02,white)
        disc("Hub",spare,(0,.1,0),.067,.03,black)
    else:
        for x,l,z,angle in [(.747,.48,h-.013,.08),(-.174,.6,top+.029,0),(-.89,.173,h-.003,-.06)]:
            B("Ivory racing stripe",(x,0,z),(l,.186,.007),white,.002,body,(0,angle,0))
        B("Front stripe",(.999,0,.345),(.008,.186,.196),white,.002,body)
        B("Spoiler",(-.93,0,h+.109),(.15,1,.04),paint,.014,body,(0,.12,0))
    wheels = []
    for k in [-1,1]:
        for a,b in [(rear,back),(nose,front),(-.368 if suv else -.3,-.368 if suv else -.3)]:
            t.beam("Pillar",(a,k*.403,h-.013),(b,k*.392,top),.048,.033,paint,body)
        if not suv:
            B("Spoiler support",(-.92,.32*k,h+.04),(.063,.028,.118),black,.005,body)
        for z,thick,mat in [(h-.01,.024,chrome),(base+.072,.058,gold if suv else white),(base,.045,black)]:
            B("Side trim",(0,k*.482,z),(1.57,.014,thick),mat,.005,body)
        B("Door handle",(-.223,k*.494,h-.071),(.094,.028,.022),chrome,.009,body)
        B("Mirror",(.343,k*.51,h+.049),(.092,.138,.065),black if suv else paint,.026,body)
        disc("Roundel",body,(0,k*.493,(base+h)/2+.006),.158 if suv else .145,.008,white,k)
        label=t.text("Race number","24" if suv else "7",(0,k*.501,(base+h)/2+.004),.209 if suv else .239,black,body,(Z,0,pi if k>0 else 0))
        label.data.offset=.005
        for x in [-.641,.641]:
            wheel=t.obj("Axle",parent=root,location=(x,k*.437,r))
            wheels.append(wheel)
            disc("Tire",wheel,(0,0,0),r,.182,rubber,k)
            disc("Wheel lip",wheel,(0,k*.093,0),r*.68,.017,chrome,k)
            disc("Wheel well",wheel,(0,k*.104,0),r*.568,.009,black,k)
            # Break rotational symmetry with one contrasting spoke and a tire stripe.
            for i in range(3):
                a=i*2*pi/3
                color = (gold if suv else white) if i==0 else (white if suv else gold)
                B("Spoke",(.32*r*cos(a),k*.11,.32*r*sin(a)),(.53*r,.019,.061),color,.006,wheel,(0,-a,0))
            B("Sidewall stripe",(.802*r,k*.092,0),(.197*r,.009,.057),gold if suv else white,.004,wheel)
            disc("Hub",wheel,(0,k*.121,0),.047,.026,chrome,k)
            if suv:
                for i in range(24):
                    a=i*pi/12
                    B("Tread",(r*cos(a),0,r*sin(a)),(.018,.179,.041),rubber,.005,wheel,(0,-a,0))
            arc=[(x+(r+.029)*cos(i*pi/30),k*.499,r+(r+.029)*sin(i*pi/30)) for i in range(31)]
            T("Wheel arch",arc,.034 if suv else .023,black if suv else paint,body)
            flecks=[]
            for i in range(55):
                a=U(0,pi)
                radius=r+U(.023,.05)
                flecks.append(((x+radius*cos(a),k*.523,r+radius*sin(a)),(U(.002,.008),.004,U(.002,.008))))
            t.balls("Dust on arch",flecks,dust,body,8)
        for i in range(9):
            O("Chipped enamel",(U(-.37,.37),k*.483,h-U(.027,.055)),(.011,.004,.005),chrome,body,sides=8)
        B("Bumper",(k*1.003,0,base+.039),(.106,.967,.099),black,.026,body)
        B("Tail lamp",(-1,k*.316,h-.119),(.037,.18,.094),gold,.014,body)
    B("Plate",(-1.008,0,h-.134),(.027,.309,.102),white,.009,body)
    t.text("Registration","ICE 24" if suv else "GT 07",(-1.024,0,h-.134),.076,black,body,(Z,0,-Z))
    for y in [-.31,.31]:
        B("Tail lens",(-1.023,y,h-.116),(.022,.159,.071),red,.009,body)
        B("Reverse light",(-1.036,y,h-.117),(.006,.065,.036),white,.002,body)
    B("Grille",(1.008,0,h-.154),(.04,.807,.173),black,.017,body)
    for i in range(-4,5):
        B("Intake",(1.032,i*.049,h-.155),(.008,.011,.12),chrome,.003,body)
    for y in [-.332,.332]+([] if suv else [-.182,.182]):
        for x,radius,mat in [(1.035,.085,chrome),(1.055,.066,lamp)]:
            light=disc("Lamp",body,(x,y,h-.153),radius,.034,mat)
            light.rotation_euler=(0,Z,0)
    return root,body,wheels,r


R = 5
exit_s = pi*R


def smooth(x):
    v = min(1,max(0,x))
    return v*v*(3-2*v)


def path(s, offset=0):
    angle = min(pi,max(0,s/R))
    x,y = -(R+offset)*cos(angle),(R+offset)*sin(angle)
    if s<0:
        y=s
    if s>exit_s:
        y=exit_s-s
    bank=.195*smooth(s/3)*smooth((exit_s-s)/3)
    z=.78+4.4*smooth(-s/12)+offset*bank
    return Vector((x,y,z))


def road():
    t.group("Orange raceway")
    for lo,hi,depth in [(-1.56,0,0),(0,1.56,0),(-1.585,-1.51,.079),(1.51,1.585,.079),(-.026,.026,.078)]:
        v,f=[],[]
        for i in range(571):
            s=-16+i*.1
            for w,h in [(lo,-.093),(hi,-.093),(hi,depth),(lo,depth)]:
                v.append(path(s,w)+Vector((0,0,h)))
            if i:
                for j in range(4):
                    a,b=4*i+j,4*i+(j+1)%4
                    f.append((a-4,b-4,b,a))
        t.bevel(t.mesh("Molded lane",v,f,orange),.012,2)


def distance(frame,suv):
    # Accelerate downhill, carry speed around the bend and coast to the finish.
    u=max(0,frame-18)
    s=-14+min(u,36)**2/144
    s+=.5*min(10,max(0,u-36))
    v=min(36,max(0,u-46))
    s+=.5*v-v*v/288+.25*max(0,u-82)
    lead=1.94*smooth((frame-21)/51)-1.44*smooth((frame-82)/34)-2.92*smooth((frame-136)/23)
    return s-lead if suv else s


road()
for suv in [False,True]:
    root,body,wheels,r=build_car(suv)
    travel=[0.0]*4
    prev=None
    lane=.77 if suv else -.77
    for frame in range(1,END+1):
        s=distance(1+(frame-1)/2,suv)
        p=path(s,lane)
        tangent=path(s+.12,lane)-path(s-.12,lane)
        angle=Z-max(0,min(pi,s/R))
        bank=atan(path(s,1).z-path(s).z)
        # On the bend each wheel travels a different radius.
        if prev is not None:
            step=(p-prev).length
            for i,wheel in enumerate(wheels):
                radius=sqrt((R+lane+wheel.location.y)**2+wheel.location.x**2)
                travel[i]+=step+(radius-R-lane)*abs(angle-prev_angle)
        prev,prev_angle=p,angle
        key(root,"location",frame,p)
        key(root,"rotation_euler",frame,(bank,-atan(tangent.z/tangent.xy.length),angle))
        key(body,"rotation_euler",frame,(-.19*bank,0,0))
        for wheel,length in zip(wheels,travel):
            key(wheel,"rotation_euler",frame,(0,length/r,0))

t.group("Living room")
snow=M("Cotton batting",(.82,.9,1),.89,texture=21)
t.shader(snow).inputs["Sheen Weight"].default_value=.55
fir=M("Pine",(.012,.092,.058),.67,texture=16)
wood=M("Birch sticks",(.64,.38,.166),.53,texture=6,stretch=(1,7,3))
card=M("Kraft board",(.395,.185,.075),.78,texture=13)
blue=M("Midnight blue",(.015,.068,.14),.56,texture=14)
foil=M("Crinkled foil",(.59,.76,.91),.23,.87,texture=7)
oak=M("Oak",(.23,.093,.037),.36,texture=3,stretch=(.12,2,1))
for i in range(-16,13):
    B("Floorboard",(0,i*2,-.102),(62,1.996,.2),oak,.012)
for k in [-1,1]:
    B("Wall",(k*24,0,9),(.2,55,20),blue)
    B("Wall",(0,k*29,9),(50,.2,20),blue)
    B("Skirting",(0,k*28.8,1),(50,.3,2),white)

t.group("Christmas tree")
bulbs=[M("Fairy light "+str(i),c,.23,0,7) for i,c in enumerate([(1,.38,.047),(1,.71,.28),(1,.065,.013)])]
for i in range(3):
    lights=[]
    for j in range(74):
        a=U(-pi,pi)
        z=U(.7,12)
        radius=9-z*.24+U(-.6,.6)
        p=(16+radius*cos(a),5+radius*sin(a),z)
        r=U(.048,.137)
        lights.append((p,(r,r,r)))
    t.balls("Fairy lights",lights,bulbs[i],sides=12)
for j in range(10):
    z=1+j*1.1
    r=8.5-j*.25
    t.lathe("Fir skirt",(16,5,z),[(.5,1),(r,0),(r*.75,2),(1,7)],fir,65,.23)
for i in range(44):
    a=U(-pi,pi)
    z=U(1,9)
    r=9.3-z*.23
    O("Bauble",(16+r*cos(a),5+r*sin(a),z),(.45,)*3,red if i%2 else gold)

t.group("Storybooks and starting gate")
for i,mat in enumerate([green,red,blue,card,green,red]):
    book=t.obj("Book",location=(-5,-14.17,i*.846+.423))
    book.rotation_euler.z=U(-.064,.064)
    B("Pages",(0,0,0),(5.07,3.95,.751),white,.05,book)
    for k in [-1,1]:
        B("Cover",(0,0,k*.39),(5.22,4.06,.066),mat,.022,book)
        for x in [1.98,2.12]:
            B("Gilt band",(k*x,.0,0),(.047,4.08,.834),gold,.013,book)
    B("Spine",(0,1.963,0),(5.23,.179,.844),mat,.076,book)
for k in [-1,1]:
    B("Craft stick",(-5+k*1.68,-12.85,6.42),(.219,.113,2.76),wood,.055)
B("Start board",(-5,-12.85,7.44),(3.76,.145,.777),wood,.061)
B("Paper",(-5,-12.764,7.44),(3.56,.03,.643),white,.008)
# Felt pen strokes viewed from down the ramp.
letters=[[(1,1),(.2,1),(0,.85),(.09,.58),(.88,.47),(1,.15),(.8,0),(0,.03)],
         [(0,1),(1,1),(.51,.99),(.51,0)],[(0,0),(.51,1),(1,0),(.8,.39),(.18,.39)],
         [(0,0),(0,1),(.77,1),(1,.86),(.94,.62),(.1,.5),(.38,.51),(1,0)]]
for i,n in enumerate([0,1,2,3,1]):
    T("Marker pen",[(-4.05-.477*i-x*.309-z*.042,-12.739,7.214+.44*z+U(-.014,.014)) for x,z in letters[n]],.03,black)
gate=t.obj("Starting arm",location=(-6.68,-12.63,5.58))
B("Barrier",(1.68,0,0),(3.36,.074,.167),white,.022,gate)
for i in range(10):
    B("Barrier stripe",(.135+i*.334,.0,0),(.14,.08,.168),red,.005,gate,(0,.24,0))
disc("Pivot",gate,(0,.08,0),.118,.08,chrome)
# Lift in front of the sign.
for f,a in [(9,0),(19,Z),(29,Z)]:
    key(gate,"rotation_euler",tick(f),(0,-a,0))
for y in [-10,-7,-4,-1]:
    h=path(y).z-.11
    B("Ramp support",(-5,y,h/2),(3,.21,h),card)

t.group("Ice and bridge")
t.patch("Foil river",(-2,15),(-5.37,-.44),(170,50),lambda x,y:.112+.04*sin(9*x+sin(y*7))+.046*U(-1,1),foil)
for i in range(22):
    B("Deck plank",(5,-1.04-.21*i,.61),(3.69,.2,.14),wood,.015)
for x in [3.265,6.735]:
    for i in range(6):
        y=-1.05-i*.88
        B("Bridge post",(x,y,.738),(.122,.131,1.1),wood)
        B("Red tip",(x,y,1.231),(.135,.14,.17),red)
        O("Snow cap",(x,y,1.335),(.099,.11,.048),snow)
    for z in [.52,1.103]:
        B("Stringer",(x,-3.25,z),(.098,4.61,.097),wood)
    for y in [-1.28,-5.15]:
        B("Pier",(x,y,.324),(.29,.31,.61),card)
for y in [0,-5.91,-14,-17,-20,-23]:
    B("Track riser",(5,y,.339),(2.96,.29,.686),card)
for i in range(13):
    a=i*pi/12
    B("Turn support",(-5*cos(a),5*sin(a),.225),(2.88,.22,.84),wood,.01,None,(0,atan(path(a*R,1).z-path(a*R).z), -a))

t.group("Shoebox pass")
for x in [3.01,6.99]:
    B("Box side",(x,-10,.0+1.405),(.11,7.98,2.81),card)
for y in [-6,-14]:
    for k in [-1,1]:
        B("Portal",(5+k*1.84,y,1.41),(.4,.13,2.82),card)
        B("Red trim",(5+k*1.66,y,1.47),(.111,.152,1.86),red)
        for i in range(5):
            B("White tape",(5+k*1.66,y,.79+i*.347),(.12,.161,.163),white)
    B("Lintel",(5,y,2.62),(3.34,.13,.46),card)
B("Shoebox lid",(5,-10,2.955),(4.28,8.22,.4),blue,.037)
for y in [-5.878,-14.122]:
    t.text("Pass name","FROSTPASS",(5,y,2.96),.269,white,angle=(Z,0,pi if y>-10 else 0))
for i in range(16):
    for j in range(2):
        B("Finish line",(3.59+i*.188,-15.65+.187*j,.784),(.188,.187,.008),black if (i+j)%2 else white,.001)
flag=t.obj("Finish flag",location=(6.67,-15.58,.78))
T("Flagstaff",[(0,0,-.126),(0,0,1.45)],.034,wood,flag)
O("Finial",(0,0,1.45),(.072,)*3,gold,flag)
for i in range(7):
    for j in range(5):
        B("Check",(-.086-.172*i,.081*sin(i*.97),.596+.172*j),(.178,.02,.173),black if (i+j)%2 else white,.003,flag,(0,0,-.437*cos(i*.97)))
for f,a in [(158,0),(162,1.67),(167,1.32),(175,1.58),(190,1.54)]:
    key(flag,"rotation_euler",tick(f),(0,0,a))

t.group("Handmade Alps")
def mountain(x,y,w,h,a):
    root=t.obj("Folded mountain",location=(x,y,0))
    root.rotation_euler.z=a
    for k in [-1,1]:
        verts=[(0,-.53,0),(k*w,.26,0),(0,0,h)]
        for label,v,mat in [("Kraft",verts,card),("Snow paint",[(0,-.012,h),(.354*w*k,.078,h*.646),(.21*w*k,-.091,h*.719),(.169*w*k,-.127,h*.614),(.088*w*k,-.148,h*.7),(0,-.228,h*.575)],snow)]:
            ob=t.mesh(label,v,[tuple(range(len(v)))],mat,root)
            ob.modifiers.new("Card thickness","SOLIDIFY").thickness=.053 if mat==card else .008

mountain(-1.69,1.16,2.14,4.3,.85)
mountain(-2.16,-.24,1.32,2.83,1.19)
for x,y,w,h,a in [(2,9,4,6,0),(-5,10,4,5,0),(11,-7,3,5,-1),(-10,-10,4,6,1),(1,-11,3,4,.4),(8,-11,2,3,-.6)]:
    mountain(x,y,w,h,a)
for x,y in [(7.63,.28),(8.2,2.18),(7,4.13),(5.8,6.65),(1,7.6),(-3,7.8),(-7,3),(-8,-3),(-8,-8),(-8,-13),(-2.23,-14),(-1,-13),(.42,-8.4),(7.92,-6.49),(8.07,-14.1),(2.24,-13.5),(9.3,-15.5),(1,-15.1),(-2.22,1.46)]:
    h=U(1.8,3.94) * (.56 if x==-2.22 else 1)
    t.spruce(x,y,0,h,h*.235,fir,snow,wood)
for x,y,z,rx,ry in [(8,2,.17,1.3,3),(7,-12,.16,.9,6),(2.65,-11,.16,.68,6),(-1.8,.4,.14,1.2,1.62),
                   (-7.6,-6,.16,1,7),(-2.52,-6,.12,.8,5),(-2,8,.18,9,1.5),(4.9,-10,3.14,1.92,3.72),
                   (8,-6.2,.12,4,.56),(8,-.53,.13,1.3,.51),(2.33,-.22,.06,.8,.32),(2,-6,.1,1,.45)]:
    clumps=[]
    for j in range(57):
        a=U(0,2*pi)
        d=sqrt(U(0,1))
        clumps.append(((x+rx*d*cos(a),y+ry*d*sin(a),z+U(-.08,.18)),(U(.34,.73),U(.28,.62),U(.19,.55))))
    drift=t.balls("Cotton drifts",clumps,snow,sides=12)
    if x==2.33:
        drift.scale.z=.32
        drift.location.y=.25

t.group("Lights along the mantel")
for i in range(3):
    positions=[]
    for j in range(21):
        x=-19+j*1.42
        p=(x,-19-i*.44,6.88+i*1.08+.54*sin(x*.58+i))
        positions.append(p)
        O("Globe",p,(.106,)*3,bulbs[(i+j)%3],sides=12)
    T("Flex",positions,.016,black)
for i in range(28):
    y=U(-2,13)
    O("Tree light",(U(7.78,9.21),y,U(1.54,3.48)),(.076,)*3,bulbs[i%2],sides=12)
for x in [-7.06,-3]:
    t.spruce(x,-15.3,5.08,1.98,.47,fir,snow,wood)
    t.balls("Loose cotton",[((x+U(-.21,.21),U(-15.78,-13.3),5.08),(.31,.42,U(.11,.32))) for i in range(18)],snow)

for i in range(7):
    y=-17.4-i*1.14
    t.spruce(U(8.12,10.8),y,0,U(2.09,4.24),.82,fir,snow,wood)
    t.balls("Snow bank",[((U(7.1,8.8),y+U(-.6,.6),.19),(.66,.64,U(.29,.79))) for j in range(9)],snow)
    for j in range(5):
        O("Globe",(U(10,13),y+U(-.4,.4),U(1.4,5.6)),(.093,)*3,bulbs[j%3],sides=12)

t.group("December light")
t.world((.29,.42,.67),.44)
t.light("Window",(5,-2,12),(1,0,0),1900,(.66,.82,1),9)
t.light("Softbox",(-3,4,7),(4,1,1),980,(1,.72,.49),6)
t.light("Tree bounce",(9,4,4),(4,1,1),680,(1,.44,.11),4)
t.light("Fairy light on foil",(4,-5.2,1.8),(2,-2,.1),65,(1,.42,.09),1.4)
t.light("Reading lamp",(1,-14,9),(-4,-10,2),1450,(1,.68,.4),6)
t.light("Finish bounce",(7,-20,5),(5,-15,1),650,(.76,.87,1),4)
t.light("Fireplace",(4,-23,4),(5,-20,1),370,(1,.58,.2),4)
sc.view_settings.look="AgX - Medium High Contrast"
sc.cycles.max_bounces=4

t.group("Cinematography")
cam=t.camera((0,0,0),(1,0,0),35,focus=(1,0,0))
for frame in range(1,END+1):
    f=1+(frame-1)/2
    s=distance(f,False)
    car=path(s,-.77)
    mid=(car+path(distance(f,True),.77))/2
    if f<53:
        pos=Vector((-1.66,mid.y+6.6,mid.z+2.35))
        target=mid+Vector((0,.23,1.02-.62*smooth((f-18)/15)))
        lens,stop=35,.45
    elif f<93:
        pos=Vector((-10+.30*(f-53),11,10.3))
        target=mid*.73+Vector((0,.38,.56))
        lens,stop=30,.95
    elif f<114:
        entry=smooth((103-f)/10)
        exit_turn=smooth((f-103)/11)
        pos=Vector((-.5-1.17*entry,3.72+.68*entry-2.22*exit_turn,1.015))
        target=mid+Vector((0,-1.21+.66*entry+.81*exit_turn,.41))
        lens,stop=25.5-6.5*entry+4.5*exit_turn,.46
    elif f<141:
        pos=Vector((.59,-.52,4.44))
        target=Vector((5,max(-5.34,mid.y-.65),1.22))
        lens,stop=26+.33*(f-114),.54
    else:
        follow=smooth((f-160)/36)
        pos=Vector((-1.26,-21.66-2.18*follow,2.16))
        target=Vector((5,-15.18-7.3*follow,1.596-.34*follow))
        lens,stop=39-3*follow,.56
    rot=(target-pos).to_track_quat("-Z","Y").to_euler()
    key(cam,"location",frame,pos)
    key(cam,"rotation_euler",frame,rot)
    key(cam.data,"lens",frame,lens)
    key(cam.data.dof,"aperture_fstop",frame,stop)
    focus=(car-pos).dot((target-pos).normalized()) if f<141 else (target-pos).length
    key(cam.data.dof,"focus_distance",frame,focus)
for f,label in [(1,"Grid"),(53,"Descent"),(93,"Inside line"),(103,"Still"),(114,"Ice"),(141,"Photo finish")]:
    sc.timeline_markers.new(label,frame=tick(f))
sc.render.use_persistent_data=True
t.finish(ROOT/"scenes/winter-rally/winter-rally-generated.blend",hero=tick(103),end=END,size=(1920,1080),samples=64,fps=48)
