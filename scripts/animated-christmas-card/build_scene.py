"""First animated paper maquette. One scene unit represents ten centimetres."""
import sys
from pathlib import Path
import bpy
from math import pi,cos,sin
from random import Random
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scene_tools import Stage,key

t=Stage("Animated Christmas Card")
scene=t.scene
# Start model
scene.unit_settings.system="METRIC"
scene.unit_settings.scale_length=.1
rng=Random(24)
snow=t.mat("Ivory stock",(.87,.92,1),.83)
pine=t.mat("Evergreen",(.012,.119,.092))
ink=t.mat("Prussian blue",(.009,.025,.092))
gold=t.mat("Gilt",(.98,.513,.108),.27,.74,.15)
red=t.mat("Vermilion",(.61,.048,.028),.24,.32)
berry=t.mat("Cranberry",(.26,.009,.019))
ochre=t.mat("Honey",(.84,.36,.068))
blue=t.mat("Fjord",(.042,.21,.32))
ice=t.mat("Skating ice",(.174,.499,.72),.18,.31)
warm=t.mat("Window light",(1,.431,.074),.34,0,4)
star=t.mat("Starlight",(1,.75,.33),.25,0,3)
oak=t.mat("Dark oak",(.168,.059,.024),.47,texture=4,stretch=(.21,9,3))
t.world((.13,.18,.38),.32)
t.group("01 Hearth")
for i in range(-7,8):
    t.box("Plank",(0,i*.847,-.158),(30,.844,.15),oak,.009)
t.box("Runner",(.15,0,-.078),(3.34,11,.015),berry,.006)
for x in [-1.45,-1.4,1.7,1.75]:
    t.box("Thread",(x,0,-.069),(.012,11,.003),gold,.001)
t.box("Room",(0,5,3),(28,.15,9),oak)
for i in range(58):
    r=rng.uniform(.018,.067)
    t.oval("Fairy light",(rng.uniform(-6,6),4.78,rng.uniform(.12,4)),(r,r,r),rng.choice([warm,star]),sides=8)
for x,y,h in [(-2.65,.59,1.63),(-3.58,1.42,1.2)]:
    t.lathe("Brass holder",(x,y,-.08),[(.4,0),(.41,.044),(.28,.098),(.16,.153),(.27,.2)],gold,48)
    t.lathe("Wax",(x,y,.1),[(.21,0),(.21,h-.05),(.2,h),(.08,h-.036)],snow,48)
    t.lathe("Flame",(x,y,h+.09),[(.024,0),(.064,.086),(.009,.27)],star)
    t.light("Candle",(x,y,h+.28),(0,0,0),12,(1,.37,.083),.12,"POINT")
for x,y,r,m in [(2.54,.67,.43,red),(2.98,-.03,.27,gold),(-2.63,-.61,.29,berry)]:
    t.oval("Bauble",(x,y,r-.074),(r,r,r),m,sides=40)
    t.lathe("Crown",(x,y,2*r-.085),[(.078,0),(.07,.077)],gold)
    t.tube("Loop",[(x+.047*cos(j*pi/12),y,2*r+.03+.06*sin(j*pi/12)) for j in range(25)],.008,gold)

def shape(name,points,y,mat,parent,depth=.009):
    obj=t.mesh(name,[(x,y,z) for x,z in points],[tuple(range(len(points)))],mat,parent)
    solid=obj.modifiers.new("Card stock","SOLIDIFY")
    solid.thickness=depth
    return obj

def sparkle(x,y,z,r,mat,parent,n=5):
    shape("Star",[(x+r*(1 if i%2==0 else .43)*cos(pi/2+i*pi/n),z+r*(1 if i%2==0 else .43)*sin(pi/2+i*pi/n)) for i in range(n*2)],y,mat,parent)

def hinge(label,x,y,z,start,end):
    fold=t.obj(label,location=(x,y,z))
    key(fold,"rotation_euler",1,(pi/2,0,0))
    key(fold,"rotation_euler",start,(pi/2,0,0))
    key(fold,"rotation_euler",end,(0,0,0))
    key(fold,"scale",start,(1,.09,1))
    key(fold,"scale",end,(1,1,1))
    return fold

t.group("02 Book and greeting")
t.box("Green cover",(0,0,-.049),(4,3,.041),pine,.019)
t.box("Gold edge",(0,0,-.027),(3.94,2.94,.012),gold,.006)
t.box("Snow field",(0,0,-.014),(3.9,2.90,.026),snow,.012)
# Clear the rear ridge before it reaches vertical at frame 215.
lid=hinge("Spine",0,1.49,.155,145,214)
t.box("Night",(0,0,1.49),(4,.042,2.98),ink,.017,lid)
t.box("Forest binding",(0,.034,1.49),(4,.028,2.98),pine,.012,lid)
for side in [-1,1]:
    for x in [-1.936,1.936]:
        t.box("Foil",(x,.013+side*.038,1.49),(.012,.004,2.86),gold,.001,lid)
    for z in [.063,2.917]:
        t.box("Foil",(0,.013+side*.038,z),(3.88,.004,.012),gold,.001,lid)
