"""Build a macro still of a pocket watch opened for service."""

import math
import random
import sys
from pathlib import Path

sys.dont_write_bytecode = True
SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))
from scene_tools import Stage

ROOT = SCRIPTS.parent
TAU = math.tau
rng = random.Random(584)
s = Stage("The Watchmaker's Bench")


def circle(x, y, z, radius, count=96):
    return [(x + radius * math.cos(TAU*i/count), y + radius * math.sin(TAU*i/count), z)
            for i in range(count+1)]


def machined_ring(name, center, section, material, parent=None, sides=96):
    """Revolve a closed hollow cross-section, including the rolled edges."""
    vertices = [(r*math.cos(TAU*j/sides), r*math.sin(TAU*j/sides), z)
                for r,z in section for j in range(sides)]
    faces = []
    for row in range(len(section)):
        following = (row+1) % len(section)
        for j in range(sides):
            k = (j+1) % sides
            faces.append((row*sides+j, row*sides+k, following*sides+k, following*sides+j))
    item = s.mesh(name, vertices, faces, material, parent, center)
    for poly in item.data.polygons:
        poly.use_smooth = True
    return item


def plate(name, outline, z, thickness, material, parent):
    n = len(outline)
    vertices = [(x,y,height) for height in (z,z+thickness) for x,y in outline]
    faces = [tuple(reversed(range(n))), tuple(range(n,2*n))]
    faces.extend((j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n))
    return s.bevel(s.mesh(name,vertices,faces,material,parent),.006,2)


def bushing(name, x, y, z, r, parent, jewel):
    s.lathe(name+" • pressed gold seat",(x,y,z),[(.91*r,0),(r,.007),(r,.016),(.85*r,.025)],
            gold,42,parent=parent)
    s.oval(name+" • ruby bearing",(x,y,z+.027),(.65*r,.65*r,.013),jewel,parent,sides=22)
    s.oval(name+" • polished pivot",(x,y,z+.039),(.19*r,.19*r,.006),bright,parent,sides=14)


def screw(name, xyz, parent, scale=1, spin=0, loose=False):
    pivot=s.obj(name,parent=parent,location=xyz)
    pivot.rotation_euler = (1.31 if loose else 0,.14 if loose else 0,spin)
    r=.034*scale
    top=.022*scale
    s.lathe("Turned slotted head",(0,0,0),[(.85*r,0),(r,.006*scale),(r,top),(.86*r,top+.004*scale)],
            blued,36,parent=pivot)
    s.box("Dark screw slot",(0,0,top+.004*scale),(1.51*r,.013*scale,.003),ink,.002,pivot)
    if loose:
        length=.092*scale
        s.lathe("Threaded shank",(0,0,0),[(.010*scale,-length),(.017*scale,-length+.016*scale),
                                       (.018*scale,-.004*scale)],bright,27,parent=pivot)
        s.tube("Helical screw thread",[(.0181*scale*math.cos(i*TAU/18),
                .0181*scale*math.sin(i*TAU/18),-length+.012*scale+i*length/88) for i in range(72)],
                .004*scale,blued,pivot)
    return pivot


def train_wheel(name, x, y, z, radius, teeth, parent, material, angular_offset):
    """Make a hollow toothed rim with spokes, a hub and a centre bearing."""
    gear = s.obj(name,parent=parent,location=(x,y,z))
    gear.rotation_euler.z = angular_offset
    hole=radius*.69
    thickness=.036 if radius>.24 else .031
    count=teeth*4
    inner_outer=[radius*m for m in (.891,.989,1.0,.893)]
    shape=[(r*math.cos(TAU*i/count),r*math.sin(TAU*i/count)) for i,r in
           enumerate(inner_outer[j%4] for j in range(count))]
    inner=[(hole*math.cos(TAU*i/count),hole*math.sin(TAU*i/count)) for i in range(count)]
    verts=[(a,b,h) for ring,h in ((shape,0),(shape,thickness),(inner,thickness),(inner,0)) for a,b in ring]
    faces=[]
    for row in range(4):
        after=(row+1)%4
        for j in range(count):
            k=(j+1)%count
            faces.append((row*count+j,row*count+k,after*count+k,after*count+j))
    s.bevel(s.mesh("Hobbed rim and teeth",verts,faces,material,gear),.004,2)
    hub=radius*.30
    for i in range(5):
        a=i*TAU/5
        r=(hole+hub)/2
        s.box("Wheel spoke",(r*math.cos(a),r*math.sin(a),thickness*.52),
              (hole-hub+.027,radius*.18,thickness*.93),material,.006,gear,rot=(0,0,a))
    s.lathe("Turned gear hub",(0,0,0),[(hub,0),(hub,.041),(.88*hub,.051)],material,44,parent=gear)
    bushing("Wheel arbor",0,0,.051,.056 if radius>.24 else .041,gear,ruby)
    return gear


