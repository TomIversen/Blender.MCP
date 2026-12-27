"""Serenity at a Desert Outpost."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from flight_tools import *

scene=start(__file__,'Serenity at a Desert Outpost',12,(.12,.16,.29))
iron=worn('Burnished iron',(.17,.185,.19))
steel=paint('Platinum',(.37,.4,.43),.71)
ash=worn('Pewter',(.39,.405,.41))
clay=worn('Rusted plating',(.48,.215,.094))
cream=worn('Old enamel',(.64,.59,.45))
black=paint('Insets',(.014,.019,.026))
ochre=worn('Rescue yellow',(.9,.48,.061))
blue=paint('Reactor',(.12,.63,1),.22,3)
bridge=paint('Amber glass',(1,.46,.14),.31,2)
hot=paint('Tail core',(1,.34,.018),.14,8)
lightning=paint('Strip light',(1,.78,.23),.12,5)
red=paint('Running light',(1,.022,.005),.08,6)
def body(name,stations,m,n=16):
    return solid(name,[[ (w*cos(j*tau/n),y,z-h*sin(j*tau/n)) for j in range(n)] for y,z,w,h in stations],m,.046)
group('01   Firefly • cargo deck')
ship=pivot('Serenity')
attach(ship)
body('Cargo hold',[(-8,0,1.24,1.03),(-6,0,2.33,1.74),(-3,0,3.34,2.23),(1,0,3.61,2.47),(4,.35,3.09,2.12),(6,1,2.24,1.64)],iron,12)
box((0,-2,-1.21),4.4,10,1.93,ash,b=.5)
for i in range(10):
    box((0,-6.6+i,-2.08),4.12,.65,.44,iron,b=.1)
for s in [-1,1]:
    for j in range(9):
        x=2.51+.64*sin(j*.35)
        box((s*x,-5+j,.06),.55,.88,2.19,pick([iron,ash,steel]),b=.14)
        box((s*(x+.3),-5+j,.06),.12,.64,.56,black)
        if j%2:
            box((s*(x+.37),-5+j,.06),.06,.46,.18,bridge)
    beam((s*1.78,-6,1),(s*3,1,1.33),.4,.47,clay)
    for k in range(5):
        beam((s*2.4,-4+k*1.3,-1.2),(s*1.6,-3+k*1.3,1.74),.25,.24,cream)

group('02   Raised neck')
body('Neck',[(-12.6,5.18,1.16,.72),(-9.6,4.28,1.12,1.01),(-7.1,2.64,1.46,1.17),(-4,1.81,1.56,1.16),(-1,1.72,1.12,.96)],ash,12)
for j in range(12):
    y=-10+j*.58
    z=4.6-.56*(y+10) if y<-7 else 2.92-.24*(y+7)
    box((0,y,z+.81),2.05,.37,.27,iron,b=.057,slope=-.33)
for s in [-1,1]:
    for j in range(3):
        pts=[(s*1.04,-11,4.65+j*.21),(s*1.14,-9.4,3.94+j*.21),(s*1.41,-6.76,2.38+j*.21),(s*1.48,-3,1.32+j*.21)]
        for a,b in zip(pts,pts[1:]):
            rod(a,b,.105,clay if j else steel)
body('Flight deck',[(-15,4.86,.76,.45),(-14,5.22,1.6,1.12),(-12.12,5.48,1.95,1.43),(-10.46,5.08,1.38,1.16),(-9.8,4.56,1,1)],iron,10)
body('Bridge glazing',[(-14.88,5.08,.9,.27),(-13.42,5.73,1.86,.74),(-11.96,5.8,1.99,.83),(-10.69,5.46,1.51,.65)],bridge,10)
for s in [-1,1]:
    for i in range(5):
        y=-14+i*.76
        x=s*(1.49+.51*sin(i*.85))
        beam((x,y,5.2),(x*.78,y+.21,6.55),.17,.15,iron)
    rod((s*1.58,-14,5.12),(s*1.88,-11.73,5.48),.174,steel)
    rod((s*.93,-12,6.47),(s*1.12,-11.4,7.65),.047,steel)
    ball((s*1.12,-11.4,7.65),.087,red,n=8)
box((0,-12.39,6.49),2.48,2.93,.42,ash,b=.18)
box((0,-12.28,6.76),1.74,1.52,.22,steel,b=.07)

group('03   Firefly drive')
q=V((0,0,1.07))
lathe('Reactor shell',q,Y,[(1,2),(3.2,2.9),(5.4,3.32),(7.55,3.24),(9.54,2.53),(10.65,1.68)],iron,32)
for y,r in [(3.4,3.05),(4.93,3.34),(6.54,3.41),(8.3,3.12),(9.7,2.52),(10.48,1.98)]:
    rim(q+Y*y,Y,r,.24,.23,steel)
for i in range(24):
    a=tau*i/24
    d=V((cos(a),0,sin(a)))
    pts=[q+Y*y+d*r for y,r in [(2,2.5),(4.8,3.29),(6.68,3.31),(8.41,2.98),(10.49,1.88)]]
    for j,(a1,a2) in enumerate(zip(pts,pts[1:])):
        beam(a1,a2,.31,.24,ash if i%3 else clay)
        if j>1:
            rod(a1+d*.13,a2+d*.11,.061,hot if i%3==0 else ochre)
    rod(q+Y*10.56+d*1.79,q+Y*11.24+d*1.24,.114,iron)
lathe('Firefly core',q,Y,[(10.39,1.65),(11,1.44),(11.47,.93),(11.59,.48)],hot,64)
for y,r in [(10.86,1.56),(11.27,1.23),(11.48,.94)]:
    rim(q+Y*y,Y,r,.17,.075,clay)
rod(q+Y*11.56,q+Y*11.62,.58,lightning,48)
light('Ignition',q+Y*12,q,390,(1,.24,.034),2)
pods=[]
feet=[]
for s,side in [(-1,'Port'),(1,'Starboard')]:
    group('04   '+side+' strut')
    attach(ship)
    solid('Wing',[[ (s*x,y,z+dz) for y,dz in [(a,-h),(b,-h),(b,h),(a,h)]][::s] for x,a,b,z,h in [(1.85,-4,2,.53,.78),(4,-3,1,.92,.58),(7.92,-2,.44,.51,.46)]],ash,.13)
    for j in range(4):
        beam((s*2.6,-3+j*1.21,1.21),(s*7.93,-1.92+j*.7,1),.23,.27,iron)
    rod((s*5.45,-.65,.5),(s*8.7,-.65,.5),.77,steel,24)
    engine=pivot(side+' tilt',(s*8.25,-.65,.51))
    pods.append(engine)
    attach(engine)
    lathe('Vector pod',O,Y,[(-3.7,1.06),(-3.4,1.48),(-2.5,1.64),(-.6,1.53),(1,1.27),(1.77,1.04),(3.13,1.19)],ash,24)
    for j,(y,r) in enumerate([(-3.52,1.49),(-2.51,1.72),(-1.6,1.65),(-.55,1.6),(.42,1.47),(1.17,1.33),(1.92,1.23),(2.42,1.24),(2.99,1.27)]):
        rim(Y*y,Y,r,.25,.23,ochre if j in [2,6] else iron)
    for j in range(16):
        a=j*tau/16
        d=X*cos(a)+Z*sin(a)
        rod(-Y*2.38+d*1.64,Y*.93+d*1.33,.087,steel if j%3 else clay)
        rod(Y*1.6+d*1.12,Y*3.23+d*1.23,.081,iron)
    rod(-Y*3.73,-Y*3.63,1.13,black,32)
    rod(Y*3.12,Y*3.27,1.12,black,32)
    for r in [.59,.87,1.04]:
        rim(Y*3.25,Y,r,.084,.09,blue)
    rod(Y*3.24,Y*3.39,.38,steel,24)
    rod(X*s*1.28,X*s*1.81,.82,iron,32)
    rim(X*s*1.79,X*s,.72,.14,.11,ochre)
    rod(X*s*1.82,X*s*1.97,.45,steel,24)
    light('Exhaust',Y*3.48,Y*8,200,(.16,.55,1),1.8)
    attach(ship)
    for y in [-4.3,3.3]:
        g=pivot('Landing arm',(s*1.92,y,-1.02))
        attach(g)
        feet.append(g)
        for j in [-1,1]:
            rod((0,j*.57,0),(s*1.46,j*.34,-2.77),.17,steel)
            rod((0,j*.57,0),(s*.94,j*.43,-1.74),.29,iron)
        box((s*1.46,0,-2.79),1.21,2.28,.38,iron,b=.14)
        box((s*1.46,0,-2.56),.86,1.32,.23,ochre,b=.09)
        attach(ship)
attach()
group('05   Dusty outpost')
sand=worn('Clay dust',(.45,.183,.072))
shader(sand).inputs['Metallic'].default_value=0
shader(sand).inputs['Roughness'].default_value=.95
box((0,0,-.19),300,300,.38,sand)
for i in range(180):
    x,y=rand(-24,25),rand(-25,24)
    if abs(x)<11 and abs(y)<11:
        continue
    r=rand(.02,.215)
    ball((x,y,0),r,pick([clay,iron,sand]),'Scree',6)
for i in range(34):
    a=rand(.25,1.83)
    r=rand(48,103)
    w=rand(3,13)
    h=rand(3,12)
    lathe('Mesa',(-cos(a)*r,-sin(a)*r,0),Z,[(-1,w*2.2),(h*.31,w*1.25),(h*.91,w),(h,w*.87)],pick([clay,sand,iron]),9)
for i in range(5):
    x,y=10+i*1.2,-9+i*3.06
    box((x,y,.72),2.19,1.5,.28,iron,b=.08)
    for j in [-1,1]:
        for k in [-1,1]:
            rod((x+j*.72,y+k*.69,.38),(x+j*.72,y+k*.92,.38),.38,black,20)
            rod((x+j*.72,y+k*.92,.38),(x+j*.72,y+k*.94,.38),.18,ash)
        box((x+j*.48,y,1.37),.88,1.31,1.05,pick([cream,clay,ochre]),b=.08)
        for k in [-1,1]:
            box((x+j*.48,y+k*.43,1.37),.92,.091,1.09,iron)
    rod((x+1,y,.63),(x+2.15,y,.54),.06,steel)
for x,y in [(-21,-12),(-23,-1),(-26,7),(9,-28)]:
    box((x,y,2.14),8,8,4.3,clay,b=.28)
    box((x,y,4.36),9,9,.35,iron)
    for j in range(8):
        box((x+j*.79-2.76,y+4.02,2.6),.57,.11,.92,bridge)
    rod((x,y,4),(x,y,9),.079,iron)
    ball((x,y,9),.125,red,n=8)
for i in range(5):
    for s in [-1,1]:
        box((s*12.5,-11+i*5.5,.051),.62,.64,.117,iron)
        box((s*12.5,-11+i*5.5,.136),.42,.42,.07,lightning)
for j in range(18):
    box((-18+j*2,13,.012),1.34,.17,.024,cream)
for x,y in [(-16,-10),(-16,7),(6,-17)]:
    rod((x,y,0),(x,y,6.48),.084,iron)
    for s in [-1,1]:
        box((x+s*.34,y,6.37),.64,.44,.48,iron)
        box((x+s*.34,y+.24,6.35),.49,.077,.29,lightning)
group('06   Dusk')
sky=paint('Copper sky',(.001,.001,.001),0,1)
nt=sky.node_tree
tex=nt.nodes.new('ShaderNodeTexCoord')
tex.location=(-950,260)
sep=nt.nodes.new('ShaderNodeSeparateXYZ')
sep.location=(-725,250)
nt.links.new(tex.outputs['Generated'],sep.inputs[0])
ramp=nt.nodes.new('ShaderNodeValToRGB')
ramp.location=(-470,250)
nt.links.new(sep.outputs['Z'],ramp.inputs[0])
e=ramp.color_ramp.elements
e[0].position=.17
e[0].color=(5,1.22,.29,1)
e[1].position=.53
e[1].color=(.045,.056,.19,1)
e.new(.31).color=(.92,.25,.26,1)
nt.links.new(ramp.outputs[0],shader(sky).inputs['Emission Color'])
backdrop=box((-125,-125,74),450,.5,206,sky,-pi/4)
backdrop.visible_shadow=False
sun=paint('Sun',(1,.45,.12),0,29)
rod((-96,-59,15),(-97,-59.5,15),4.6,sun,72)
light('Last sunlight',(-96,-59,15),O,6.2,(1,.46,.16),.084,'SUN')
light('Softbox',(15,9,22),(0,0,5),4400,(.6,.78,1),18)
light('Apron',(4,17,3),(0,1,6),1400,(1,.54,.22),12)
dust=[]
for i in range(5):
    o=vapor(O,(1,1,1),(.9,.44,.16),2.6,'Downwash')
    dust.append(o)
group('07   Camera')
cam=camera((31,31,11),(0,0,5),43)
def motion(f,t):
    tilt=ease((t-.04)/.37)
    rise=ease((t-.34)/.61)
    ship.location=(0,-1.4*rise,4+5.95*rise)
    key(ship,'location',f)
    for pod in pods:
        pod.rotation_euler.x=-pi*.5*tilt
        key(pod,'rotation_euler',f)
    for g in feet:
        g.rotation_euler.x=-1.23*ease((t-.59)/.38)
        key(g,'rotation_euler',f)
    for i,o in enumerate(dust):
        k=ease((t-.23-.036*i)/.51)
        s=(-1)**i
        o.location=(s*(6+k*(6+i*1.64)),(i-2)*3,1.06*k)
        o.scale=(.01+9*k,.01+6*k,.01+(2.4+i*.23)*k)
        key(o,'location',f)
        key(o,'scale',f)
    aim(cam,(33-18*rise,28+11*rise,8.5-2.4*rise),(0,-.8,5+4.37*rise))
    key(cam,'location',f)
    key(cam,'rotation_euler',f)
animate(motion)
save(ship)