t.text("Inscription","En liten julehilsen",(0,.056,1.63),.292,gold,lid,(-pi/2,0,0))
sparkle(0,.06,.94,.335,gold,lid,8)
for i in range(98):
    x,z=rng.uniform(-1.85,1.85),rng.uniform(1.33,2.84)
    sparkle(x,-.03,z,rng.uniform(.008,.025),star,lid,4)
t.oval("Moon",(.98,-.036,2.25),(.29,.012,.29),star,lid,sides=48)
t.box("Greeting ribbon",(0,-1.244,.009),(3.78,.363,.017),pine,.007)
t.text("Greeting","God jul og godt nytt år",(0,-1.246,.021),.214,gold,angle=(0,0,0))
for x in [-1.69,1.69]:
    for j in [-1,0,1]:
        t.box("Snowflake",(x,-1.244,.02),(.154,.009,.004),gold,.001,rot=(0,0,j*pi/3))

t.group("03 Paper ridges")
for i,mat in enumerate([blue,t.mat("Dusk",(.046,.118,.237)),t.mat("Twilight",(.015,.064,.132))]):
    fold=hinge("Ridge",0,1.39-i*.142,.104-i*.018,164+i*9,215+i*8)
    for j in range(7):
        x=-1.63+j*.54+.105*sin(i*3+j*2)*sin(j*pi/6)
        h=rng.uniform(1.48,2.15)-i*.37
        w=.33 if j in (0,6) else .643
        y=-.012*j
        shape("Peak",[(x-w,0),(x+w,0),(x,h)],y,mat,fold)
        shape("Snowcap",[(x-w*.29,h*.71),(x-w*.074,h*.79),(x+.015,h*.735),(x+w*.13,h*.82),(x+w*.29,h*.71),(x,h)],y-.005,snow,fold)
t.group("04 Village")
def house(x,y,w,h,m,i):
    p=hinge("House",x,y,.043,184+i%3*8,234+i%3*7)
    shape("Painted facade",[(-w/2,0),(w/2,0),(w/2,h),(0,h+w*.39),(-w/2,h)],0,m,p,.02)
    for k in [-1,1]:
        t.box("Snow roof",(k*w*.268,-.023,h+w*.194),(.712*w,.054,.036),snow,.005,p,(0,k*.662,0))
        for row in range(2):
            a=k*w*.293
            z=h*(.35+.396*row)
            t.box("Light",(a,-.019,z),(w*.164,.013,h*.218),warm,.003,p)
            t.box("Mullion",(a,-.029,z),(.009,.01,h*.22),m,.001,p)
            t.box("Sill",(a,-.029,z-h*.11),(w*.21,.018,.014),snow,.002,p)
    t.box("Door",(0,-.023,h*.226),(.092,.018,h*.452),pine,.004,p)
    t.box("Chimney",(w*.32,.023,h+w*.27),(.063,.04,.18),m,.004,p)
    if i==2:
        t.box("Belfry",(0,-.045,h+.18),(.178,.066,.43),snow,.003,p)
        shape("Spire",[(-.131,h+.38),(.131,h+.38),(0,h+.72)],-.097,pine,p)
        t.oval("Clock",(0,-.089,h+.273),(.058,.01,.058),gold,p)
for i,(x,y,w,h,m) in enumerate([(-1.54,.74,.418,.43,red),(-1.014,.83,.418,.526,ochre),(-.43,.836,.471,.62,snow),(.57,.84,.426,.48,red),(1.19,.78,.463,.57,blue),(1.64,.35,.4,.357,ochre),(-1.422,-.06,.513,.423,blue),(1.16,-.09,.461,.374,red)]):
    house(x,y,w,h,m,i)
t.group("05 Spruce grove")
def fir(x,y,h,festive=False):
    p=hinge("Spruce",x,y,.026,195,239)
    for j in range(4):
        b=(.09+.185*j)*h
        w=(.32-.052*j)*h
        z=(.531+.156*j)*h
        shape("Bough",[(-w,b),(0,z),(w,b)],-.016*j,pine,p)
        shape("Snow fringe",[(-w,b),(-w*.84,b+.079*h),(0,b+.044*h),(w*.84,b+.079*h),(w,b),(0,b+.018*h)],-.016*j-.006,snow,p)
        if festive:
            for k in range(9-j):
                u=k/(8-j)*2-1
                t.oval("Light bulb",(u*w*.75,-.016*j-.027,b+.088*h+.056*u*u),(.021,.019,.021),warm if k%3 else red,p,sides=10)
    if festive:
        sparkle(0,-.08,h+.029,.115,star,p)
