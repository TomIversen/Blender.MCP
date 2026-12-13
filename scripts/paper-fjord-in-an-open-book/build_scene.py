"""A miniature fjord constructed as a paper pop-up book."""
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scene_tools import Stage, key

ROOT = Path(__file__).resolve().parents[2]
TAU = math.tau

s = Stage("A Paper Fjord in an Open Book")
rng = random.Random(95)
mat = s.mat
desk = mat("Smoky oak",(.15,.082,.042),.68,texture=13,stretch=(.3,8,1))
paper = mat("Warm ivory paper",(.80,.72,.53),.84,texture=55)
edge = mat("Unbleached page edges",(.58,.47,.32),.87)
cover = mat("Deep forest-green bookcloth",(.057,.13,.109),.69,texture=44)
ink = mat("Letterpress ink",(.145,.21,.17),.81)
ribbon = mat("Rust bookmark ribbon",(.55,.115,.065),.69,texture=39)
fjord = mat("Blue paper fjord",(.052,.34,.43),.65,texture=43)
white = mat("Ivory cutout foam and snow",(.91,.84,.69))
rock = [mat(f"Paper ridge {j}",c,.76) for j,c in enumerate(((.11,.27,.27),(.20,.38,.36),(.36,.48,.40),(.49,.58,.50)))]
pine = mat("Dark green cardstock",(.053,.24,.17),.81)
hull = mat("Ferry • red card",(.64,.11,.08),.68)
dark = mat("Ferry • dark blue",(.047,.12,.16),.68)

s.group("Bookbinding, pages and bookmark")
s.box("Oak table",(0,0,-.34),(24,24,.47),desk,.1)
left=s.obj("Left cover hinge",location=(0,0,.09))
right=s.obj("Right cover hinge",location=(0,0,.115))
for side, hinge in ((-1,left),(1,right)):
    s.box("Cloth-bound hard cover",(1.72*side,0,-.13),(3.45,4.69,.185),cover,.044,hinge)
    for row in range(12):
        s.box("Stacked individual pages",(1.69*side,0,-.050+row*.012),(3.36,4.58,.013),
              edge if row%3==0 else paper,.008,hinge)
    s.box("Top sheet",(1.69*side,0,.095),(3.35,4.55,.018),paper,.014,hinge)
s.box("Stitched center binding",(0,0,-.031),(.22,4.63,.118),cover,.052)
s.mesh("Bookmark draping over the book",
       [(-.26,-2.01,.15),(-.04,-2.01,.15),(-.03,-2.35,.06),(.04,-2.86,-.08),
        (-.09,-2.77,-.078),(-.16,-2.91,-.078),(-.29,-2.35,.06)],[(0,1,2,3,4,5,6)],ribbon)
for f,a in ((1,1.32),(14,.98),(37,.31),(63,0),(96,0)):
    key(left,"rotation_euler",f,(0,a,0))
    key(right,"rotation_euler",f,(0,-a*.93,0))

s.group("Folded fjord, cliffs and pine silhouettes")
popup_left=s.obj("Left page pop-up mount",parent=left,location=(0,0,.112))
popup_right=s.obj("Right page pop-up mount",parent=right,location=(0,0,.112))
outline=[(-.38,-2.25),(.76,-2.25),(1.65,-1.45),(1.29,-.75),(.54,-.21),(.41,.30),
         (.80,1.07),(-.14,2.25),(-1.86,2.25),(-1.04,1.34),(-1.17,.64),(-.56,.04),
         (-.54,-.64),(-.19,-1.25)]

def page_half(vertices, side):
    """Split the printed water along the gutter so it follows both pages."""
    half=[]
    for current,previous in zip(vertices,vertices[-1:]+vertices[:-1]):
        here,there=side*current[0]>=0,side*previous[0]>=0
        if here!=there:
            t=-previous[0]/(current[0]-previous[0])
            half.append((0,previous[1]+t*(current[1]-previous[1]),0))
        if here:
            half.append((*current,0))
    return half

for side,mount in ((-1,popup_left),(1,popup_right)):
    half=page_half(outline,side)
    s.mesh("Cut paper water held at the gutter",half,[tuple(range(len(half)))],fjord,mount)
for i in range(28):
    y=rng.uniform(-1.94,1.72)
    x=rng.uniform(-.36,.66)-max(y,0)*.31
    width=rng.uniform(.06,.30)
    s.tube("Printed ripples",[(x-width*.5,y,.009),(x,y-.015,.009),(x+width*.5,y,.009)],.006,white,popup_left if x<0 else popup_right)

