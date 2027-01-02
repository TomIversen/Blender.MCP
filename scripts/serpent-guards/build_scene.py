"""Static Serpent Guard procession. Figures face negative Y in local space."""
from pathlib import Path
import random, sys, time
from math import sin, cos, tau, pi, sqrt
import bpy
from mathutils import Vector as V
start=time.perf_counter()
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent))
from scene_tools import Stage

bpy.ops.wm.read_factory_settings(use_empty=True)
a=Stage('Serpent Guards | The solar court')
s=a.scene
bpy.context.window.scene=s
s.cycles.max_bounces=5
s.cycles.diffuse_bounces=2
s.view_settings.look='AgX - Medium High Contrast'
rng=random.Random(41)
U=rng.uniform
black=a.mat('Blackened steel',(.017,.022,.036),.32,.64)
cloth=a.mat('Indigo weave',(.019,.027,.052),.79,texture=32)
mail=a.mat('Chain mail',(.14,.16,.19),.48,.65,texture=44)
silver=a.mat('Chased silver',(.27,.32,.37),.36,.76,texture=12)
pewter=a.mat('Tempered steel',(.088,.121,.16),.34,.72)
gold=a.mat('Antique gold',(.77,.39,.086),.28,.82)
lightgold=a.mat('Pale gold',(.97,.68,.245),.26,.73)
bronze=a.mat('Staff bronze',(.29,.12,.046),.37,.64)
blue=a.mat('Lapis',(.009,.17,.22),.2,.38)
eye=a.mat('Amber lenses',(1,0,0),.23,.21,1)
a.shader(eye).inputs['Emission Color'].default_value=(1,0,.001032,1)
ember=a.mat('Plasma',(1,.38,.042),.23,.1,4)
root=None

def ball(name,p,d,m,rot=(0,0,0),n=18):
    return a.oval(name,p,d,m,root,rot,n)

def box(name,p,d,m,b=.025,rot=(0,0,0)):
    return a.box(name,p,d,m,b,root,rot)

def rod(name,p,q,r,m,r2=None):
    v=V(q)-V(p)
    o=a.lathe(name,p,[(r,0),(r if r2 is None else r2,v.length)],m,16,parent=root)
    o.rotation_euler=v.to_track_quat('Z','Y').to_euler()
    return o

def trace(name,pts,r,m):
    return a.tube(name,pts,r,m,root)

def band(name,z,x,y,h,m,cx=0,cy=0):
    return a.lathe(name,(cx,cy,z),[(.96,-h/2),(1,-h*.32),(1,h*.32),(.96,h/2)],m,32,parent=root,scale=(x,y))

def shell(name,rows,m,n=32):
    # Each row contains height, half width, half depth and two centre offsets.
    v=[]
    for z,rx,ry,x,y in rows:
        v.extend((x+rx*cos(i*tau/n),y+ry*sin(i*tau/n),z) for i in range(n))
    f=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i)
       for j in range(len(rows)-1) for i in range(n)]
    f.extend([tuple(reversed(range(n))),tuple(range(len(v)-n,len(v)))])
    ob=a.mesh(name,v,f,m,root)
    for p in ob.data.polygons:
        p.use_smooth=p.index<len(f)-2
    return ob

def plate(name,points,y,d,m,edge=.018):
    n=len(points)
    v=[(x,y+off,z) for off in (-d/2,d/2) for x,z in points]
    f=[tuple(range(n)),tuple(reversed(range(n,2*n)))]
    f.extend((i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n))
    return a.bevel(a.mesh(name,v,f,m,root),edge,2)

