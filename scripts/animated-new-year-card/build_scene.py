"""Animated New Year Card. One unit represents 2.5 cm on the table."""
import sys
from pathlib import Path
here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent))
import flight_tools as ft
from flight_tools import *

scene = start(__file__, 'Animated New Year Card', 30, (.051,.071,.139))
scene.unit_settings.scale_length = .025
scene.cycles.max_bounces = 5
scene.cycles.transmission_bounces = 4
scene.render.resolution_x, scene.render.resolution_y = 3840,2160
scene.view_settings.look = 'AgX - Medium High Contrast'
scene.render.film_transparent = False
scene.cycles.samples = 24
scene.cycles.sample_clamp_indirect = 4
font = bpy.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf')
font.pack()

def paper(name,c):
    m=worn(name,c)
    shader(m).inputs['Metallic'].default_value=.025
    shader(m).inputs['Roughness'].default_value=.68
    return m

def flat(name,coords,y,depth,m):
    # Cut a paper silhouette from an outline in the XZ plane.
    if sum(x*b-z*a for (x,z),(a,b) in zip(coords,coords[1:]+coords[:1])) < 0:
        coords=coords[::-1]
    return solid(name,[[(x,v,z) for x,z in coords] for v in (y+depth/2,y-depth/2)],m)

def star(x,y,z,r,m,points=4,horizontal=False):
    def point(i):
        a=i*pi/points
        d=r*(.29 if i%2 else 1)
        return x+d*sin(a),z+d*cos(a)
    if horizontal:
        pts=[(a,y+b-z,z) for a,b in map(point,range(2*points))]
        return solid('Foil star',[pts[::-1],[(u,v,w+.009) for u,v,w in pts[::-1]]],m)
    return flat('Foil star',[point(i) for i in range(2*points)],y,.012,m)

def stroke(name,points,width,m):
    data=bpy.data.curves.new(name,'CURVE')
    data.dimensions='3D'
    data.bevel_depth=width
    data.bevel_resolution=2
    s=data.splines.new('POLY')
    s.points.add(len(points)-1)
    for p,v in zip(s.points,points):
        p.co=(*v,1)
    data.materials.append(m)
    return obj(name,data)

def keys(o,prop,pairs):
    for f,val in pairs:
        setattr(o,prop,val)
        key(o,prop,f)
    return o

def scale(o,pairs):
    return keys(o,'scale',[(f,(k,)*3) for f,k in pairs])

def hinge(name,c,begin,end):
    root=pivot(name,c)
    keys(root,'rotation_euler',[(begin,(pi/2,0,0)),(end,(0,0,0))])
    attach(root)
    return root

navy=paper('Midnight linen',(.014,.045,.117))
blue=paper('Prussian blue',(.029,.16,.26))
red=paper('Vermilion',(.78,.042,.022))
berry=paper('Cranberry',(.45,.018,.045))
white=paper('Snow paper',(.98,.96,.84))
ice=paper('Blue shadows',(.37,.66,.86))
teal=paper('Petrol',(.018,.35,.39))
pine=paper('Spruce',(.012,.135,.115))
ochre=paper('Marigold',(.94,.39,.049))
slate=paper('Roof slate',(.022,.054,.092))
wood=paper('Cedar',(.27,.085,.027))
black=paint('Ink',(.009,.012,.027),.1)
gold=paint('Burnished brass',(.94,.49,.095),.82)
shader(gold).inputs['Roughness'].default_value=.235
leaf=paint('Illuminated leaf',(1,.61,.15),.63,.66)
lightbulb=paint('Honey glass',(1,.39,.059),.05,4)
ivory=paint('Starlight',(1,.81,.43),.12,2.3)
group('01  •  The writing table')
oak=worn('Oiled dark oak',(.21,.068,.023))
nt=oak.node_tree
noise=next(n for n in nt.nodes if n.type=='TEX_NOISE')
noise.inputs['Scale'].default_value=1.7
noise.inputs['Distortion'].default_value=1.4
stretch=nt.nodes.new('ShaderNodeVectorMath')
stretch.operation='MULTIPLY'
stretch.inputs[1].default_value=(.053,1,2)
nt.links.new(next(n for n in nt.nodes if n.type=='TEX_COORD').outputs['Object'],stretch.inputs[0])
nt.links.new(stretch.outputs[0],noise.inputs[0])
for j in range(-4,12):
    box((0,j*4-.35,-.46),100,3.997,.43,oak,b=.035,name='Oak plank')
