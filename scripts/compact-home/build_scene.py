"""Furnished cutaway. Plan coordinates in metres, measured from the upper left."""
import bpy
import os
import sys
from pathlib import Path
from math import pi, sin, cos, atan
from random import Random
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from scene_tools import Stage, configure_cycles

NAME = "Compact Home 70"
scene = bpy.context.scene
assert NAME not in bpy.data.collections
assert bpy.context.mode == "OBJECT"
if bpy.app.background:
    for obj in list(scene.objects):
        bpy.data.objects.remove(obj, do_unlink=True)


class Home(Stage):
    def __init__(self):
        self.scene = scene
        self.root = bpy.data.collections.new(NAME)
        scene.collection.children.link(self.root)

    def group(self, name):
        self.collection = bpy.data.collections.new(name)
        self.root.children.link(self.collection)
        return self.collection


t = Home()
rand = Random(714)
U = rand.uniform
M = t.mat
plaster = M("Limewash", (.9,.863,.77))
trim = M("Ash", (.95,.91,.79))
ink = M("Deep bronze", (.032,.052,.053),.35,.43)
sage = M("Juniper", (.1,.245,.205),.5)
linen = M("Natural linen", (.89,.823,.68),.86,texture=54)
teal = M("Spruce velvet", (.08,.27,.235),.81,texture=44)
clay = M("Terracotta", (.71,.204,.086),.69,texture=39)
honey = M("Ochre", (.88,.49,.119),.7)
oak = M("Oiled oak", (.57,.313,.142),.43,texture=3,stretch=(1,17,3))
walnut = M("Walnut", (.245,.109,.045),.43,texture=4,stretch=(1,19,4))
brass = M("Brass", (.73,.405,.105),.27,.72)
stone = M("Travertine", (.75,.67,.53),.43,texture=9)
china = M("Porcelain", (.948,.954,.925),.24)
steel = M("Stainless", (.42,.46,.49),.24,.82)
tile = M("Sea mist", (.36,.535,.52),.37,texture=5)
glass = M("Glazing", (.51,.72,.8),.16)
t.shader(glass).inputs["Transmission Weight"].default_value = .75
glass.diffuse_color=(.37,.62,.7,1)
leaf = M("Laurel", (.045,.212,.068))
lime = M("New growth", (.21,.406,.088))
rug = M("Woven flax", (.667,.498,.32),.95,texture=68)
paving = M("Gallery floor", (.51,.562,.55))
planks = [M("White oak %s"%i,(.62*c,.42*c,.235*c),.56,texture=3,stretch=(1,18,3))
          for i,c in enumerate([.87,1,.95,1.06,1.12])]


def pos(x,y,z):
    return (x,7-y,z)


def box(name,x,y,z,w,d,h,m,r=.009,a=0):
    return t.box(name,pos(x,y,z),(w,d,h),m,r,rot=(0,0,a))


def oval(name,x,y,z,w,d,h,m,rot=(0,0,0)):
    return t.oval(name,pos(x,y,z),(w,d,h),m,rot=rot)


def disk(name,x,y,z,r,h,m):
    return t.lathe(name,pos(x,y,z),[(r*.96,0),(r,.004),(r,h-.004),(r*.96,h)],m,36)


def plant(x,y,z,s):
    t.lathe("Stoneware planter",pos(x,y,z),[(.115*s,0),(.16*s,.265*s),(.15*s,.29*s)],clay)
    disk("Soil",x,y,z+.288*s,.143*s,.013,walnut)
    for i in range(14):
        a=i*2.4
        length=U(.08,.25)*s
        v=Vector((length*cos(a),length*sin(a),U(.12,.57)*s))
        p=Vector(pos(x,y,z+.29*s))
        t.tube("Stem",[p,p+v],.005*s,leaf)
        ob=t.oval("Leaf",p+v,(.065*s,.024*s,.182*s),leaf if i%3 else lime)
        ob.rotation_euler=Vector((v.x,v.y,v.z*.33)).to_track_quat("Z","Y").to_euler()


def carpet(x,y,w,d,m):
    box("Rug",x,y,.019,w,d,.032,m,.014)
    for k in [-1,1]:
        for off in [.064,.108]:
            box("Woven border",x,y+k*(d/2-off),.036,w-.12,.014,.002,linen,0)
        box("Binding",x+k*(w/2-.063),y,.036,.012,d-.12,.002,linen,0)


t.group("01   Foundation and floors")
box("Backdrop",5,3.5,-.48,100,100,.12,paving,0)
box("Recessed base",5,3.5,-.31,10.27,7.27,.22,ink,.023)
box("Foundation",5,3.5,-.135,10.48,7.48,.21,plaster,.018)
for j in range(35):
    x=0
    while x<9.999:
        w=min(10-x,U(.69,2.3) if x==0 else U(1.94,2.86))
        box("Oak board",x+w/2,.1+.2*j,-.016,w-.002,.198,.032,rand.choice(planks),.002)
        x+=w
for i in range(4):
    for j in range(6):
        box("Bath tile",8.25+i*.5,(j+.5)*3.25/6,.005,.496,3.25/6-.004,.01,tile,.002)

walls=t.group("02   Cutaway walls")
upper=t.group("03   Upper walls • reveal for full height")
upper.hide_viewport=upper.hide_render=True
t.collection=walls