def head(chief):
    global root
    body=root
    root=a.obj('Cobra helm',parent=body)
    trim=lightgold if chief else gold
    alloy=gold if chief else silver
    # Swept hood with a raised border and fluted, articulated cheeks.
    rows=[(5.96,.48,.32,0,.10),(6.24,.68,.395,0,.12),(6.64,.88,.438,0,.14),
          (7.08,1.02,.45,0,.15),(7.39,1.01,.448,0,.15),(7.63,.88,.414,0,.14),
          (7.82,.62,.365,0,.13),(7.96,.27,.24,0,.09),(7.99,.07,.07,0,.08)]
    rows=[(z,r*1.185,d,x,y) for z,r,d,x,y in rows]
    shell('Hood | back',rows,black)
    for side in [-1,1]:
        path=[(side*r*.966,y-.085,z) for z,r,_,_,y in rows]
        trace('Hood piping',path,.049,alloy)
        for j in range(12):
            t=j/11
            z=6.18+t*1.54
            w=.6+.405*sin((.02+t*.81)*pi)
            if t>.8:w-=.052
            w*=1.18
            pts=[(side*(.36+(w-.36)*k/6),-.312+.326*(k/6)**2,z+.09*(k/6)) for k in range(7)]
            trace('Hood rib',pts,.046,alloy if j%4==0 else silver)
        trace('Temple braid',[(side*x,y,z) for x,y,z in
               [(.45,-.32,6.12),(.65,-.31,6.62),(.93,-.258,7.14),(.936,-.24,7.47),(.67,-.32,7.79),(.23,-.29,7.91)]],.044,trim)
        for j in range(5):
            ball('Stud',(side*(.736+.04*j),-.32,6.72+.13*j),(.036,.037,.036),lightgold,n=10)
    # Flared neck and overlapping ventral plates.
    shell('Throat',[(5.92,.5,.48,0,0),(6.33,.44,.48,0,-.10),(6.87,.45,.48,0,-.18),
                    (7.44,.54,.53,0,-.23),(7.67,.47,.43,0,-.26)],black)
    for i in range(9):
        t=i/8
        z=6.10+1.14*t
        band('Gorget lamella',z,.487-.063*sin(t*pi),.492,.114,alloy if i in (0,7) else pewter,0,-.06-.18*t)
        trace('Throat ridge',[(q*.35,-.603-.16*t+.16*q*q,z+.043*q*q) for q in (-1,-.6,0,.6,1)],.033,silver)
    # Broad blunt snout, stepped lower jaw, black mouth seam.
    shell('Mandible',[(7.01,.27,.31,0,-.57),(7.13,.436,.57,0,-.61),(7.23,.47,.622,0,-.615)],alloy)
    ball('Mouth seam',(0,-.65,7.243),(.49,.659,.084),black)
    shell('Cobra mask',[(7.266,.47,.631,0,-.65),(7.36,.54,.679,0,-.644),
        (7.535,.612,.636,0,-.562),(7.736,.56,.554,0,-.36),(7.89,.36,.42,0,-.184),
        (7.97,.205,.29,0,-.09)],alloy)
    for side in [-1,1]:
        rot=(0,-side*.41,side*.55)
        ball('Eye socket',(side*.385,-1.038,7.52),(.241,.097,.131),black,rot)
        ball('Flame eye',(side*.407,-1.112,7.512),(.139,.05,.046),eye,rot)
        trace('Brow',[(side*x,y,z) for x,y,z in [(.14,-1.221,7.55),(.38,-1.13,7.665),(.58,-.837,7.704),(.636,-.46,7.6)]],.058,trim)
        ball('Nostril',(side*.168,-1.295,7.397),(.046,.034,.058),black,(0,side*.4,0),12)
        trace('Jaw flange',[(side*.12,-1.258,7.21),(side*.403,-1.032,7.2),(side*.512,-.64,7.26),(side*.626,-.43,7.44)],.037,trim)
    trace('Forehead crest',[(0,-1.234,7.48),(0,-1.014,7.71),(0,-.678,7.888),(0,-.365,7.99),(0,.088,8.01)],.078,trim)
    ball('Brow stone',(0,-1.088,7.704),(.084,.073,.161),blue,(.64,0,0))
    root=body