def ridge(name,x,y,w,h,side,idx):
    fold=s.obj(name,parent=popup_left if side<0 else popup_right,location=(x,y,.015))
    contour=[(-w,0),(-.63*w,h*.47),(-.39*w,h*.45),(-.10*w,h),
             (.12*w,h*.81),(.28*w,h*.63),(.51*w,h*.66),(.81*w,h*.26),(w,0)]
    front=[(px,-.08,z) for px,z in contour]
    rear=[(px*.91,.25,z*.80) for px,z in contour]
    s.mesh("Mountain cutout",front,[tuple(range(9))],rock[idx],fold)
    s.mesh("Creased cardstock backing",rear,[tuple(reversed(range(9)))],rock[(idx+1)%4],fold)
    for j in range(8):
        s.mesh("Folded paper face",[front[j],front[j+1],rear[j+1],rear[j]],[(0,1,2,3)],rock[(idx+1)%4],fold)
    s.mesh("Ivory summit",[(w*.10,-.087,h*.75),(-w*.27,-.087,h*.68),front[3],
                          (w*.12,-.087,h*.81)],[(0,1,2,3)],white,fold)
    fold.rotation_euler.z=.21*side
    for f,a in ((1,1.54),(12,1.49),(36,.74),(65,.0),(96,.0)):
        key(fold,"rotation_euler",f,(a,0,.21*side))
for args in ((-1.68,1.49,1.44,1.94,-1,0),(1.54,1.82,1.33,1.82,1,0),
             (-1.80,.74,1.09,1.42,-1,1),(1.70,1.03,1.10,1.46,1,1),
             (-1.99,.07,1.02,.94,-1,2),(1.78,.32,1.03,1.05,1,2),
             (-1.77,-.53,.91,.62,-1,3),(2.09,-.37,.81,.76,1,3)):
    ridge("Paper cliff flap",*args)
for j in range(26):
    side=-1 if j%2 else 1
    y=rng.uniform(-1.62,.74)
    x=side*rng.uniform(1.17,2.80)
    h=rng.uniform(.20,.56)
    tree=s.obj("Standing spruce cutout",parent=popup_left if side<0 else popup_right,location=(x,y,.008))
    v=[(-.14*h,0,0),(-.13*h,0,.18*h),(-.47*h,0,.18*h),(-.25*h,0,.47*h),
       (-.36*h,0,.47*h),(0,0,h),(.36*h,0,.47*h),(.25*h,0,.47*h),(.47*h,0,.18*h),
       (.13*h,0,.18*h),(.14*h,0,0)]
    blade=s.mesh("Pine silhouette",v,[tuple(range(len(v)))],pine,tree)
    blade.modifiers.new("Card stock thickness","SOLIDIFY").thickness=.014
    for f,a in ((1,1.55),(25,1.4),(56,.15),(70,0),(96,0)):
        key(tree,"rotation_euler",f,(a,0,.23*side))

s.group("Ferry and printed page furniture")
task=s.obj("Ferry paper tab",parent=popup_right,location=(.31,-1.16,0))
task.rotation_euler.z=.27
s.box("Fold beneath ferry",(0,0,.07),(.13,.51,.13),white,.01,task)
s.mesh("Ferry hull",[(-.19,-.33,.10),(.19,-.33,.10),(.22,.22,.10),(0,.42,.11),(-.22,.22,.10),
                      (-.19,-.33,.225),(.19,-.33,.225),(.22,.22,.225),(0,.42,.225),(-.22,.22,.225)],
       [(0,1,6,5),(1,2,7,6),(2,3,8,7),(3,4,9,8),(4,0,5,9),(5,6,7,8,9)],hull,task)
s.box("Paper bridge",(0,.01,.301),(.27,.37,.154),white,.017,task)
for j in range(3):
    s.box("Pilothouse window",(-.084+j*.084,-.181,.322),(.053,.019,.060),dark,.005,task)
s.box("Funnel",(.05,.06,.414),(.093,.091,.104),hull,.011,task)
for f,z in ((1,.018),(34,.020),(55,.031),(71,.036),(96,.036)):
    key(task,"location",f,(.31,-1.16,z))
    key(task,"scale",f,(1,1,.035 if f<35 else 1))
s.text("Printed title","THE FJORD",(-2.24,-1.91,.122),.25,ink,left,angle=(0,0,0))
s.text("Printed edition marker","01 / COAST", (2.37,-1.98,.122),.13,ink,right,angle=(0,0,0))

s.world((.36,.43,.51),.39)
s.light("Large window through tracing paper",(-4,-4,7),(0,0,0),680,(1,.83,.63),5)
s.light("Cool book edge fill",(4,3.9,6),(0,0,1),520,(.57,.75,1),5)
s.camera((4.30,-7.8,7.15),(0,.05,.49),ortho=9.26)
s.finish(ROOT/"scenes/paper-fjord-in-an-open-book/paper-fjord-in-an-open-book-generated.blend",hero=82,end=96,samples=38)