box((0,24,10),100,1,36,navy)
for i in range(65):
    ball((rand(-24,24),rand(12,22),rand(.3,13)),rand(.028,.13),pick([lightbulb,ivory]),'Fairy light',7)
env=pivot('Invitation',(-9.7,-3.9,-.22))
env.rotation_euler.z=.31
attach(env)
box(O,3.8,2.9,.041,white,b=.02)
stroke('Envelope seam',[(-1.9,1.43,.03),(0,-.23,.03),(1.9,1.43,.03)],.013,gold)
rod((0,0,.03),(0,0,.11),.38,berry,36)
star(0,0,.11,.28,leaf,5,True)
attach()
for x,y,h in [(-9.6,1.3,4.6),(-11.3,3.4,6.25),(10.8,4,3.6)]:
    lathe('Brass candleholder',(x,y,-.24),Z,[(0,1),(.1,1),(.19,.56),(.27,.63),(.32,.48),(.56,.27),(.78,.68),(.91,.69)],gold)
    rod((x,y,.6),(x,y,h),.45,white,48)
    rod((x,y,h),(x,y,h+.19),.02,black)
    lathe('Flame',(x,y,h),Z,[(.07,.015),(.19,.12),(.31,.095),(.69,.006)],lightbulb)
    l=light('Candle',(x,y,h+.3),O,80,(1,.43,.11),1,'POINT')
    l.data.shadow_soft_size=.4
    keys(l.data,'energy',[(f,rand(61,97)) for f in range(1,726,8)])
glass=paint('Crystal',(.95,.98,1),0)
shader(glass).inputs['Transmission Weight'].default_value=1
shader(glass).inputs['Roughness'].default_value=.047
for x,y in [(9.68,-2),(11.6,.7)]:
    lathe('Flute',(x,y,-.24),Z,[(0,.92),(.065,.92),(.16,.19),(.32,.084),(2.2,.084),(2.5,.33),(2.8,.58),(3.5,.72),(6,.73),(6,.687),(3.5,.68),(2.84,.49),(2.6,.22)],glass,64)
    cider=paint('Apple cider',(1,.42,.054),.15)
    shader(cider).inputs['Transmission Weight'].default_value=.78
    lathe('Cider',(x,y,0),Z,[(2.45,.26),(2.65,.49),(3.3,.66),(4.44,.67)],cider)
    for i in range(35):
        ball((x+rand(-.38,.38),y+rand(-.27,.27),rand(2.86,4.19)),rand(.012,.039),ivory,n=5)
for s in [-1,1]:
    pts=[]
    for i in range(151):
        t=i/150
        pts.append([(s*(7.1+5*t+.53*sin(6*pi*t)), -6.42+1.76*t+.47*cos(6*pi*t)+d*cos(t*11),.11+.19*sin(6*pi*t)+d*sin(t*11)) for d in [-.108,.108]])
    ribbon=bpy.data.meshes.new('Foil')
    ribbon.from_pydata([v for row in pts for v in row],[],[(k,k+1,k+3,k+2) for k in range(0,300,2)])
    ribbon.materials.append(gold)
    obj('Curled ribbon',ribbon)
    for i in range(35):
        star(s*rand(7.99,12),rand(-7,3),-.231,rand(.04,.18),pick([leaf,teal,red]),5,True)

group('02  •  Bookcloth and inscription')
box((0,-1.5,-.12),16,9,.23,navy,b=.085,name='Lower cover')
box((0,-1.5,-.043),15.94,8.94,.03,gold)
for x in [-7.79,7.79]:
    box((x,-1.5,0),.028,8.64,.014,leaf)
for y in [-5.8,-3.8,2.8]:
    box((0,y,0),15.6,.027,.014,leaf)