def wall(axis,base,start,end,thick,cut,openings):
    # Split wall and window geometry at the cut plane for the dollhouse view.
    def part(name,a,b,lo,hi,m,width=thick):
        for group,z0,z1 in [(walls,lo,min(hi,cut)),(upper,max(cut,lo),hi)]:
            if z1-z0<.001 or b<=a:
                continue
            t.collection=group
            x,y,w,d=(a/2+b/2,base,b-a,width) if axis=="x" else (base,a/2+b/2,width,b-a)
            box(name,x,y,(z0+z1)/2,w,d,z1-z0,m,.004)
        t.collection=walls
    cursor=start
    for a,b,sill in openings:
        part("Wall",cursor,a,0,2.55,plaster)
        part("Lintel",a,b,2.17,2.55,plaster)
        if sill:
            part("Apron",a,b,0,sill,plaster)
            part("Window sill",a,b,sill,sill+.045,oak,thick+.055)
            part("Frame",a,b,2.115,2.17,ink,.083)
            for at in [a+.024,(a+b)/2,b-.024]:
                part("Mullion",at-.024,at+.024,sill+.045,2.115,ink,.075)
            part("Window",a+.046,b-.046,sill+.045,2.115,glass,.015)
        else:
            for at in [a,b]:
                part("Door lining",at-.022,at+.022,0,2.17,oak,thick+.023)
        cursor=b
    part("Wall",cursor,end,0,2.55,plaster)


wall("x",-.12,-.24,10.24,.24,2.55,[(.79,2.59,.88),(4.02,5.55,.88)])
wall("x",7.12,-.24,6.84,.24,.53,[(.53,3.14,.33),(3.44,4.36,0),(4.39,6.84,.28)])
wall("x",7.12,6.84,10.24,.24,.53,[(7.88,9.42,1.4)])
wall("y",-.12,0,7,.24,1.16,[(4.09,5.94,.58)])
wall("y",10.12,0,3.25,.24,2.55,[(1.029,2.029,1.38)])
wall("y",10.12,3.25,7,.24,1.38,[(4.36,5.77,1)])
wall("x",3.30,0,6.2,.1,1.04,[(2.39,3.23,0),(3.67,4.51,0)])
wall("x",3.30,7.9,10,.1,1.04,[])
for x in [3.45,6.15,7.95]:
    wall("y",x,0,3.25,.1,1.35,[(2.26,3.13,0)] if x>7 else [])
# Front door swung inward along the sofa end. The entry faces the living room.
box("Front door",3.49,6.53,1.087,.86,.069,2.15,sage,.012,pi/2)
for i in range(9):
    box("Fluting",3.532,6.88-i*.086,1.087,.014,.019,2.08,teal,.004,pi/2)
box("Pull",3.578,6.23,1.07,.024,.115,.39,brass,.009,pi/2)
box("Entry threshold",3.9,7.12,.004,.87,.258,.014,oak,.003)
box("Landing",3.9,7.57,-.216,1.42,.66,.396,stone,.021)
box("Doorstep",3.9,8.056,-.318,1.42,.314,.192,stone,.014)
box("Coir mat",3.9,7.548,-.008,.81,.407,.019,rug,.008)
roof=t.group("04   Removable gable roof")
roof.hide_viewport=roof.hide_render=True
for k in [-1,1]:
    box("Standing seam roof",5,3.5+2*k,3.37,11,4.403,.15,ink,.012).rotation_euler.x=k*atan(.46)

t.group("05   Bedrooms and hall")
def wardrobe(x,y,d):
    box("Wardrobe",x,y,1.065,.58,d,2.13,oak,.024)
    n=round(d/.52)
    for i in range(n):
        yy=y-d/2+(i+.5)*d/n
        k=1 if x==3.8 else -1
        box("Wardrobe panel",x+.29*k,yy,1.06,.038,d/n-.009,2.06,linen)
        box("Pull",x+.33*k,yy+.14,.99,.024,.024,.33,brass)


def bed(x,w,m):
    carpet(x,1.47,w+.62,2.18,rug)
    box("Bed frame",x,1.11,.185,w+.07,2.06,.31,walnut,.045)
    box("Headboard",x,.078,.488,w+.09,.098,.91,oak,.04)
    box("Mattress",x,1.12,.418,w,2,.243,linen,.09)
    box("Duvet",x,1.41,.554,w+.062,1.51,.212,m,.09)
    box("Turn down",x,.765,.665,w+.082,.248,.089,linen,.042)
    box("Folded blanket",x,1.813,.677,w+.09,.398,.068,clay if w>1 else honey,.032)
    for i in range(2 if w>1 else 1):
        xx=x+(.392*(2*i-1) if w>1 else 0)
        box("Pillow",xx,.407,.647,.68,.433,.21,china,.099,U(-.07,.07))
    nx=x-w/2-.285
    disk("Bedside table",nx,.442,0,.222,.485,oak)
    disk("Lamp base",nx,.442,.485,.085,.047,brass)
    oval("Opal globe",nx,.442,.635,.121,.121,.122,china)


bed(1.39,1.6,teal)
bed(5.525,.95,tile)
for x,y,d in [(3.1,1.098,1.94),(3.8,.86,1.48),(7.6,1.07,1.83)]:
    wardrobe(x,y,d)
carpet(6.753,1.384,.79,2.06,clay)
plant(4.49,.38,0,.84)
plant(.36,2.79,0,1.31)