def torso(chief):
    trim=lightgold if chief else gold
    shell('Hauberk',[(3.19,.724,.437,0,0),(3.98,.62,.402,0,0),(4.46,.707,.412,0,0),
          (5.06,.934,.527,0,0),(5.53,1.018,.522,0,0),(5.77,.865,.41,0,0),(6.1,.412,.381,0,0)],mail)
    for i in range(5):
        x=.689+i*.048
        z=4.206+i*.208
        band('Cuirass',z,x,.456+i*.024,.245,pewter)
        trace('Cuirass inlay',[(x*sin(t),-(.456+i*.024)*cos(t),z-.096+.123*abs(sin(t))) for t in [-1.4,-1,-.6,0,.6,1,1.4]],.029,silver)
    for i in range(7):
        t=i/6
        z=5.25+.79*t
        band('Broad collar',z,1.106-.496*t,.649-.169*t,.166,[gold,black,silver,blue,gold,black,silver][i])
        band('Collar welt',z+.04,1.125-.496*t,.66-.169*t,.041,trim)
    for i in range(-8,9):
        t=i*.166
        rod('Collar ray',(.83*sin(t),-.575*cos(t),5.68),(1.11*sin(t),-.662*cos(t),5.25),.029,trim)
    ball('Pectoral',(0,-.663,5.297),(.251,.094,.279),trim)
    ball('Pectoral inset',(0,-.736,5.297),(.178,.064,.198),blue)
    band('Girdle',3.94,.796,.479,.384,black)
    for z in [3.782,4.102]:
        band('Belt edge',z,.804,.496,.067,trim)
    for i in range(22):
        t=i*tau/22
        box('Belt link',(.788*sin(t),-.465*cos(t),3.94),(.149,.075,.224),silver,.018,(0,0,t))
    shell('Pleated kilt',[(2.76,.98,.539,0,0),(3.04,.936,.561,0,0),(3.78,.754,.478,0,0)],cloth)
    for i in range(38):
        t=i*tau/38
        rod('Kilt fold',(.984*sin(t),-.555*cos(t),2.767),(.761*sin(t),-.481*cos(t),3.746),.039,pewter,.034)
    band('Kilt hem',2.797,1.014,.568,.108,gold)
    plate('Apron',[(-.42,3.86),(-.296,2.39),(0,2.16),(.296,2.39),(.42,3.86)],-.567,.187,pewter)
    for q in [-1,1]:
        trace('Apron trim',[(q*.38,-.676,3.82),(q*.273,-.676,2.414),(0,-.676,2.203)],.041,trim)
    for i in range(8):
        z=2.51+i*.144
        trace('Apron chevron',[(-.256,-.673,z+.077),(0,-.686,z),(.256,-.673,z+.077)],.024,silver)
    ball('Buckle',(0,-.636,3.896),(.327,.128,.244),trim)
    ball('Scarab',(0,-.722,3.896),(.19,.093,.164),blue)


def legs(q,x,dy):
    hip=V((q*.462,0,3.27))
    knee=V((x*.91,dy-.118,1.987))
    ankle=V((x,dy,.552))
    rod('Thigh',hip,knee,.39,cloth,.313)
    ball('Knee',knee,(.318,.318,.366),black)
    ball('Knee guard',knee+V((0,-.21,.014)),(.302,.215,.34),pewter)
    ball('Knee boss',knee+V((0,-.393,.043)),(.132,.062,.137),gold)
    shell('Greave',[(.37,.224,.27,x,dy),(.81,.245,.279,x,dy),(1.39,.35,.359,x*.95,dy-.04),
                  (1.774,.329,.341,x*.91,dy-.09),(1.986,.272,.282,x*.91,dy-.12)],pewter)
    for i in range(6):
        t=i/5
        band('Greave band',.722+t*.977,.259+t*.095,.292+t*.082,.085,gold if i in (0,5) else silver,x*(1-.083*t),dy-.091*t)
    trace('Shin ridge',[(x,dy-.25,.633),(x*.947,dy-.408,1.396),(x*.91,dy-.468,1.829)],.057,silver)
    boot=shell('Boot',[(.013,.324,.615,0,-.19),(.206,.341,.63,0,-.19),(.351,.32,.589,0,-.18),
                       (.519,.26,.342,0,-.023),(.718,.237,.282,0,0)],black)
    boot.location=(x,dy,0)
    boot.rotation_euler.z=.17*q
    band('Sole',.073,.351,.64,.146,pewter,x+.035*q,dy-.195).rotation_euler.z=.17*q
    ball('Toe cap',(x+.083*q,dy-.497,.264),(.332,.349,.159),silver,(0,0,.17*q))

def arm(q,hand,bent,chief):
    shoulder=V((q*.988,0,5.44))
    elbow=V((q*(1.193 if bent else 1.226),-.196 if bent else -.034,4.269 if bent else 4.295))
    if chief: elbow=V((q*1.197,-.436,4.245 if q>0 else 4.54))
    rod('Upper sleeve',shoulder,elbow,.335,mail,.26)
    ball('Elbow',elbow,(.28,.279,.287),black)
    for j in range(3):
        ball('Pauldron',(q*(1.115-.064*j),0,5.194+j*.213),(.377+.049*j,.448+.02*j,.255+.034*j),[pewter,black,silver][j],(0,q*.23,0))
        band('Pauldron rim',5.147+j*.211,.389+.045*j,.456+.022*j,.063,gold if j==2 else silver,q*(1.114-.064*j)).rotation_euler.y=.23*q
    rod('Cuff',shoulder.lerp(elbow,.55),shoulder.lerp(elbow,.664),.324,gold)
    rod('Gauntlet',elbow,hand,.274,pewter,.182)
    for j in range(5):
        t=.168+j*.161
        rod('Bracer rings',elbow.lerp(hand,t),elbow.lerp(hand,t+.071),.302-.116*t,gold if j in (0,4) else silver)
    ball('Glove',hand,(.245,.236,.277),black)
    for i in range(4):
        ball('Finger',hand+V((.024*q,-.155,(i-1.5)*.105)),(.196,.105,.069),silver,n=12)
    ball('Thumb',hand+V((-.152*q,-.13,.12)),(.118,.111,.167),pewter,(0,-q*.55,0))