greeting=label('Happy New Year 2027',(0,-4.78,.004),1.29,leaf,(0,0,0))
greeting.name='Greeting'
greeting.data.font=font
greeting.scale.y=1.16
greeting.data.shear=.14
greeting.data.extrude=.013
greeting.data.bevel_depth=.006
for s in (-1,1):
    for i in range(3):
        star(s*(6.07+i*.53),-4.84,.002,[.13,.34,.13][i],leaf,4,True)
    for dy in [-.36,.36]:
        box((s*6.57,-4.84+dy,.005),1.65,.02,.015,gold)
box((0,3,.132),16,.108,.394,navy,b=.035,name='Cloth spine')
open_frame=186
cover=hinge('Cover hinge',(0,3,.32),73,open_frame)
cx,cz=-4.73,4.32
sky=paper('Indigo velvet',(.015,.028,.114))
# Radial sectors meet the rectangular cover edges at the corners.
angles=sorted([tau*j/128 for j in range(128)]+[__import__('math').atan2(z-cz,x-cx)%tau for z in (0,9) for x in (-8,8)])
inside,outside=[],[]
for a in angles:
    u,v=cos(a),sin(a)
    d=min((8-cx if u>0 else -8-cx)/u if abs(u)>1e-7 else 100,
          (9-cz if v>0 else -cz)/v if abs(v)>1e-7 else 100)
    inside.append((cx+.68*u,cz+.68*v))
    outside.append((cx+d*u,cz+d*v))
for i in range(len(angles)):
    flat('Die cut',[inside[i-1],outside[i-1],outside[i],inside[i]],0,.113,sky)
group('04  •  Midnight tower')
attach()
bank=hinge('Quayside fold',(0,1.86,.074),114,open_frame)
tower=pivot('Harbor clock',(0,.36,0))
attach(cover)
enamel=paint('Cream enamel',(.95,.77,.443),.14,.36)
rod((cx,-.0565,cz),(cx,0,cz),.681,sky,128,'Window lining')
for side in [-1,1]:
    attach(cover)
    y=side*.063
    for x in [-7.84,7.84]:
        box((x,y,4.5),.02,.018,8.68,leaf)
    for z in [.16,8.84]:
        box((0,y,z),15.7,.018,.02,leaf)
    for i in range(134):
        x,z=rand(-7.68,7.68),rand(.32,8.66)
        if (x-cx)**2+(z-cz)**2>1.1:
            star(x,y,z,rand(.022,.103),pick([gold,leaf,ivory]))
    # The outside dial remains in the window. Its matching face rises with the town.
    attach(tower if side<0 else cover)
    rod((cx,0,cz),(cx,.075*side,cz),.679,enamel,80,'Harbor dial' if side<0 else 'Cover dial')
    rim((cx,y,cz),side*Y,.78,.106,.036,gold)
    if side<0:
        continue
    for i in range(32):
        a=tau*i/32
        p=V((cx,y,cz))
        d=V((cos(a),0,sin(a)))
        beam(p+d*.82,p+d*(1.15 if i%4==0 else .93),.021,.019,leaf)
for arm in range(7):
    pts=[]
    for i in range(5):
        a=arm*tau/7+i*.195
        radius=.53+.43*i
        p=(2.28+radius*sin(a),.079,4.38+radius*cos(a))
        pts.append(p)
        star(*p,.045+.037*i,leaf)
    stroke('Constellation',pts,.009,gold)
star(2.28,.08,4.38,.427,leaf,8)
hands=[]
for s in [-1,1]:
    face=tower if s<0 else cover
    attach(face)
    for i in range(60):
        a=tau*i/60
        p=V((cx,s*.082,cz))
        d=V((cos(a),0,sin(a)))
        beam(p+d*.62,p+d*(.49 if i%5==0 else .568),.032 if i%5==0 else .012,.012,black)
    for i,roman in enumerate(['XII','III','VI','IX']):
        a=i*pi/2
        numeral=label(roman,(cx+.383*sin(a),s*.079,cz-s*.383*cos(a)),.124,black,(pi/2 if s<0 else -pi/2,0,0))
        numeral.data.font=font
    for length,angle in [(.36,0),(.54,.105*s)]:
        hand=pivot('Clock hand',(cx,s*(.086+.024*length),cz))
        attach(hand)
        box((0,0,length*.43),.055,.019,length*1.14,black)
        keys(hand,'rotation_euler',[(229,(0,angle+(pi if s>0 else 0),0)),(241,(0,pi if s>0 else 0,0))])
        hands.append(hand)
        attach(face)
    rod((cx,.083*s,cz),(cx,.122*s,cz),.075,gold,24)