t.group("06   Bath and laundry")
box("Vanity",9.72,2.79,.423,.53,.816,.773,oak,.026)
box("Basin",9.72,2.79,.843,.55,.823,.11,china,.048)
oval("Basin interior",9.68,2.79,.896,.17,.286,.009,tile)
box("Tap",9.904,2.79,.974,.035,.034,.19,brass)
box("Spout",9.831,2.79,1.058,.176,.028,.034,brass)
box("Shower tray",8.474,.474,.049,.94,.94,.086,china,.035)
disk("Drain",8.49,.474,.088,.056,.013,steel)
box("Shower screen",8.94,.415,.99,.015,.828,1.95,glass)
box("Channel",8.94,.83,.99,.024,.027,1.96,brass)
box("Riser",8.054,.474,1.36,.025,.025,1.39,brass)
box("Rain arm",8.229,.474,2.055,.38,.025,.025,brass)
disk("Shower head",8.42,.474,2,.132,.05,brass)
box("Cistern",9.898,1.529,.386,.188,.435,.76,china,.044)
oval("Toilet",9.642,1.529,.268,.33,.218,.238,china)
oval("Lid",9.642,1.529,.479,.333,.219,.038,china)
# Face the drum toward the open floor, away from the shower screen.
box("Washer",9.49,.333,.456,.649,.618,.89,china,.03)
for rad,y,m in [(.232,.663,steel),(.194,.688,ink)]:
    disk("Porthole",9.49,y,.423,rad,.042,m).rotation_euler.x=pi/2
box("Laundry counter",9.49,.34,.936,.695,.655,.064,oak)
for i in range(3):
    box("Bath linen",9.515,.294,1.003+i*.064,.4,.29,.062,linen if i%2 else teal,.028)

t.group("07   Lounge")
carpet(2,5.33,3.18,2.43,rug)
box("Low console",1.45,3.56,.284,1.749,.409,.46,walnut,.027)
for x in [.893,1.45,2.007]:
    box("Console front",x,3.778,.284,.547,.03,.359,oak)
box("TV foot",1.445,3.57,.53,.43,.207,.04,ink)
box("Television",1.445,3.56,.952,1.36,.068,.791,ink,.024)
plant(.754,3.59,.52,.44)
box("Sofa plinth",2,6.5,.211,2.685,.81,.267,walnut,.06)
for i in range(3):
    x=1.156+i*.844
    box("Sofa seat",x,6.407,.401,.846,.722,.251,teal,.106)
    box("Back cushion",x,6.801,.69,.845,.27,.687,teal,.107).rotation_euler.x=.156
for k in [-1,1]:
    box("Arm",2+1.318*k,6.48,.428,.195,.88,.61,teal,.073)
    box("Cushion",2+1.034*k,6.513,.729,.416,.218,.432,clay if k==1 else honey,.098,k*.22).rotation_euler.y=.18*k
for x,y,r,h,m in [(1.817,5.11,.449,.4,oak),(2.431,5.23,.292,.326,walnut)]:
    disk("Pedestal",x,y,.039,r*.47,h-.04,walnut)
    disk("Coffee table",x,y,h,r,.06,m)
box("Art book",1.765,5.12,.48,.269,.19,.042,linen,.006,.27)
plant(2.4,5.24,.392,.37)
plant(.425,6.35,0,1.55)
disk("Floor lamp base",.32,5.49,0,.184,.045,ink)
disk("Stem",.32,5.49,.04,.019,1.379,brass)
t.lathe("Pleated shade",pos(.32,5.49,1.276),[(.247,0),(.178,.312)],linen,36,.04)

t.group("08   Dining")
for x in [4.949,6.637]:
    for y in [5.163,5.793]:
        box("Table leg",x,y,.37,.083,.083,.74,walnut)
box("Dining table",5.81,5.48,.757,2.08,.9,.088,oak,.043)
for x in [5.106,5.81,6.514]:
    for k in [-1,1]:
        y=5.48+k*.665
        for i in [-1,1]:
            for j in [-1,1]:
                disk("Chair leg",x+.165*i,y+.158*j,0,.024,.44,walnut)
        box("Dining chair",x,y,.456,.461,.448,.082,walnut,.039)
        box("Seat pad",x,y,.513,.435,.405,.051,linen,.025)
        box("Chair back",x,y+.212*k,.665,.465,.063,.454,walnut,.03)
        disk("Plate",x,5.48+k*.265,.804,.13,.019,china)
        disk("Side plate",x,5.48+k*.265,.823,.09,.013,tile)
plant(5.81,5.48,.803,.49)

t.group("09   Kitchen")
for i in range(6):
    y=3.65+.609*i
    h=2.095 if i==0 else .86
    box("Kitchen unit",9.69,y,h/2,.606,.601,h,sage,.012)
    for j in range(2):
        z=h*(.27+j*.478)
        box("Cabinet front",9.375,y,z,.036,.589,h*.467,teal)
        box("Pull",9.343,y,z+h*.177,.025,.258,.019,brass)
for x in [7.829,8.449,9.069]:
    box("Base unit",x,6.69,.43,.613,.61,.86,sage)
    box("Pull",x,6.365,.738,.268,.033,.022,brass)
box("Quartz",9.67,5.481,.9,.658,3.018,.076,stone,.016)
box("Quartz",8.425,6.67,.9,1.853,.66,.076,stone,.016)
box("Sink",9.667,5.005,.944,.486,.692,.02,steel,.009)
box("Bowl",9.665,5.005,.955,.401,.603,.014,ink)
t.tube("Mixer",[pos(9.926,5,.924),pos(9.926,5,1.24),pos(9.71,5,1.24),pos(9.71,5,1.178)],.017,brass)
box("Oven",8.449,6.367,.477,.561,.038,.531,ink)
box("Cooktop",8.449,6.668,.946,.598,.538,.018,ink)
for i in [-1,1]:
    for j in [-1,1]:
        x,y=8.449+i*.143,6.668+j*.128
        disk("Hob rim",x,y,.95,.104,.012,steel)
        disk("Hob",x,y,.957,.096,.011,ink)