for i in range(31):
    fir(-1.82+i*.121,.986,rng.uniform(.419,.823))
for x,y,h in [(-1.78,-.4,.584),(-1.11,-.38,.467),(-.89,.1,.67),(1.77,-.52,.71),(1.47,-.42,.422),(.78,.23,.58),(-1.82,.38,.72)]:
    fir(x,y,h)
fir(.057,.179,1.132,True)
t.group("06 Pond")
t.oval("Pond",(-.28,-.668,.002),(.804,.307,.012),ice,sides=56)
for i in range(3):
    t.tube("Skate marks",[(-.14+.434*cos(k*.13+i),-.686+.143*sin(k*.13+i)+.016*(i-1),.014) for k in range(26)],.003,snow)
figure=t.obj("Snowman tab",location=(1.283,-.754,.008))
key(figure,"scale",184,(1,1,.044))
key(figure,"scale",237,(1,1,1))
for i in range(3):
    r=.151-i*.027
    t.oval("Snowman",(0,0,.14+.204*i),(r,r,r),snow,figure)
for x in [.76,.835]:
    t.oval("Coal",(x-.799,-.092,.569),(.013,.011,.013),ink,figure)
t.box("Scarf",(0,0,.451),(.206,.206,.044),red,.02,figure)
t.lathe("Top hat",(0,0,.627),[(.132,0),(.132,.02),(.088,.021),(.087,.127)],ink,parent=figure)
t.oval("Carrot",(0,-.115,.541),(.02,.06,.021),ochre,figure)
t.group("07 Railway")
rail=t.obj("Railway tab",location=(0,-.25,.006))
key(rail,"scale",196,(1,1,.05))
key(rail,"scale",249,(1,1,1))
t.box("Track",(0,0,.027),(3.72,.061,.036),oak,.003,rail)
for i in range(37):
    t.box("Sleeper",(-1.8+i*.1,0,.045),(.036,.11,.013),gold,.001,rail)
train=t.obj("Christmas express",parent=rail)
for i in range(4):
    x=-i*.351
    t.box("Carriage",(x,0,.143),(.306,.12,.122),[pine,red,ochre,red][i],.012,train)
    t.box("Roof",(x,0,.214),(.328,.142,.024),ink,.005,train)
    for k in [-1,1]:
        t.oval("Wheel",(x+.092*k,-.068,.091),(.045,.018,.045),ink,train)
        t.oval("Wheel hub",(x+.092*k,-.086,.091),(.02,.009,.02),gold,train)
    for j in range(3):
        t.box("Pane",(x-.091+j*.091,-.064,.16),(.059,.011,.06),warm,.004,train)
t.lathe("Funnel",(.093,0,.226),[(.026,0),(.038,.09)],ink,parent=train)
key(train,"location",384,(-.69,0,0))
key(train,"location",480,(1.031,0,0))
t.group("08 Photography")
t.light("Blue hour",(1.5,-1,5),(0,0,0),185,(.51,.72,1),4)
t.light("Hearth",(-3,-3,3),(0,0,0),124,(1,.56,.26),3)
cam=t.camera((1.36,-7.64,4.28),(0,.12,1.13),lens=38)
cam.name="01 Christmas Card"
key(cam,"location",1,(1.7,-7.3,5.5))
key(cam,"rotation_euler",1,(Vector((0,0,.34))-cam.location).to_track_quat("-Z","Y").to_euler())
key(cam,"location",230,(1.36,-7.64,4.28))
key(cam,"rotation_euler",230,(Vector((0,.12,1.13))-cam.location).to_track_quat("-Z","Y").to_euler())
# End model
exec(compile(Path(__file__).with_name("village.py").read_text(encoding="utf8"),"village.py","exec"))
exec(compile(Path(__file__).with_name("compositor.py").read_text(encoding="utf-8-sig"), "compositor.py", "exec"))
import os
output=Path(os.environ.get("BLENDER_SCENE_OUTPUT",Path(__file__).resolve().parents[2]/"scenes/animated-christmas-card/animated-christmas-card-generated.blend")).resolve()
assert not output.exists()
bpy.context.window.scene=scene
for area in bpy.context.screen.areas:
    if area.type=="VIEW_3D":
        area.spaces.active.region_3d.view_perspective="CAMERA"
        area.spaces.active.overlay.show_overlays=False
        area.spaces.active.shading.color_type="MATERIAL"
bpy.ops.wm.save_as_mainfile(filepath=str(output),compress=True)