attach()

group('03  •  Cut mountains')
for j,(y,m) in enumerate([(2.81,blue),(2.52,teal)]):
    # Each successive leaf starts later but reaches vertical with the cover.
    # Allow for the snow appliqués between the two folded sheets.
    ridge=hinge('Ridge '+str(j),(0,y,.156-j*.043),83+13*j,open_frame)
    heights=[3.3,4.9,3.8,3,2.2,3.7,2.3,2.9,2.1,3.65,2.7,4.4,3.3,4.85,3.8]
    outline=[(-7.72+i*15.44/14,h*(1-.28*j)+rand(-.33,.32)) for i,h in enumerate(heights)]
    flat('Fjord ridge',[(-7.72,0)]+outline+[(7.72,0)],0,.022,m)
    for i,((x,z),(u,h)) in enumerate(zip(outline,outline[1:])):
        flat('Snow line',[(x,z),(u,h),(u,h-.063),(u-.34,h*.7+z*.3-.21),(u-.51,h*.54+z*.46-.107),(x+.28,z*.75+h*.25-.31),(x,z-.063)],-.019,.013,ice if not j else white)
    attach()
group('04  •  Tower facade')
attach(tower)
# One continuous facade with a fixed copper spire on the same folding leaf.
half=.86
top=5.16
box((cx,.026,top/2),2*half,.052,top,ochre,name='Clock tower')
for side in [-1,1]:
    box((cx+side*(half-.04),-.018,top/2),.08,.036,top,white)
for z in [.83,1.65,2.54,3.49]:
    box((cx,-.018,z),2*half,.036,.074,white)
    for dx in [-.36,.36]:
        box((cx+dx,-.018,z-.44),.31,.036,.49,navy)
        box((cx+dx,-.043,z-.44),.213,.016,.404,lightbulb)
        box((cx+dx,-.055,z-.44),.026,.012,.404,navy)
        box((cx+dx,-.055,z-.44),.213,.012,.026,navy)
        box((cx+dx,-.04,z-.7),.36,.08,.04,white)
spire=pivot('Fixed spire',(cx,.026,top))
attach(spire)
flat('Copper spire',[(-half,0),(0,1.72),(half,0)],0,.054,teal)
for side in [-1,1]:
    beam((side*.82,-.041,0),(0,-.041,1.72),.064,.044,white)
    beam((side*.36,-.038,0),(0,-.038,1.68),.021,.018,leaf)
box((0,-.036,0),2*half,.08,.076,white)
star(0,0,1.82,.207,leaf,5)
attach()
group('05  •  Snow on the waterfront')
attach(bank)
flat('Shore',[(-7.68,0),(7.68,0),(7.68,.43),(3,.29),(-3,.42),(-7.68,.36)],0,.044,white)
def tree(x,y,z,h):
    box((x,y,z+.16*h),.065,.038,.32*h,wood)
    for j in range(3):
        w=h*(.248-j*.051)
        a=z+h*(.13+j*.232)
        flat('Spruce',[(x-w,a),(x,a+h*.43),(x+w,a)],y-.018*j,.024,pine)
        flat('Snow',[(x-w*.83,a+h*.089),(x,a+h*.43),(x+w*.83,a+h*.089),(x+.021,a+h*.165)],y-.018*j-.018,.011,white)
for i in range(30):
    x=-7.33+.506*i
    tree(x,.15,.24,rand(.97,2.46) if abs(x)>5.5 else rand(.84,1.74))