plant(9.657,6.6,.939,.72)
disk("Fruit bowl",7.86,6.69,.939,.174,.069,china)
for i in range(6):
    oval("Citrus",7.86+.091*cos(i*1.05),6.69+.091*sin(i*1.05),1.028,.054,.053,.052,honey)

t.group("10   Daylight and views")
t.world((.78,.853,1),.58)
t.light("South light",(-1,-3,10),(5,3,0),1650,(1,.817,.612),5)
t.light("Skylight",(10,5,9),(5,3,0),865,(.831,.916,1),6)
t.light("Window glow",(4,9,5),(4,3,0),540,(1,.922,.787),4)
plan=t.camera((5,3.5,17),(5,3.5,0),ortho=12.12)
plan.name="Plan • overhead"
cam=t.camera((9.3,-11,19.4),(5,3.5,.65),ortho=14.13)
cam.name="Home • cutaway"
scene.unit_settings.system="METRIC"
configure_cycles(scene)
scene.cycles.samples=40
scene.cycles.max_bounces=6
scene.view_settings.view_transform="AgX"
scene.view_settings.look="AgX - Medium High Contrast"
scene.render.resolution_x,scene.render.resolution_y=1800,1440
scene.render.resolution_percentage=100
scene.render.image_settings.file_format="PNG"
scene.camera=cam
for area in bpy.context.window.screen.areas:
    if area.type=="VIEW_3D":
        space=area.spaces.active
        space.camera=cam
        space.region_3d.view_perspective="CAMERA"
        space.region_3d.view_camera_zoom=9
        space.overlay.show_overlays=False
        space.shading.type="SOLID"
        space.shading.color_type="MATERIAL"
        space.shading.show_cavity=True
        space.shading.cavity_type="BOTH"
        area.tag_redraw()
# Terrace and exterior. Coordinates below use Blender world axes.
# Thin panes let the furniture remain visible in the facade views.
pane=bpy.data.materials["Glazing"]
t.shader(pane).inputs["Roughness"].default_value=.038
t.shader(pane).inputs["IOR"].default_value=1.28
t.shader(pane).inputs["Base Color"].default_value=(.88,.945,.987,1)
t.shader(bpy.data.materials["Deep bronze"]).inputs["Roughness"].default_value=.54
panes=pane.node_tree
output_node=next(n for n in panes.nodes if n.type=="OUTPUT_MATERIAL")
clear_node=panes.nodes.new("ShaderNodeBsdfTransparent")
blend_node=panes.nodes.new("ShaderNodeMixShader")
blend_node.inputs[0].default_value=.81
panes.links.new(t.shader(pane).outputs[0],blend_node.inputs[1])
panes.links.new(clear_node.outputs[0],blend_node.inputs[2])
panes.links.new(blend_node.outputs[0],output_node.inputs["Surface"])
house = scene.collection.children["Compact Home 70"]
assert "11   Terrace" not in bpy.data.collections
terrace = t.group("11   Terrace")
facade = t.group("12   Larch cladding")
garden = t.group("13   Garden and sun")
for part in house.children:
    if part.name.startswith(("03   ", "04   ")):
        part.hide_viewport = part.hide_render = False
for name in ["Landing","Doorstep","Backdrop"]:
    ob = house.all_objects[name]
    ob.hide_viewport = ob.hide_render = True
house.all_objects["Coir mat"].location.z = -.024
ext_rng = Random(107)
charcoal = M("Graphite",(.023,.036,.042),.33,.42)
whitewood = M("Sand canvas",(.94,.823,.625),.87,texture=35)
cedar = [M("Larch "+str(i),(.49*c,.245*c,.096*c),.62,texture=4,stretch=(11,11,.5))
         for i,c in enumerate([1,.94,.83,1.12,.91,1.04])]
deckwood = [M("Deck "+str(i),(.495*c,.305*c,.159*c),.58,texture=4,stretch=(.6,16,1))
            for i,c in enumerate([.84,.96,1,1.09])]
woodedge = M("Thermowood",(.286,.136,.052),.54)
grass = M("Meadow",(.124,.217,.083),.97,texture=27)
soil = M("Mulch",(.082,.049,.021),.92,texture=17)
leaves = [M("Foliage "+str(i),c,.85,texture=23) for i,c in enumerate([
    (.083,.185,.045),(.146,.264,.046),(.028,.121,.055),(.265,.395,.143)])]
glow = M("Opal lights",(1,.595,.216),.24,0,4)
pebble = M("Granite",(.41,.397,.341),.86,texture=17)


def block(name,x,y,z,w,d,h,mat,edge=.005,angle=0):
    return t.box(name,(x,y,z),(w,d,h),mat,edge,rot=(0,0,angle))


def roundel(name,x,y,z,r,h,mat):
    return t.lathe(name,(x,y,z),[(r*.98,0),(r,.005),(r,h-.005),(r*.98,h)],mat,32)


t.collection = terrace
block("Recessed deck base",3.9,-1.84,-.265,7.84,3.07,.29,charcoal)
for i in range(24):
    y=-.24-(i+.5)*3.2/24
    split=2.16+(i%3)*1.57
    for a,b in [(-.1,split),(split,7.9)]:
        block("Deck plank",(a+b)/2,y,-.062,b-a-.006,3.2/24-.006,.056,ext_rng.choice(deckwood),.004)