def staff(lo,hi):
    axis=(hi-lo).normalized()
    side=V((axis.z,0,-axis.x))
    front=V((0,-1,0))
    rod('Staff core',lo,hi,.118,bronze)
    for j in [0,.11,.17,.325,.355,.506,.676,.74,.865,.91]:
        p=lo.lerp(hi,j)
        rod('Staff ferrule',p,p+.09*axis,.152,gold)
    rod('Staff foot',lo,lo+.43*axis,.144,black,.196)
    rod('Staff butt',lo+.415*axis,lo+.698*axis,.2,bronze,.108)
    rod('Emitter socket',hi-.51*axis,hi-.079*axis,.124,gold,.239)
    rod('Glow',hi,hi+.721*axis,.118,ember)
    for j in range(4):
        t=j*pi/2+.68
        radial=side*cos(t)+front*sin(t)
        p=hi+radial*.12-.116*axis
        q=hi+radial*.207+.355*axis
        r=hi+radial*.145+.834*axis
        rod('Staff petal',p,q,.103,bronze,.149)
        rod('Staff petal',q,r,.149,bronze,.067)
        trace('Staff channel',[p+.077*radial,q+.134*radial,r+.056*radial],.029,lightgold)
    for i in range(7):
        p=hi-axis*(.49+i*.096)
        rod('Staff grip',p,p+axis*.047,.14,black)

names=['first-prime','west-guard','east-guard','west-sentry','east-sentry']
for i,(x,y,turn,side) in enumerate([(0,0,0,1),(-3.54,1.87,.115,-1),(3.54,1.87,-.115,1),
                                  (-7.53,3.8,.239,-1),(7.53,3.8,-.239,1)]):
    name=names[i]
    a.group(name)
    root=a.obj(name,location=(x,y,0))
    root.rotation_euler.z=turn
    chief=i==0
    head(chief)
    torso(chief)
    for q in [-1,1]:
        legs(q,q*(.732 if chief else (.551 if i<3 else .651)),q*side*[.265,-.129,-.235,.238,.145][i])
    if chief:
        lo,hi=V((1.564,-1.024,.003)),V((-1.61,-1.024,7.309))
    else:
        lo=V((side*1.466,-.747,.004))
        hi=V((side*(1.39 if i<3 else 1.803),-.747,7.315))
    staff(lo,hi)
    for q in [-1,1]:
        hold=chief or q==side
        z=(3.589 if q==1 else 4.916) if chief else [0,4.31,4.13,4.61,4.49][i]
        h=lo.lerp(hi,(z-lo.z)/(hi.z-lo.z)) if hold else V((q*1.107,-.393 if i<3 else -.615,3.312 if i<3 else 3.448))
        arm(q,h,hold,chief)
    if not chief:
        next(ob for ob in a.collection.objects if ob.name.startswith('Cobra helm')).rotation_euler.z=-turn*.6
root=None


a.group('Court | sandstone and basalt')
sand=a.mat('Carved sandstone',(.235,.133,.075),.66,texture=3.3)
basalt=a.mat('Polished basalt',(.048,.061,.092),.28,.28,texture=1.4)
slate=a.mat('Slate',(.061,.085,.123),.46,.34,texture=6)
azure=a.mat('Sanctuary',(.014,.095,.159),.36,.32,.32)
fire=a.mat('Fire',(1,.168,.009),.3,0,6)
hot=a.mat('Flame heart',(1,.59,.069),.3,0,10)
for i in range(-7,8):
    for j in range(-4,6):
        box('Paving',(i*2.16,j*2.16,-.111),(2.15,2.15,.22),basalt,.013)
for r in [4.44,4.55,8.98,9.21]:
    trace('Processional inlay',[(r*cos(t*tau/160),r*sin(t*tau/160),-.018) for t in range(161)],.031,gold)
box('Back wall',(0,10.1,6),(44,.8,20),sand)
box('Sanctum doors',(0,9.57,6),(13.2,.32,15),azure)
for j in range(-12,13):
    box('Door rib',(j*.544,9.37,6),(.045,.086,14),bronze)