for i,(x,w,h,m) in enumerate([(-6.47,1.45,1.28,red),(-4.76,1.34,1.11,teal),(-3.11,1.35,1.61,berry),(-1.56,1.31,1.08,ochre),(.18,1.54,1.33,white),(2.02,1.63,1.12,red),(3.86,1.48,1.72,ochre),(5.4,1.23,1.16,teal),(6.71,1.13,1.5,red)]):
    y=-.1
    flat('Painted boathouse',[(x-w/2,.24),(x+w/2,.24),(x+w/2,h),(x,h+.61),(x-w/2,h)],y,.084,m)
    for j in range(11):
        box((x+(j-5)*w/11,y-.045,(h+.26)/2),.011,.012,h-.26,m)
    for s in [-1,1]:
        beam((x+s*(w/2+.12),y-.07,h-.05),(x,y-.07,h+.69),.105,.19,slate)
        beam((x+s*(w/2+.12),y-.07,h+.027),(x,y-.07,h+.76),.089,.22,white)
        box((x+s*(w/2-.051),y-.057,(h+.22)/2),.069,.05,h-.22,white)
        u=x+s*w*.302
        box((u,y-.054,h-.38),.31,.053,.42,slate)
        box((u,y-.09,h-.38),.25,.021,.36,lightbulb)
        box((u,y-.11,h-.38),.024,.017,.37,wood)
        box((u,y-.11,h-.38),.25,.017,.026,wood)
    for j in range(13):
        u=w*(j-6)/12
        ball((x+u,y-.173,h+.592-abs(u)*1.22/w),.023,lightbulb,n=5)
    box((x,y-.069,.55),.29,.06,.61,blue)
    box((x,y-.086,h+.174),.24,.028,.217,lightbulb)
    box((x+.36,y,h+.42),.16,.13,.6,wood)
    box((x+.36,y,h+.739),.22,.18,.075,white)
    box((x,y-.073,.236),w+.08,.24,.09,white)
    for u in [x-w*.4,x,x+w*.4]:
        box((u,y-.093,.115),.092,.084,.23,wood)
keys(bank,'scale',[(114,(1,.023,1)),(open_frame,(1,1,1))])
attach()
group('06  •  Silver fjord and ferry')
water=paint('Hammered foil',(.018,.17,.264),.69)
shader(water).inputs['Roughness'].default_value=.177
vs,fs=[],[]
for i in range(125):
    for j in range(97):
        x=-7.67+j*15.34/96
        y=-3.61+6.49*i/124
        vs.append((x,y,.02+.007*sin(y*32+x*1.8)+.004*sin(y*57-x*4)+rand(-.003,.003)))
        k=len(vs)-1
        if i*j: fs.append((k-98,k-97,k,k-1))
mesh=bpy.data.meshes.new('Crimped silver')
mesh.from_pydata(vs,[],fs)
mesh.materials.append(water)
obj('Fjord',mesh)
for j in range(135):
    x=rand(-7.31,7.31)
    box((x,rand(-3.53,1.46),.036),rand(.047,.41),.015,.006,pick([teal,blue,ice,navy]))
def unfold(name,c,start):
    p=pivot(name,c)
    keys(p,'scale',[(start,(.03,.08,.022)),(start+39,(1,1,1))])
    attach(p)
    return p
ferry=unfold('Evening ferry',(-2.4,-.28,.044),133)
keys(ferry,'location',[(192,(-2.4,-.28,.044)),(720,(4.63,-.28,.044))])
flat('Hull',[(-.96,0),(.82,0),(1.15,.33),(-1.05,.33)],0,.51,white)
box((0,-.26,.133),1.895,.027,.072,red)
box((-.048,0,.492),1.46,.432,.37,white)
box((-.048,0,.693),1.62,.51,.064,navy)
for i in range(6):
    box((i*.22-.6,-.224,.515),.144,.026,.144,lightbulb)
box((.28,0,.827),.51,.36,.22,white)
box((.28,-.184,.839),.42,.027,.123,blue)
box((.28,0,.965),.61,.42,.053,red)
rod((-.43,0,.712),(-.43,0,1.09),.12,red)
rod((-.43,0,1.04),(-.43,0,1.147),.124,black)
rod((0,0,.7),(0,0,1.39),.017,gold)
ball((0,0,1.4),.056,ivory,n=8)
for s in [-1,1]:
    for j in range(4):
        beam((-.87,.226*s,.019),(-1.71-j*.23,s*(.32+j*.104),.019),.028,.021,white)