for i in range(2):
    block("Apron",3.9,-3.425,-.157-.14*i,8,.041,.13,woodedge)
    for x in [-.078,7.878]:
        block("Edge",x,-1.829,-.157-.14*i,.04,3.15,.13,woodedge)
for i in range(2):
    block("Garden step",3.9,-3.632-i*.36,-.289-i*.064,2.04,.368,.237-i*.128,woodedge)
    for j in [-1,1]:
        block("Tread",3.9,-3.638-i*.36+j*.094,-.177-i*.128,2.08,.181,.035,deckwood[2])
for x in [2.65,5.15]:
    block("Recessed step light",x,-3.449,-.165,.147,.014,.034,glow)
# Lounge with a teak frame, cushions and a circular coffee table.
for i in range(17):
    block("Teak slats",.433,-.787-i*.14,.192,.77,.123,.077,woodedge)
for y in [-.772,-3.047]:
    for x in [.15,.73]:
        block("Sofa foot",x,y,.081,.072,.072,.225,ink)
    block("Armrest",.419,y,.421,.762,.089,.473,woodedge,.027)
for i in range(3):
    y=-1.17-.741*i
    block("Sofa cushion",.477,y,.343,.699,.728,.199,whitewood,.076)
    block("Backrest",.143,y,.579,.185,.727,.664,whitewood,.075).rotation_euler.y=-.127
    if i!=1:
        block("Throw pillow",.348,y,.602,.183,.407,.434,clay if i==0 else teal,.082,.12).rotation_euler.y=-.21
block("Outdoor weave",1.601,-1.912,-.019,2.1,2.454,.026,rug,.011)
for i in range(10):
    block("Woven stripe",1.601,-.807-i*.244,-.004,2.067,.021,.004,linen,.001)
roundel("Table base",1.573,-1.898,0,.244,.337,ink)
roundel("Table top",1.573,-1.898,.331,.48,.059,oak)
plant(1.56,8.894,.396,.51)
for y in [-1.13,-2.75]:
    block("Stool",2.475,y,.173,.485,.49,.354,woodedge,.019)
    block("Stool cushion",2.475,y,.397,.511,.517,.112,teal,.044)
# Family table with two benches.
for x in [5.26,6.91]:
    for dy in [-.306,.306]:
        block("Table base",x,-1.855+dy,.332,.069,.069,.747,ink)
    for side in [-1,1]:
        block("Bench support",x,-1.855+side*.817,.169,.065,.37,.429,ink)
for i in range(6):
    block("Table board",6.085,-1.855+(i-2.5)*.154,.732,2.048,.146,.064,oak)
for side in [-1,1]:
    for j in [-1,1]:
        block("Bench seat",6.085,-1.855+side*.817+j*.102,.413,1.951,.197,.067,oak)
    for x in [5.48,6.69]:
        roundel("Placemat",x,-1.855+side*.248,.767,.167,.018,rug)
        roundel("Stoneware",x,-1.855+side*.248,.788,.123,.023,linen)
plant(6.085,8.855,.769,.634)
for x,y,s in [(7.46,-.731,1.75),(7.54,-2.912,1.24),(2.931,-.69,1.08),(4.762,-.624,.79)]:
    plant(x,7-y,-.033,s)

t.collection = facade
# Vertical cladding split exactly at each opening, including the rake of the gables.
def siding(side,base,openings,start=-.24):
    front=side=="front"
    sign=-1 if base<0 else 1
    def board(a,b,low,high,shade=None):
        if high-low<.012:
            return
        center=(a+b)/2
        x,y=(center,base) if front else (base,center)
        w,d=(b-a-.004,.044) if front else (.044,b-a-.004)
        block("Vertical larch",x,y,(low+high)/2,w,d,high-low,shade if shade is not None else ext_rng.choice(cedar),.003)
        if b-a>.052:
            x,y=(a+.018,base+.026*sign) if front else (base+.026*sign,a+.018)
            block("Batten",x,y,(low+high)/2,.029,.029,high-low,cedar[2],.003)
    cursor=start
    for a,b,h in openings+[(10.24 if front else 7.24,0,0)]:
        for left,right,opening in [(cursor,a,False),(a,b,True)]:
            if right<=left:
                continue
            count=max(1,round((right-left)/.135))
            pitch=(right-left)/count
            for i in range(count):
                u=left+i*pitch
                top=2.544 if front else 4.23-.46*abs(u+pitch/2-3.5)
                if opening:
                    # Cut both pieces of each kitchen board from the same plank.
                    shade=ext_rng.choice(cedar) if front and base<0 and left==7.88 else None
                    board(u,u+pitch,-.036,h,shade)
                    board(u,u+pitch,2.17,top,shade)
                else:
                    board(u,u+pitch,-.036,top)
        if b>a:
            outside=base+sign*.032
            for edge in [a,b]:
                x,y=(edge,outside) if front else (outside,edge)
                block("Reveal",x,y,(h+2.17)/2,.073 if front else .065,.065 if front else .073,2.23-h,charcoal)
            for z in ([h,2.17] if h else [2.17]):
                x,y=((a+b)/2,outside) if front else (outside,(a+b)/2)
                block("Drip flashing",x,y,z,b-a+.094 if front else .082,.082 if front else b-a+.094,.071,charcoal)
        cursor=b