sand_gold = s.mat("Brushed yellow brass",(.48,.28,.108),.32,.73,texture=65,stretch=(1,12,.48))
gold = s.mat("Polished watch brass",(.61,.37,.13),.21,.85,texture=48,stretch=(1,3,.5))
gold_bump = next(node for node in gold.node_tree.nodes if node.type == "BUMP")
gold_bump.inputs["Strength"].default_value = .13
gold_bump.inputs["Distance"].default_value = .008
wheel_bronze = s.mat("Old gear bronze",(.50,.29,.087),.35,.74,texture=39)
amber = s.mat("Dark patinated gold",(.242,.129,.057),.40,.69,texture=29)
bright = s.mat("Polished steel and silver",(.59,.65,.71),.21,.87,texture=58,stretch=(.45,7,1))
blued = s.mat("Blued steel",(.087,.156,.234),.24,.85,texture=54,stretch=(.51,5.5,.54))
ink = s.mat("Dark machined recesses",(.035,.045,.042),.58,.31)
ruby = s.mat("Ruby-red jewels",(.53,.008,.046),.20,.18,texture=46)
p = s.shader(ruby)
p.inputs["Coat Weight"].default_value=.39
p.inputs["Emission Color"].default_value=(.35,.001,.024,1)
p.inputs["Emission Strength"].default_value=.035

s.group("Workbench and woven work mat")
wood = s.mat("Oil-rubbed oak bench",(.146,.077,.035),.63,texture=12,stretch=(.22,5,1))
s.box("Oak bench", (0,0,-.24),(17,17,.32),wood,.085)
for j in range(6):
    y=-4.65+j*1.68
    s.box("Board seam",(0,y,-.077),(14,.015,.006),ink,.001)
mat = s.mat("Worn blue-green work mat",(.071,.119,.116),.82,texture=121,stretch=(1,1,.28))
nodes, links = mat.node_tree.nodes, mat.node_tree.links
coords = nodes.new("ShaderNodeTexCoord")
grain = nodes.new("ShaderNodeTexNoise")
grain.inputs["Scale"].default_value=2.75
grain.inputs["Detail"].default_value=2.7
ramp = nodes.new("ShaderNodeValToRGB")
ramp.color_ramp.elements[0].color=(.035,.067,.069,1)
ramp.color_ramp.elements[1].color=(.129,.191,.170,1)
links.new(coords.outputs["Object"],grain.inputs["Vector"])
links.new(grain.outputs["Fac"],ramp.inputs["Fac"])
links.new(ramp.outputs["Color"],s.shader(mat).inputs["Base Color"])
border=s.mat("Rolled edge of leather mat",(.103,.084,.055),.69,texture=63)
s.box("Rolled leather edge",(-.08,-.04,-.076),(5.45,4.02,.14),border,.062,rot=(0,0,-.06))
s.box("Work mat",(-.08,-.04,-.025),(5.35,3.92,.10),mat,.045,rot=(0,0,-.06))

s.group("Pocket watch case, crown and open back")
watch=s.obj("Pocket watch • repair assembly", location=(-.72,.03,.035))
watch.rotation_euler.z=math.radians(-12)
s.lathe("Back of case",(0,0,0),[(.95,0),(1.045,.026),(1.094,.055),(1.093,.110)],amber,112,parent=watch)
machined_ring("Rounded metal case", (0,0,0),[(.934,.072),(1.076,.072),(1.117,.116),(1.124,.197),
               (1.108,.254),(1.074,.280),(.939,.277),(.933,.231)],gold,watch,112)
for z,r in ((.106,1.114),(.199,1.124),(.253,1.102),(.276,1.044)):
    s.tube("Turned case edge",circle(0,0,z,r,132),.0067,amber,watch)
s.lathe("Nickel main plate",(0,0,.10),[(.932,0),(.955,.021),(.950,.060),(.922,.073)],bright,100,parent=watch)
machined_ring("Movement retaining ring",(0,0,0),[(.875,.169),(.949,.169),(.957,.185),
              (.944,.209),(.888,.209),(.875,.192)],sand_gold,watch,98)
for i in range(7):
    a = TAU*i/7+.13
    screw("Case retaining screw",(.916*math.cos(a),.916*math.sin(a),.21),watch,.74,a)