attach()
group('07  •  The last crossing')
quay=unfold('Snow pier',(-4.82,-2.91,.037),138)
box((0,0,.116),5.3,1.24,.224,wood,b=.04)
for i in range(22):
    box((i*.238-2.5,0,.24),.235,1.235,.04,ochre)
box((0,0,.29),5.27,1.26,.082,white,b=.03)
for x in [-2.5,-1.35,0,1.37,2.51]:
    rod((x,.52,.17),(x,.52,.91),.075,wood)
    ball((x,.52,.94),.098,white,n=8)
rod((-2.5,.52,.8),(2.51,.52,.8),.025,gold)
rim((-1.94,.39,.677),Y,.317,.123,.103,red)
for a in range(4):
    beam((-1.94+.181*sin(a*pi/2),.377,.677+.181*cos(a*pi/2)),(-1.94+.331*sin(a*pi/2),.377,.677+.331*cos(a*pi/2)),.102,.075,white)
box((1.43,0,.498),.81,.72,.342,wood)
for z in [.377,.599]:
    box((1.43,-.367,z),.81,.049,.046,gold)
def sleeve(side,coat,wearer):
    # Both shoulders rotate the same length of sleeve and the same mitten.
    hand=(side*.118,-.578,0)
    rod(O,(side*.118,-.558,0),.105,coat,name=wearer+' sleeve mesh')
    ball(hand,.111,ochre,wearer+' mitten',n=10)
    return hand

def person(x,z,k,coat,child):
    p=pivot('Child' if child else 'Lantern keeper',(x,-.06,z))
    attach(p)
    p.scale=(k,)*3
    p.rotation_euler.z=1.05
    for s in [-1,1]:
        rod((s*.134,0,.1),(s*.134,0,.52),.089,navy)
        box((s*.134,-.038,.087),.183,.317,.175,black,b=.051)
    lathe('Wool coat',O,Z,[(.37,.305),(.91,.239),(1.03,.169)],coat,24)
    rod((0,0,.94),(0,0,1.082),.261,ochre)
    ball((0,0,1.29),.273,paint('Beech',(.84,.41,.184),.05),n=16)
    ball((0,-.264,1.305),.054,wood,n=8)
    for s in [-1,1]:
        ball((.115*s,-.246,1.352),.022,black,n=6)
    ball((0,0,1.478),.264,coat,n=16)
    rod((0,0,1.389),(0,0,1.493),.29,white)
    ball((0,0,1.776),.113,white,n=9)
    side=1 if child else -1
    resting=pivot('Resting sleeve' if child else 'Keeper sleeve',(-side*.218,0,.89))
    attach(resting)
    wearer='Boy' if child else 'Keeper'
    resting.rotation_euler.x=1.24
    sleeve(-side,coat,wearer)
    attach(p)
    arm=pivot('Pointing sleeve' if child else 'Lantern arm',(side*.218,0,.89))
    attach(arm)
    hand=sleeve(side,coat,wearer)
    if child:
        keys(arm,'rotation_euler',[(300,(1.24,0,0)),(321,(-.88,0,0)),(457,(-.63,0,0)),(611,(-.59,0,0))])
        keys(p,'rotation_euler',[(229,(0,0,.97)),(317,(0,0,1.34)),(436,(0,0,1.05)),(588,(0,0,1.26))])
    else:
        attach(pivot('Lantern grip',hand))
        rod(O,(0,0,-.196),.016,gold)
        box((0,0,-.25),.195,.195,.252,lightbulb)
        for h in [-.11,-.39]:
            box((0,0,h),.254,.254,.052,black)
        light('Lantern',(0,-.15,-.25),O,6,(1,.45,.12),1,'POINT')
    attach(quay)
person(.356,.331,1.21,teal,False)
person(1.42,.67,.89,red,True)
attach()