siding("front",-.263,[(.53,3.14,.33),(3.44,4.36,0),(4.39,6.84,.28),(7.88,9.42,1.4)])
siding("front",7.263,[(.79,2.59,.88),(4.02,5.55,.88)])
siding("end",-.263,[(1.06,2.91,.58)])
siding("end",10.263,[(1.23,2.64,1),(4.971,5.971,1.38)])
for x in [-.232,10.232]:
    t.mesh("Gable infill",[(x,-.24,2.51),(x,7.24,2.51),(x,3.5,4.213)],[(0,1,2)],woodedge)
for k in [-1,1]:
    for i in range(25):
        block("Raised roof seam",-.45+i*.454,3.5-2*k,3.46,.024,4.406,.044,charcoal).rotation_euler.x=k*atan(.46)
    for x in [-.507,10.507]:
        block("Bargeboard",x,3.5-2*k,3.335,.063,4.464,.255,charcoal).rotation_euler.x=k*atan(.46)
    block("Fascia",5,3.5-4*k,2.425,11.12,.105,.236,charcoal)
    for x in [-.135,10.135]:
        t.tube("Downpipe",[(x,3.5-4*k,2.44),(x,3.5-4*k,2.25),(x,3.5-3.86*k,2.08),(x,3.5-3.86*k,-.171)],.042,charcoal)
block("Ridge",5,3.5,4.373,11.11,.177,.093,charcoal)
for x in [.256,3.293,7.119,9.917]:
    block("Sconce",x,-.369,1.781,.112,.127,.312,charcoal,.016)
    for z in [1.63,1.934]:
        block("Diffuser",x,-.371,z,.094,.108,.025,glow)
number=t.text("House number","70",(7.614,-.331,1.714),.421,charcoal)
number.data.extrude=.016
number.data.bevel_depth=.004

t.collection = garden
block("Lawn",5,1,-.498,140,140,.17,grass,0)
for i in range(11):
    block("Stepping stone",3.9,-4.642-i*.784,-.41,1.447,.674,.065,pebble,.019,ext_rng.uniform(-.019,.019))
for x,y,w,d in [(1.256,-3.931,3.218,.882),(7.277,-3.937,4.977,.91),(-.718,1.4,.86,10.789),(9.222,-1.88,2.398,3.342)]:
    block("Planting bed",x,y,-.415,w,d,.022,soil,.01)
    for j in range(int(w*d*3)):
        xx=x+ext_rng.uniform(-.41,.41)*w
        yy=y+ext_rng.uniform(-.41,.41)*d
        r=ext_rng.uniform(.162,.463)
        t.oval("Cushion shrub",(xx,yy,-.37),(r,r,r*.96),ext_rng.choice(leaves),sides=12)
    blades=[]
    faces=[]
    for i in range(int(w*d*29)):
        xx=x+ext_rng.uniform(-.48,.48)*w
        yy=y+ext_rng.uniform(-.48,.48)*d
        h=ext_rng.uniform(.181,.56)
        for j in range(9):
            a=j*2.4+i
            dx,dy=cos(a)*h*.386,sin(a)*h*.386
            idx=len(blades)
            blades.extend([(xx-.012*sin(a),yy+.012*cos(a),-.401),(xx+.012*sin(a),yy-.012*cos(a),-.401),
                           (xx+dx,yy+dy,h*ext_rng.uniform(.67,1)-.4)])
            faces.append((idx,idx+1,idx+2))
    t.mesh("Sedges",blades,faces,leaves[3])
for x,y,h in [(-4.3,2.25,5.24),(-2.48,7.54,5.95),(11.95,3.69,5.92),(12.03,-1.14,4.214),
              (8.5,10,6.6),(1.75,10.94,5.66),(5.41,11,6.36),(14,8,6.12)]:
    t.lathe("Garden tree",(x,y,-.41),[(.15,0),(.075,h*.64),(.022,h*.91)],walnut,12,.14)
    for j in range(9):
        a=j*2.4
        v=Vector((x+cos(a)*h*.18,y+sin(a)*h*.18,h*(.49+.038*j)))
        t.tube("Branch",[(x,y,h*.33),(x+.38*cos(a),y+.38*sin(a),v.z-.71),v],.045,walnut)
        clusters=[]
        for i in range(25):
            c=v+Vector((ext_rng.uniform(-.64,.64),ext_rng.uniform(-.64,.64),ext_rng.uniform(-.4,.42)))
            r=ext_rng.uniform(.212,.55)
            clusters.append((c,(r,r*.86,r*.81)))
        t.balls("Canopy",clusters,ext_rng.choice(leaves[:3]),sides=10)
for j in range(44):
    x=ext_rng.uniform(-19,36)
    y=ext_rng.uniform(13,21)
    h=ext_rng.uniform(2.2,6.5)
    t.lathe("Distant fir",(x,y,-.42),[(.17,0),(.15,.51),(1.5,.52),(.025,h)],leaves[2],17,.192)
sky=M("Summer blue",(.46,.694,.938),1,0,.56)
block("Distant sky",10,26,12,110,.1,28,sky,0)
sun=t.light("Sun through trees",(-5,-12,10),(5,3,0),3.4,(1,.797,.545),1,"SUN")
sun.data.angle=.104
for x in [1.68,5.792,8.46]:
    t.light("Inside glow",(x,1.25,2.142),(x,1.21,0),74,(1,.633,.315),1.27)