for side in (-1,1):
    s.box("Hinge leaf",(side*.18,.959,.225),(.27,.165,.081),amber,.024,watch)
s.beam("Lid hinge pin",(-.33,1.014,.256),(.33,1.014,.256),.085,.088,gold,watch)
lid=s.obj("Hinged brass back lid",parent=watch,location=(0,1.014,.254))
lid.rotation_euler.x=math.radians(96)
s.lathe("Back cover • satin inner face",(0,1.04,0),[(.972,-.047),(1.04,-.026),(1.065,-.005),
       (1.060,.019),(1.015,.037)],sand_gold,116,parent=lid)
machined_ring("Rolled cover lip",(0,1.04,0),[(.989,.022),(1.058,.016),(1.064,.038),(1.048,.067),
              (1.007,.072),(.983,.056)],gold,lid,116)
for r in (.785,.811,.839,.944,.962):
    s.tube("Engine-turned concentric groove",circle(0,1.04,.039,r,148),.0039,amber,lid)
for i in range(11):
    radius=.26+i*.045
    marks=[]
    for j in range(145):
        a=j*TAU/144
        d=radius+.012*math.sin(a*16+i*.19)
        marks.append((d*math.cos(a),1.04+d*math.sin(a),.040))
    s.tube("Guilloche engraving",marks,.0018,amber,lid)
s.text("Stamped service mark","No. 147",(0,1.035,.044),.093,amber,lid,angle=(0,0,0))
crown=s.obj("Ribbed winding crown",parent=watch,location=(-.976,-.480,.17))
crown.rotation_euler=(0,-math.pi/2,.46)
s.lathe("Crown stem",(0,0,0),[(.052,-.020),(.055,.068),(.101,.082),(.126,.102),
                             (.126,.211),(.106,.233),(.052,.242)],gold,56,parent=crown)
for i in range(28):
    a = i*TAU/28
    x,y=.124*math.cos(a),.124*math.sin(a)
    s.tube("Crown knurl",[(x,y,.102),(x,y,.211)],.0077,amber,crown)
s.tube("Pendant bow", [(0,.165*math.cos(i*TAU/56),.226+.139*math.sin(i*TAU/56))
                      for i in range(57)],.024,gold,crown)

s.group("Wheel train, balance spring and removable bridges")
train_wheel("Centre wheel", -.29,-.04,.176,.326,36,watch,wheel_bronze,.07)
train_wheel("Third wheel", .170,-.126,.178,.169,25,watch,sand_gold,.04)
train_wheel("Fourth wheel", .413,-.246,.178,.119,23,watch,wheel_bronze,.13)
train_wheel("Escape wheel", .519,-.428,.179,.089,17,watch,sand_gold,.31)
train_wheel("Ratchet wheel and mainspring barrel", -.448,.472,.205,.272,43,watch,bright,.19)
# The open balance wheel exposes the spiral spring and its ruby cap jewel.
bal=s.obj("Exposed balance assembly",parent=watch,location=(.525,.303,.271))
machined_ring("Gold balance rim",(0,0,0),[(.209,0),(.245,0),(.252,.010),(.246,.044),
              (.213,.045),(.205,.031)],sand_gold,bal,82)
for i in range(3):
    a=i*TAU/3+.78
    s.box("Balance crossbar",(.115*math.cos(a),.115*math.sin(a),.012),
          (.211,.041,.022),gold,.006,bal,rot=(0,0,a))
for i in range(8):
    a=i*TAU/8
    s.oval("Balance rim screw",(.229*math.cos(a),.229*math.sin(a),.048),
           (.016,.016,.009),bright,bal,sides=12)
spring=[]
for i in range(270):
    u=i/269
    a=u*TAU*4.35+.7
    r=.025+.165*u
    spring.append((r*math.cos(a),r*math.sin(a),.056))
s.tube("Blued steel hairspring",spring,.0063,blued,bal)
bushing("Balance cap",0,0,.064,.053,bal,ruby)
for name, outline in (
    ("Lower third-wheel bridge",[(-.82,-.23),(-.67,-.43),(-.42,-.48),(-.18,-.40),
                                (-.048,-.261),(.005,-.300),(-.046,-.45),(-.157,-.573),
                                (-.411,-.685),(-.66,-.608),(-.826,-.428)]),
    ("Upper barrel bridge",[(-.13,.757),(.083,.765),(.248,.695),(.333,.539),(.291,.440),
                           (.204,.468),(.152,.579),(-.024,.626),(-.146,.681)]),
    ("Balance cock",[(.790,.510),(.830,.385),(.746,.327),(.656,.319),(.599,.288),
                      (.564,.294),(.576,.358),(.662,.422),(.715,.521)]),
):
    plate(name,outline,.247,.044,sand_gold,watch)