group('08  •  Midnight fireworks')
ruby=(1,.025,.056)
aqua=(.01,.88,1)
mint=(.035,1,.37)
pink=(1,.061,.51)
violet=(.425,.048,1)
amber=(1,.46,.041)
sapphire=(.051,.26,1)
def burst(name,f,x,z,r,c,style='peony',life=72):
    y=1.31
    root=pivot(name,(x,y,z))
    attach(root)
    emit=paint(name+' • foil',c,.1,5)
    hot=paint(name+' • tips',c,.1,15)
    for m,power in [(emit,4),(hot,17)]:
        keys(shader(m).inputs['Alpha'],'default_value',[(f,1),(f+life-28,1),(f+life-1,0)])
        keys(shader(m).inputs['Emission Strength'],'default_value',
             [(f,power*2),(f+17,power),(f+life-23,power*.63),(f+life,0)])
    verts,faces,ids=[],[],[]
    def quad(a,b,c,d,idx):
        n=len(verts)
        verts.extend([a,b,c,d])
        faces.append((n,n+1,n+2,n+3))
        ids.append(idx)
    def dot(p,d):
        quad(p-X*d,p+Z*d*1.43,p+X*d,p-Z*d*1.43,1)
    willow=style=='willow'
    count={'willow':61,'ring':40,'spiral':65,'fan':26,'star':5}.get(style,49)
    for j in range(count):
        a=j*tau/count
        if style=='fan': a=(j/count-.5)*2.41
        if style=='spiral': a*=2.65
        radius=r*(1 if style in ('star','ring') else .27+.73*j/count if style=='spiral' else rand(.59,1.04))
        vel=V((sin(a),rand(-.28,.28),cos(a)))*radius
        if willow: vel.z=rand(.48,1.18)*r
        sag=rand(.85,1.47)*r if willow else .164*r
        def path(t):
            return vel*t+V((.081*t*t,0,-sag*t**(3.1 if willow else 2)))
        steps=29 if willow else 17
        for k in range(steps):
            t=k/steps
            p=path(t)
            b=path(t+1/steps)
            w=V((b.z-p.z,0,p.x-b.x)).normalized()*rand(.006,.016)*(.28+t)
            if style not in ('ring','spiral') and t>.12 and (t<.66 or rand(0,1)>.34):
                quad(p-w,p+w,b+w*.72,b-w*.72,0)
            if t>.43 and rand(0,1)<.27 and style not in ('spiral','ring'):
                dot(p+V((rand(-.082,.082),0,rand(-.092,.092))),rand(.008,.027))
        dot(path(1),rand(.026,.065) if style!='star' else .116)
    if style in ('peony','willow'):
        for i in range(37):
            a=tau*i/37
            d=X*cos(a)+Z*sin(a)
            w=(Z*cos(a)-X*sin(a))*.009
            tip=d*(.069+(.171 if i%3 else .29)*r)
            quad(-w,w,tip+w*.14,tip-w*.14,1)
            dot(tip,.017)
    data=bpy.data.meshes.new(name)
    data.from_pydata(verts,[],faces)
    for m in [emit,hot]: data.materials.append(m)
    data.polygons.foreach_set('material_index',ids)
    obj(name+' • trails',data)
    if style=='star':
        star(0,0,0,.35,hot,5)
    scale(root,[(f-1,0),(f,.015),(f+13,.65),(f+32,1),(f+life-1,1.19),(f+life,0)])
    keys(root,'location',[(f,(x,y,z)),(f+31,(x+.05,y,z-.153)),(f+life,(x+.51,y,z-1.41))])
    attach()
    # Broken strokes of colored light on the crimped foil.
    glint=pivot(name+' • water',(x,-.77,.04))
    attach(glint)
    for j in range(24):
        dx=.39*sin(3.97*j)*cos(2.29*j)
        box((dx,-2.29+j*.181,0),.034+.28*sin(j*2.7)**2,.021,.004,emit)
    scale(glint,[(f-1,0),(f+14,.94),(f+life-21,.71),(f+life,0)])
    attach()
    flash=light(name+' • reflection',(x,.62,z-.21),O,0,c,1,'POINT')
    flash.data.shadow_soft_size=1.06
    keys(flash.data,'energy',[(f-1,0),(f+3,143),(f+19,54),(f+life,0)])
    spark=pivot(name+' • fuse',(x,y,1.95))
    attach(spark)
    for k in range(10):
        ball((.03*sin(k*4),0,-k*.105),.056*(1-k*.088),lightbulb,n=5)
    scale(spark,[(f-23,0),(f-22,.23),(f-12,1),(f-1,.29),(f,0)])
    keys(spark,'location',[(f-23,(x-.4,y,1.39)),(f,(x,y,z))])
    attach()