eye=t.camera((8.279,-8.422,1.691),(3.92,-.57,1.135),lens=35)
eye.name="Approach • deck"
outside=t.camera((-4.34,-16.84,6.32),(4.57,1.1,1.24),lens=45)
outside.name="Garden • terrace"
scene.camera=outside
scene.render.resolution_x,scene.render.resolution_y=1800,1200
for area in bpy.context.window.screen.areas:
    if area.type=="VIEW_3D":
        space=area.spaces.active
        space.camera=outside
        space.region_3d.view_perspective="CAMERA"
        space.region_3d.view_camera_zoom=1
        space.region_3d.view_camera_offset=(0,0)
        space.overlay.show_overlays=False
        space.shading.type="SOLID"
        space.shading.color_type="MATERIAL"
        area.tag_redraw()
# Terrace canopy. Shared by the original build and the in-place MCP update.
assert "14   Terrace canopy" not in bpy.data.collections
assert "11   Terrace" in scene.collection.children["Compact Home 70"].children
canopy=t.group("14   Terrace canopy")
frame=bpy.data.materials["Graphite"]
timber=bpy.data.materials["Larch 0"]
sheet=bpy.data.materials["Deep bronze"]
# The existing eave covers the strip between the facade and the ledger.
rear_y,front_y=-.535,-3.605
rear_z,front_z=2.49,2.269
pitch=atan((rear_z-front_z)/(rear_y-front_y))
span=(rear_y-front_y)/cos(pitch)
cy,cz=(rear_y+front_y)/2,(rear_z+front_z)/2
left,right=-.196,7.996
bay=(right-left)/10
for i in range(10):
    x=left+(i+.5)*bay
    block("Canopy panel",x,cy,cz,bay,span,.027,sheet,.003).rotation_euler.x=pitch
for i in range(11):
    x=left+i*bay
    block("Canopy rafter",x,cy,cz-.047,.049,span,.083,frame).rotation_euler.x=pitch
    block("Canopy seam",x,cy,cz+.018,.052,span,.021,frame).rotation_euler.x=pitch
block("Canopy ledger",3.9,-.589,2.381,8.247,.081,.134,frame)
block("Canopy flashing",3.9,-.555,2.514,8.247,.111,.046,frame)
block("Canopy beam",3.9,-3.327,2.143,8.247,.129,.121,frame)
block("Canopy drip edge",3.9,-3.598,2.231,8.247,.063,.115,frame)
for x in [.043,2.788,5.012,7.757]:
    block("Canopy post",x,-3.327,1.058,.114,.114,2.05,timber,.006)
    block("Canopy shoe",x,-3.327,.025,.127,.127,.118,frame)
    block("Canopy collar",x,-3.327,2.057,.125,.125,.052,frame)
# Wall-mounted indoor units. Local -Y is the air outlet.
air=t.group("15   Air conditioning")
enamel=t.mat("AC satin white",(.93,.96,.975),.29)
slot=t.mat("AC graphite",(.028,.052,.062),.47)
led=t.mat("AC indicator",(.09,.92,.68),.3,0,1.4)


def indoor_unit(room,origin,angle,width):
    unit=t.obj("AC | "+room,location=origin)
    unit.rotation_euler.z=angle
    unit.empty_display_size=.08
    unit.scale.z=.82
    t.box("AC casing",(0,-.103,0),(width,.206,.298),enamel,.041,unit)
    t.box("AC front cover",(0,-.195,.033),(width-.022,.053,.207),enamel,.024,unit)
    t.box("AC outlet",(0,-.202,-.099),(width-.099,.022,.057),slot,.01,unit)
    t.box("AC louver",(0,-.22,-.114),(width-.107,.054,.012),enamel,.005,unit,rot=(.24,0,0))
    for i in range(4):
        t.box("AC intake",(0,-.059-i*.023,.149),(width-.15,.009,.003),slot,.001,unit)
    t.box("AC status",(width/2-.093,-.223,.002),(.064,.006,.024),slot,.003,unit)
    t.box("AC power light",(width/2-.077,-.227,.002),(.011,.003,.007),led,.001,unit)


indoor_unit("Bedroom 1",(1.69,7,2.34),0,.87)
indoor_unit("Bedroom 2",(4.785,7,2.34),0,.78)
indoor_unit("Living room",(0,1.985,2.34),pi/2,1.053)
# Open curtains. Local X follows the opening. Keep each pair in the reveal
# below the lintel and clear of the adjacent furniture and worktops.
curtains=t.group("16   Open curtains")
flax=t.mat("Oat linen",(.893,.756,.561),.92,texture=72)
t.shader(flax).inputs["Sheen Weight"].default_value=.37
band=t.mat("Linen tape",(.35,.52,.435),.82)
hardware=bpy.data.materials["Graphite"]
railwood=bpy.data.materials["Larch 0"]


def drapes(label,x,y,angle,width,sill):
    window=t.obj("Curtains | "+label,location=(x,y,0))
    window.rotation_euler.z=angle
    window.empty_display_size=.035
    top=2.107
    bottom=sill+.066
    half=width/2-.028
    t.tube("Curtain track",[(-half,0,top),(half,0,top)],.012,hardware,window)
    for side in [-1,1]:
        def pleat(u,v):
            # Pleats narrow around the tie and spread at the hem.
            gather=1/(1+((v-.38)/.21)**2)
            spread=min(.357,width*.186)*(1-.59*gather)
            xx=half-.014-spread*u
            depth=.026*(1-.53*gather)*sin(8*pi*u+.51*v)+.008*sin(2*pi*v)
            z=bottom+(top-bottom)*v+.007*(1-v)*cos(8*pi*u)
            return (side*xx,depth,z)
        verts=[pleat(i/40,j/32) for j in range(33) for i in range(41)]
        faces=[]
        for j in range(32):
            for i in range(40):
                k=j*41+i
                faces.append((k,k+1,k+42,k+41))
        panel=t.mesh("Open panel | "+label,verts,faces,flax,window)
        for face in panel.data.polygons:
            face.use_smooth=True
        panel.modifiers.new("Cloth thickness","SOLIDIFY").thickness=.002
        tip=pleat(1,.38)
        outer=pleat(0,.38)
        t.box("Tieback",((tip[0]+outer[0])/2,0,tip[2]),
              (abs(tip[0]-outer[0])+.014,.058,.036),band,.012,window)
        t.tube("Piped hem",[pleat(i/40,.011) for i in range(41)],.004,flax,window)