for r,m,w in [(5.81,black,.381),(6.2,gold,.063),(5.45,gold,.084),(5.17,blue,.071),(4.91,bronze,.067)]:
    trace('Solar arch',[(r*cos(t*tau/144),8.982,4.38+r*sin(t*tau/144)) for t in range(145)],w,m)
for j in range(54):
    t=j*tau/54
    box('Solar ray',(5.808*sin(t),8.626,4.38+5.808*cos(t)),(.124,.108,.534),gold,.024,(0,t,0))
for q in [-1,1]:
    for i in range(14):
        x=.67+.245*i
        z=6.627+.061*i
        plate('Winged sun',[(q*x,z),(q*(x+.24),z+.054),(q*(x+.65),z+.81),(q*(x+.366),z+.759)],8.979,.18,gold if i%3==0 else pewter)
    for x,y in [(6.7,8.44),(10.83,5.78),(12.62,1.6)]:
        a.lathe('Papyrus pier',(q*x,y,0),[(1.34,0),(1.34,.5),(1.1,.72),(.939,1.04),(.94,9.3),(1.46,10.21),(1.48,13)],sand,24)
        for z in [.59,.89,1.63,1.8,7.74,7.94,8.64,9.27]:
            band('Architectural molding',z,1.067,1.067,.118,bronze if z<1.64 else gold,q*x,y)
        for k in range(9):
            z=2.166+.604*k
            xx=q*x
            box('Cartouche',(xx,y-.949,z),(.515,.057,.56),black)
            if k%3==0:
                trace('Reed sign',[(xx-.158,y-.997,z-.188),(xx+.155,y-.997,z),(xx-.158,y-.997,z+.19)],.037,gold)
                rod('Stem',(xx,y-.997,z-.19),(xx,y-.997,z+.168),.027,gold)
            if k%3==1:
                ball('Sun sign',(xx,y-.997,z+.064),(.135,.047,.135),gold)
                box('Sun bar',(xx,y-.993,z-.14),(.33,.06,.051),gold)
            if k%3==2:
                for dx in [-.134,0,.134]:
                    rod('Water sign',(xx+dx-.035,y-.997,z-.18),(xx+dx+.035,y-.997,z+.17),.034,gold)
    for x,y,h in [(8.57,.53,2.938),(2.11,6.91,3.92),(10.27,6.65,5.21)]:
        x*=q
        a.lathe('Brazier',(x,y,0),[(.641,0),(.641,.26),(.34,.46),(.162,h-.86),(.257,h-.62),(.259,h-.43),(.697,h-.13),(.72,h)],black)
        for z,r in [(.261,.65),(h-.535,.31),(h-.13,.732),(h,.752)]:
            band('Brazier lip',z,r,r,.08,gold,x,y)
        for i in range(18):
            dx,dy=U(-.49,.49),U(-.318,.318)
            H=U(.56,1.59)*(1-.76*abs(dx))
            shell('Flame',[(h-.08,.16,.159,x+dx,y+dy),(h+.27*H,.177,.125,x+dx-.107,y+dy),
                           (h+.66*H,.067,.056,x+dx+.102,y+dy),(h+H,.008,.006,x+dx+U(-.119,.23),y+dy)],fire if i%4 else hot,8)
        a.light('Torch',(x,y,h+.64),(0,0,0),490,(1,.251,.034),.668,'POINT')
ball('Sun disk',(0,8.93,7.113),(1.032,.32,1.032),gold)
ball('Sun core',(0,8.75,7.113),(.771,.211,.771),ember)
a.group('Court | light')
a.world((.068,.115,.227),.31)
a.light('Skylight',(0,2,13),(0,0,2),2050,(.412,.685,1),6)
a.light('Blue rim',(0,7.9,8.44),(0,-1,4),3100,(.094,.495,1),5)
a.light('Key',(-5,-6,9),(0,0,4),1010,(1,.77,.48),5)
a.light('Return',(6,-4,5),(0,1,3),805,(.579,.79,1),4)
a.light('Frontal silk',(0,-9,4),(0,0,4),226,(.874,.82,.73),5)
a.camera((0,-22,3.15),(0,0,4.028),41)
a.finish(here.parents[1]/'scenes/serpent-guards/serpent-guards-generated.blend',size=(2560,1440),samples=44)
print('Build seconds',round(time.perf_counter()-start,2),len(s.objects),'objects')