burst('Ruby peony',287,-.8,5.82,1.94,ruby)
burst('Turquoise halo',319,-.32,5.58,1.49,aqua,'ring')
burst('Emerald fan',362,3.81,3.25,2.79,mint,'fan')
burst('Orchid spiral',393,.39,5.12,2.36,violet,'spiral')
burst('Rose',433,-2.11,5.93,1.39,pink)
burst('Bluebells',469,4.18,5.4,1.74,aqua)
burst('Sapphire crown',547,-1.44,6.63,1.98,sapphire,'peony',97)
burst('Gold willow',561,2.33,5.73,2.18,amber,'willow',99)
burst('Coral',577,5.55,5.46,1.43,(1,.069,.089))
burst('Sea glass',584,-.12,4.38,1.21,mint,'ring')
burst('Silver star',637,3.81,5.38,1.91,(.88,.91,1),'star',79)

group('09  •  Studio')
light('Softbox',(-5,-6,13),O,1530,(1,.74,.48),8)
light('Frost',(8,-2,10),O,1080,(.37,.59,1),7)
light('Paper edge',(-1,5,11),O,1390,(.64,.75,1),6)
light('Gold bounce',(0,-11,4),O,450,(1,.61,.24),6)
cam=camera((0,-26,13),(0,0,3),49)
cam.data.dof.use_dof=True
cam.data.dof.aperture_fstop=.88
for f,c,t,lens in [
    (1,(-3.9,-5.77,4.04),(-4.73,-1.32,.24),79),
    (72,(1.1,-16,17),(0,-1.45,.2),39),
    (119,(2.4,-23,16),(0,-1,2.68),39),
    (193,(1.6,-27,13),(0,0,3.23),41),
    (243,(-3.96,-12,3.06),(-4.14,1,3.57),30),
    (316,(-3.66,-15.1,3.18),(-1.06,1,3.84),34),
    (406,(-.7,-15.4,4.3),(.71,1,3.91),33),
    (474,(3.34,-13.3,6.7),(1.19,.56,3.5),37),
    (538,(4.5,-19,10),(0,-1,2.32),41),
    (601,(2.18,-27.8,13.4),(0,-.13,3.25),42),
    (720,(2.18,-27.8,13.4),(0,-.13,3.25),42)]:
    aim(cam,c,t)
    key(cam,'location',f)
    key(cam,'rotation_euler',f)
    cam.data.lens=lens
    key(cam.data,'lens',f)
    cam.data.dof.focus_distance=(V(c)-V(t)).length
    key(cam.data.dof,'focus_distance',f)
for f,title in [(1,'Eleven fifty-nine'),(73,'Open'),(193,'Harbor'),(241,'Midnight'),(265,'First spark'),(287,'Ruby burst'),(301,'Boy reacts'),(321,'Pointing'),(414,'Spiral'),(601,'Greeting'),(664,'Silver star')]:
    scene.timeline_markers.new(title,frame=f)
exec((here.parent/'animated-christmas-card'/'compositor.py').read_text())
nodes=scene.compositing_node_group.nodes
nodes['Film Grain'].inputs['Factor'].default_value=.15
next(n for n in nodes if n.type=='GLARE').inputs['Strength'].default_value=.49
scene.frame_set(601)
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            sp=area.spaces.active
            sp.region_3d.view_perspective='CAMERA'
            sp.overlay.show_overlays=False
            sp.shading.color_type='MATERIAL'
            sp.shading.light='STUDIO'
            sp.shading.show_cavity=True
bpy.ops.wm.save_as_mainfile(filepath=str(ft.out),compress=True)