drapes("Bedroom 1",1.69,7.055,0,1.8,.88)
drapes("Bedroom 2",4.785,7.055,0,1.53,.88)
drapes("Living side",-.055,1.985,pi/2,1.85,.58)
drapes("Living front",1.835,-.055,pi,2.61,.33)
drapes("Dining",5.615,-.055,pi,2.45,.28)
drapes("Kitchen front",8.65,-.055,pi,1.54,1.4)
drapes("Kitchen sink",10.055,1.935,-pi/2,1.41,1)
drapes("Bathroom",10.055,5.471,-pi/2,1,1.38)

# Low terrace railing. The front runs finish against the canopy posts,
# leaving the complete width of both steps free.
fence=t.group("17   Terrace railing")


def railing(label,x0,y0,x1,y1):
    length=abs(x1-x0)+abs(y1-y0)
    angle=0 if y0==y1 else pi/2
    run=t.obj("Rail | "+label,location=(x0,y0,0))
    run.rotation_euler.z=angle
    run.empty_display_size=.045
    t.box("Larch handrail",(length/2,0,.627),(length,.086,.05),railwood,.009,run)
    t.box("Lower rail",(length/2,0,.061),(length,.04,.045),hardware,.005,run)
    count=round(length/.122)
    for i in range(count):
        if abs((i+.5)/count-.5)*length<.045:
            continue
        t.box("Baluster",((i+.5)*length/count,0,.343),(.019,.024,.53),hardware,.003,run)
    t.box("Rail support",(length/2,0,.286),(.063,.065,.639),railwood,.006,run)


railing("Lounge front",.1,-3.327,2.731,-3.327)
railing("Dining front",5.069,-3.327,7.7,-3.327)
for x,label in [(.043,"Lounge"),(7.757,"Dining")]:
    railing(label+" side",x,-3.27,x,-.398)
    block("Rail end post",x,-.359,.309,.078,.078,.686,railwood,.007)
# Dining ceiling fan.
assert "18   Dining fan" not in bpy.data.collections
t.group("18   Dining fan")
fan=t.obj("Dining fan",location=(5.81,1.52,2.64))
metal=bpy.data.materials["Graphite"]
trim=bpy.data.materials["Brass"]
blade_wood=bpy.data.materials["Walnut"]
mount=t.lathe("Sloped mount",(0,0,.642),[(.065,-.047),(.098,-.012),(.098,.025)],metal,48,parent=fan)
mount.rotation_euler.x=atan(.46)
t.lathe("Downrod",(0,0,0),[(.019,.075),(.019,.65)],metal,parent=fan)
t.lathe("Fan motor",(0,0,0),[(.082,-.096),(.133,-.066),(.136,-.05),(.136,.044),(.107,.078),(.035,.096)],metal,64,parent=fan)
t.lathe("Motor trim",(0,0,0),[(.137,-.052),(.137,-.043)],trim,64,parent=fan)
t.lathe("Hub cap",(0,0,0),[(.035,-.105),(.062,-.098),(.062,-.089)],trim,parent=fan)
rotor=t.obj("Blade assembly",parent=fan)
# Sweep four corners through sections of varying pitch and chord.
sections=[(.097,0,.065,.27),(.18,0,.078,.26),(.34,.017,.143,.21),
          (.54,.063,.155,.15),(.664,.107,.124,.12),(.69,.119,.086,.1),(.699,.123,.045,.1)]
for i in range(3):
    verts=[]
    faces=[(3,2,1,0)]
    for x,offset,chord,slope in sections:
        for side,h in [(-1,-.011),(1,-.011),(1,.011),(-1,.011)]:
            y=side*chord/2
            verts.append((x,offset+y,h+y*slope))
        j=len(verts)-8
        if j>=0:
            for k in range(4):
                a=j+k
                b=j+(k+1)%4
                faces.append((a,b,b+4,a+4))
    faces.append(tuple(range(len(verts)-4,len(verts))))
    blade=t.mesh("Fan blade",verts,faces,blade_wood,rotor)
    t.bevel(blade,.008,4)
    blade.rotation_euler.z=.28+i*2*pi/3


# Village extension.
exec(compile(Path(__file__).with_name("village.py").read_text(encoding="utf-8-sig"), "village.py", "exec"))
exec(compile(Path(__file__).with_name("kitchen_windows.py").read_text(encoding="utf-8-sig"), "kitchen_windows.py", "exec"))
if bpy.app.background:
    scene.camera=scene.objects["Tour | garden"]
    output=Path(os.environ.get("BLENDER_SCENE_OUTPUT",ROOT/"scenes/compact-home/compact-home-generated.blend")).resolve()
    assert not output.exists() and output.suffix==".blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(output),compress=True)