for j,(x,y) in enumerate(((-.693,-.442),(-.293,-.603),(.071,.698),(.788,.416))):
    screw("Bridge mounting screw",(x,y,.291),watch,1.03,j*.8)
for j,(x,y) in enumerate(((-.527,-.524),(-.172,-.441),(.223,.593))):
    bushing(f"Plate jewel {j+1}",x,y,.291,.049,watch,ruby)
plate_swirl = s.mat("Faint machining marks on nickel",(.38,.42,.44),.35,.69)
for x,y in ((-.13,-.69),(.015,-.70),(.159,-.69),(.309,-.63),(.455,-.60),
            (.397,.566),(.523,.605),(.628,.665),(.486,.731),(.358,.704)):
    for r in (.033,.050,.068):
        s.tube("Overlapping perlage marks",circle(x,y,.170,r,35),.0011,plate_swirl,watch)

s.group("Loose bridge, screws and watchmaker's tools")
detached=s.obj("Detached movement bridge",location=(.91,-.78,.071))
detached.rotation_euler=(0,.064,math.radians(-29))
shape=[(-.249,-.120),(-.118,-.156),(.058,-.138),(.252,-.035),(.306,.083),
       (.259,.154),(.181,.119),(.097,.047),(.015,.024),(-.114,.086),(-.242,.044)]
plate("Spare brass bridge",shape,0,.061,sand_gold,detached)
for x,y,r in ((-.139,-.027,.050),(.077,-.059,.041),(.249,.084,.032)):
    machined_ring("Countersunk hole",(x,y,.059),[(r*.64,-.006),(r,-.006),
                  (r,.004),(r*.68,.010)],gold,detached,42)
    s.oval("Recess",(x,y,.061),(r*.66,r*.66,.004),ink,detached,sides=22)
for pos,scale,spin in (((.53,-1.14,.066),.93,-.8),((1.24,-1.12,.059),1.08,1.98),
                       ((.91,-1.31,.052),.80,.42),((1.14,-.15,.074),.91,-.56)):
    screw("Loose screw",pos,None,scale,spin,loose=True)
tweezers=s.obj("Spring steel tweezers",location=(1.29,.09,.087))
tweezers.rotation_euler=(.09,-.103,-.48)
for side in (-1,1):
    outline=[(side*.010,0),(side*.024,.07),(side*.065,.31),(side*.112,.75),
            (side*.115,1.47),(side*.081,1.67),(side*.028,1.72),(side*.056,1.43),
            (side*.057,.79),(side*.036,.32)]
    plate("Tapered tweezer jaw",outline,0,.038,bright,tweezers)
s.box("Joined spring at the handle",(0,1.59,.017),(.135,.23,.046),blued,.020,tweezers)
for side in (-1,1):
    for i in range(12):
        y=.949+i*.029
        s.tube("Grip etching",[(side*.065,y,.040),(side*.110,y+.012,.040)],.0018,blued,tweezers)
loupe=s.obj("Watchmaker's loupe",location=(1.54,1.49,.03))
loupe.rotation_euler=(.11,.11,0)
ebony=s.mat("Ebony loupe housing",(.028,.039,.039),.58,texture=35)
machined_ring("Loupe eyecup",(0,0,0),[(.264,0),(.366,0),(.38,.07),(.294,.44),(.254,.46),
              (.227,.41),(.255,.125)],ebony,loupe)
machined_ring("Loupe brass lens mount",(0,0,.32),[(.214,-.01),(.268,-.01),(.274,.044),(.217,.047)],amber,loupe)
lens=s.mat("Dark blue curved loupe glass",(.137,.230,.258),.14,.54)
s.oval("Loupe lens", (0,0,.366),(.221,.221,.032),lens,loupe,sides=52)

s.group("Single desk lamp and macro camera")
s.world((.24,.32,.40),.17)
lamp=s.light("Warm desk lamp",(-2.85,-2.60,4.25),(-.32,.02,.25),495,(1,.76,.48),3.0)
lamp.data.shape="RECTANGLE"
lamp.data.size=2.95
lamp.data.size_y=1.53
s.camera((1.26,-4.76,4.53),(-.10,.20,.53),lens=48,
                focus=(-.52,.05,.25),fstop=2.15)
s.scene.view_settings.exposure=.01
s.finish(ROOT/"scenes/the-watchmakers-bench/the-watchmakers-bench-generated.blend",
         size=(1400,1050),samples=64)
