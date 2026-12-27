"""Discovery One in Profile."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from flight_tools import *

scene=start(__file__,'Discovery One in Profile',20,(.008,.012,.023))
chalk=paint('Porcelain',(.73,.725,.68),.22)
ash=paint('Grey enamel',(.46,.48,.49))
ivory=paint('Warm white',(.63,.62,.56))
silver=paint('Aluminium',(.49,.52,.57),.68)
dark=paint('Carbon',(.028,.038,.049))
steel=paint('Brushed titanium',(.13,.15,.17))
brass=paint('Bronze',(.55,.36,.16),.69)
lightbox=paint('Bridge lights',(1,.66,.31),0,3.5)
panel=paint('Cool glass',(.49,.78,1),0,2.3)
red=paint('Position light',(.96,.018,.004),0,5)
group('01   Discovery • command module')
ship=pivot('Discovery One')
attach(ship)
ball(O,6.97,steel,'Pressure sphere',80)
# Longitude zero faces the bow. Each panel sits on the spherical shell.
def xyz(a,b,r):
    return V((-cos(a)*cos(b),sin(a)*cos(b),sin(b)))*r
def tile(a,b,c,d,r,m,name='Ceramic tile'):
    rows=[]
    for i in range(6):
        u=a+(b-a)*i/5
        rows.append([xyz(u,t,w) for t,w in [(c,6.94),(c,r),(d,r),(d,6.94)]])
    solid(name,rows,m)
for j in range(-9,10):
    c=(j-.5)*pi/19
    d=(j+.5)*pi/19
    n=max(12,round(44*cos(j*pi/19)))
    for i in range(n):
        a=(i+.5*(j%2))*tau/n
        gap=pi/n-.0014
        tile(a-gap,a+gap,c+.0012,d-.0012,7+rand(0,.021),pick([ivory,chalk,chalk,chalk,ash]))
        if i%4==0 and abs(j)<7:
            tile(a-.022,a+.022,c+.02,c+.057,7.031,ash if j%2 else silver)
for j in range(-8,9):
    a=.064*j
    tile(a-.032,a+.032,.159,.321,7.065,dark,'Bridge recess')
    tile(a-.029,a+.029,.195,.272,7.085,lightbox if j%4 else panel,'Illuminated pane')
    tile(a-.032,a+.032,.283,.31,7.091,steel)
    tile(a-.032,a+.032,.146,.158,7.087,silver)
for s in [-1,1]:
    tile(s*.578-.024,s*.578+.024,.198,.27,7.086,red)
    for j in range(11):
        a=s*(.69+j*.034)
        tile(a-.008,a+.008,.125,.255,7.036,steel)
    for i in range(7):
        a=s*(.9+i*.064)
        tile(a-.022,a+.022,-.14,-.1,7.041,dark)
        tile(a-.018,a+.018,-.133,-.107,7.052,panel)
for i in [-1,0,1]:
    d=xyz(.405*i,-.223,1)
    c=d*6.81
    rod(c,c+d*.29,1.33,steel,64)
    rim(c+d*.24,d,1.33,.15,.16,chalk)
    rim(c+d*.24,d,1.16,.08,.12,dark)
    rod(c+d*.24,c+d*.345,1.06,ivory,48)
    rim(c+d*.34,d,.76,.04,.04,ash)
    rod(c+d*.31,c+d*.39,.22,steel)
    for j in range(8):
        u=d.cross(Z).normalized()
        t=u*cos(j*tau/8)+d.cross(u)*sin(j*tau/8)
        rod(c+d*.365+t*.23,c+d*.365+t*1.04,.022,ash)
for y in [-1,1]:
    rim((0,6.9*y,0),Y*y,.91,.19,.23,steel)
    rod((0,6.94*y,0),(0,7.1*y,0),.66,ash,36)
group('02   Transfer tunnel')
lathe('Collar',O,X,[(5.1,4.46),(6,4.26),(7.3,3.45),(10,2.41),(12,1.42)],ivory,48)
for i in range(11):
    rim((6.9+i*.45,0,0),X,3.86-i*.203,.45,.17,steel if i%4==0 else silver)
rod((10,0,0),(105,0,0),.72,dark,24)
for s in [-1,1]:
    for t in [-1,1]:
        rod((9,s*.65,t*.65),(104,s*.65,t*.65),.136,silver)
for j in range(25):
    x=12.5+3.36*j
    group(f'03   Cargo {j+1:02d}')
    rim((x-1.6,0,0),X,1.15,.5,.21,steel)
    for k in range(3):
        a=k*tau/3+pi/6
        d=V((0,cos(a),sin(a)))
        attach(ship)
        unit=pivot('Pod',X*x+d*1.34)
        unit.rotation_euler.x=a
        attach(unit)
        box(O,2.93,1.5,1.7,pick([ivory,chalk,ash]),b=.199,name='Container')
        box((0,.765,0),2.57,.08,1.32,steel,b=.037)
        for i in range(3):
            box(((i-1)*.84,.82,0),.77,.106,1.23,pick([ivory,ash,chalk]),b=.046)
        for s in [-1,1]:
            box((s*1.22,0,0),.097,1.78,1.76,silver,b=.045)
            box((s*.83,.88,.25),.33,.035,.32,steel)
            box((s*.83,.904,.25),.24,.02,.21,brass if j%6==1 else ivory)
            rod((s*1.55,-.4,-.87),(s*1.55,.53,.77),.058,steel)
        if j%5==0:
            for i in range(5):
                box((-.21+i*.106,.883,0),.048,.03,.83,steel)
    attach(ship)
group('04   Communications')
rod((38,0,1),(38,0,5.2),.38,steel)
for x in [35,41]:
    beam((x,0,2),(38,0,5),.25,.26,ivory)
for s in [-1,0,1]:
    q=V((38+s*2.67,0,5))
    d=V((-.28,-.62,.69)).normalized()
    r=2 if not s else 1.12
    rod((38,0,4),q,.14,ash)
    lathe('Reflector',q,d,[(-.21,.06),(.08,r*.65),(.55,r),(.63,r),(.17,r*.65),(0,.05)],chalk,48,False)
    rod(q,q+d*1.2,.07,steel)
    rod(q+d*1.19,q+d*1.34,.14,brass)
group('05   Reactor')
lathe('Shield',O,X,[(94,1.6),(97,3.6),(99,4.12),(105,4.12),(108,3.35)],ivory,24)
for j in range(10):
    rim((99+j*.64,0,0),X,4.22,.24,.16,steel)
for j in range(3):
    a=j*tau/3
    c=V((106,2.25*sin(a),2.25*cos(a)))
    lathe('Engine',c,X,[(0,2.05),(3,1.7),(4,1.36),(7,1.91)],steel,24)
    for i in range(9):
        rim(c+X*i*.5,X,2.14-i*.083,.26,.21,ash)
attach()
stars(15500)
group('06   Terminator')
world=planet('Ochre world',(139,133,-104),125,[(.22,.063,.037),(.91,.56,.31)],(.55,.27,.14))
# Night hemisphere toward the command module, sunlight along the far limb.
mat=world.data.materials[0]
shader(mat).inputs['Specular IOR Level'].default_value=.015
shader(mat).inputs['Roughness'].default_value=.95
nt=mat.node_tree
normal=nt.nodes.new('ShaderNodeNewGeometry')
normal.location=(-1410,720)
dot=nt.nodes.new('ShaderNodeVectorMath')
dot.operation='DOT_PRODUCT'
dot.location=(-1130,770)
dot.inputs[1].default_value=(.93,.28,.32)
nt.links.new(normal.outputs['Normal'],dot.inputs[0])
mask=nt.nodes.new('ShaderNodeMapRange')
mask.location=(-880,720)
mask.inputs[1].default_value=-.19
mask.inputs[2].default_value=.21
mask.inputs[3].default_value=.013
nt.links.new(dot.outputs['Value'],mask.inputs[0])
shade=nt.nodes.new('ShaderNodeMixRGB')
shade.location=(-190,655)
shade.blend_type='MULTIPLY'
shade.inputs[0].default_value=1
color=shader(mat).inputs['Base Color']
nt.links.new(color.links[0].from_socket,shade.inputs[1])
nt.links.new(mask.outputs[0],shade.inputs[2])
nt.links.new(shade.outputs[0],color)
light('Sun',(-48,14,64),O,4.2,(1,.86,.68),.036,'SUN')
light('Void fill',(-23,-40,16),O,.83,(.46,.63,1),.28,'SUN')
light('Horizon',(14,45,-15),O,3.9,(.31,.55,1),.15,'SUN')
cam=camera((-31,-28,15),(16,0,0),34)
cam.name='Tracking camera'
# A wide establishing arc leads into the return pass along the spine.
for f,c,target,lens in [
    (1,(-31,-28,15),(16,0,0),34),
    (98,(-6,-38,14),(31,0,0),37),
    (181,(37,-23,9),(41,0,1),39),
    (238,(51,-13,5),(36,0,1.5),31),
    (325,(26,-10,4),(12,0,0),38),
    (400,(-2,-17,4),(-3,0,1),36),
    (480,(-17,-4,3),(-6,0,1),46)]:
    aim(cam,c,target)
    key(cam,'location',f)
    key(cam,'rotation_euler',f)
    cam.data.lens=lens
    key(cam.data,'lens',f)
save(cam)
