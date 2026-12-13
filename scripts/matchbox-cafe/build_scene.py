"""Build the Matchbox Café diorama in Blender 5.2."""

import math
import os
import random
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scene_tools import configure_cycles


REPO = Path(__file__).resolve().parents[2]
DEFAULT_OUTPUT = REPO / "scenes" / "matchbox-cafe" / "matchbox-cafe-generated.blend"


def build_scene():
    rng = random.Random(27)
    scene = bpy.data.scenes.new("Matchbox Café")
    groups = {}
    for name in ("Matchbox", "Café counter", "Terrace", "Matchstick lamp", "Studio"):
        collection = bpy.data.collections.new(name)
        scene.collection.children.link(collection)
        groups[name] = collection

    def material(name, color, roughness=.43, metal=0, emission=0, texture=0):
        mat = bpy.data.materials.new(name)
        mat.diffuse_color = (*color, 1)
        mat.use_nodes = True
        nodes = mat.node_tree.nodes
        shader = next(node for node in nodes if node.type == "BSDF_PRINCIPLED")
        shader.inputs["Base Color"].default_value = (*color, 1)
        shader.inputs["Roughness"].default_value = roughness
        shader.inputs["Metallic"].default_value = metal
        if emission:
            shader.inputs["Emission Color"].default_value = (*color, 1)
            shader.inputs["Emission Strength"].default_value = emission
        if texture:
            noise = nodes.new("ShaderNodeTexNoise")
            noise.inputs["Scale"].default_value = texture
            noise.inputs["Detail"].default_value = 2.4
            bump = nodes.new("ShaderNodeBump")
            bump.inputs["Strength"].default_value = .24
            bump.inputs["Distance"].default_value = .013
            coord = nodes.new("ShaderNodeTexCoord")
            links = mat.node_tree.links
            links.new(coord.outputs["Object"], noise.inputs["Vector"])
            links.new(noise.outputs["Fac"], bump.inputs["Height"])
            links.new(bump.outputs["Normal"], shader.inputs["Normal"])
        return mat

    paper = material("Sleeve • oxblood paper", (.43, .072, .061), .63, texture=78)
    dark_red = material("Sleeve • dark red ink", (.20, .026, .023), .65, texture=95)
    tan = material("Cut cardboard", (.58, .345, .17), .75, texture=75)
    cream = material("Ivory print and enamel", (.88, .727, .48), .47)
    white = material("Ivory porcelain", (.90, .86, .72), .25)
    saffron = material("Ochre accents", (.92, .39, .065), .45)
    ink = material("Deep petroleum blue", (.020, .067, .071), .52)
    green = material("Glazed forest tiles", (.035, .222, .186), .26)
    mint = material("Mint paint", (.14, .38, .31), .37)
    coraltile = material("Clay floor tiles", (.46, .172, .102), .64, texture=48)
    pale_tile = material("Limestone floor tiles", (.69, .50, .32), .67, texture=50)
    walnut = material("Walnut counter", (.165, .069, .029), .44, texture=19)
    wood = material("Matchstick birch", (.67, .42, .192), .57, texture=38)
    brass = material("Warm brushed brass", (.57, .31, .105), .33, .70)
    steel = material("Polished espresso steel", (.39, .47, .46), .20, .82)
    espresso = material("Espresso", (.062, .023, .011), .32)
    pastry = material("Baked pastry", (.67, .268, .058), .44, texture=83)
    leaves = material("Pothos leaves", (.10, .29, .096), .47)
    ember = material("Glowing match head", (1, .31, .062), .54, emission=2.5, texture=78)
    ember_base = material("Red match compound", (.50, .085, .045), .56, texture=65)
    striker = material("Match striker", (.139, .059, .029), .92, texture=120)
    ground = material("Petrol studio backdrop", (.029, .101, .121), .79)

    def obj(name, data, group, mat=None):
        item = bpy.data.objects.new(name, data)
        groups[group].objects.link(item)
        if mat is not None:
            data.materials.append(mat)
        return item

    def mesh(name, verts, faces, group, mat):
        data = bpy.data.meshes.new(name)
        data.from_pydata(verts, [], faces)
        data.update()
        return obj(name, data, group, mat)

    def bevel(item, width):
        if width:
            modifier = item.modifiers.new("Rounded edges", "BEVEL")
            modifier.width = width
            modifier.segments = 3
            item.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
        return item

    def box(name, position, size, mat, group, width=.008, angle=0):
        x, y, z = (dimension / 2 for dimension in size)
        item = mesh(name, [(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)],
                    [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)], group, mat)
        item.location = position
        item.rotation_euler.z = angle
        return bevel(item, width)

    def lathe(name, position, profile, mat, group, sides=48):
        verts = []
        for radius, height in profile:
            for i in range(sides):
                angle = math.tau*i/sides
                verts.append((radius*math.cos(angle), radius*math.sin(angle), height))
        faces = []
        for level in range(len(profile)-1):
            row = level*sides
            for i in range(sides):
                j = (i+1)%sides
                faces.append((row+i,row+j,row+sides+j,row+sides+i))
        faces.extend([tuple(reversed(range(sides))),tuple((len(profile)-1)*sides+i for i in range(sides))])
        item = mesh(name, verts, faces, group, mat)
        item.location = position
        for polygon in item.data.polygons:
            polygon.use_smooth = polygon.index < len(faces)-2
        return item

    def disc(name, position, radius, height, mat, group, bevel_size=.005):
        half = height/2
        edge = min(bevel_size, half*.7, radius*.25)
        return lathe(name, position, [(radius-edge,-half),(radius,-half+edge),(radius,half-edge),(radius-edge,half)], mat, group)

    def balls(name, entries, mat, group):
        bm = bmesh.new()
        for position, scale in entries:
            transform = Matrix.Translation(Vector(position)) @ Matrix.Diagonal((*scale,1))
            bmesh.ops.create_uvsphere(bm,u_segments=16,v_segments=8,radius=1,matrix=transform)
        data = bpy.data.meshes.new(name)
        bm.to_mesh(data)
        bm.free()
        for polygon in data.polygons:
            polygon.use_smooth = True
        return obj(name,data,group,mat)

    def line(name, points, radius, mat, group):
        data = bpy.data.curves.new(name,"CURVE")
        data.dimensions = "3D"
        data.bevel_depth = radius
        data.bevel_resolution = 3
        spline = data.splines.new("POLY")
        spline.points.add(len(points)-1)
        for point, position in zip(spline.points,points):
            point.co = (*position,1)
        return obj(name,data,group,mat)

    def ring(name, center, rx, ry, radius, mat, group, start=0, end=math.tau):
        x,y,z = center
        return line(name, [(x+rx*math.cos(a),y+ry*math.sin(a),z) for a in (start+(end-start)*i/56 for i in range(57))], radius, mat, group)

    def text(name, label, position, size, mat, group, front=False, tracking=1.0):
        data = bpy.data.curves.new(name,"FONT")
        data.body = label
        data.size = size
        data.align_x = "CENTER"
        data.align_y = "CENTER"
        data.space_character = tracking
        data.extrude = .0007
        item = obj(name,data,group,mat)
        item.location = position
        if front:
            item.rotation_euler.x = math.pi/2
        return item

    # A four-sided sleeve and separate cardboard drawer give the box a visible opening.
    box("Sleeve • printed top", (0,1.27,.643), (2.87,2.08,.079), paper,"Matchbox",.025)
    box("Sleeve • lower panel", (0,1.27,.119), (2.87,2.08,.075), dark_red,"Matchbox",.017)
    for sign in (-1,1):
        box("Sleeve • side", (sign*1.407,1.27,.374), (.065,2.07,.521), paper,"Matchbox",.016)
        box("Sleeve • exposed front edge", (sign*1.406,.228,.378), (.028,.009,.468), tan,"Matchbox",.003)
    box("Sleeve • front cut edge", (0,.229,.644), (2.77,.011,.047), tan,"Matchbox",.003)
    box("Striking surface", (1.445,1.27,.382), (.015,1.83,.267), striker,"Matchbox",.012)
    dots = []
    for iy in range(38):
        for iz in range(5):
            dots.append(((1.454,.397+iy*.046+(.016 if iz%2 else 0),.289+iz*.045),(.003,.007,.007)))
    balls("Striker • etched stipple", dots, tan,"Matchbox")

    box("Drawer • cardboard base", (0,-.52,.2), (2.68,3.22,.099), tan,"Matchbox",.021)
    for sign in (-1,1):
        box("Drawer • side wall", (sign*1.309,-.52,.333), (.067,3.21,.241), tan,"Matchbox",.015)
        box("Drawer • folded lip", (sign*1.309,-.52,.455), (.071,3.19,.029), cream,"Matchbox",.008)
    box("Drawer • front wall", (0,-2.105,.309), (2.59,.083,.186), paper,"Matchbox",.017)
    box("Drawer • front cut edge", (0,-2.109,.405), (2.57,.078,.02), tan,"Matchbox",.005)
    box("Drawer • rear wall", (0,1.058,.329), (2.60,.069,.212), tan,"Matchbox",.014)
    text("Drawer lettering","EMBER  /  MATCH CO.", (0,-2.149,.316),.122,cream,"Matchbox",front=True,tracking=1.24)

    print_z = .684
    for border, color in ((.0,cream),(.048,dark_red)):
        w,h = 1.315-border,.887-border
        line("Sleeve • label border",[(-w,1.27-h,print_z),(w,1.27-h,print_z),(w,1.27+h,print_z),(-w,1.27+h,print_z),(-w,1.27-h,print_z)],.012,color,"Matchbox")
    text("Sleeve • main lettering","E M B E R", (0,1.34,print_z),.343,cream,"Matchbox")
    text("Sleeve • product name","SAFETY MATCHES", (0,1.03,print_z),.115,cream,"Matchbox",tracking=1.26)
    text("Sleeve • motto","A SMALL SPARK", (0,.64,print_z),.089,cream,"Matchbox",tracking=1.19)
    for y in (.832,1.76):
        line("Sleeve • ornament rule",[(-.73,y,print_z),(.73,y,print_z)],.008,cream,"Matchbox")
    for x in (-1.005,1.005):
        diamond = [(x,1.541,print_z),(x+.055,1.461,print_z),(x,1.381,print_z),(x-.055,1.461,print_z)]
        mesh("Sleeve • diamond ornament",diamond,[(0,3,2,1)],"Matchbox",saffron)
    icon = [(-.09,1.83),(-.113,1.91),(-.019,2.01),(.004,2.098),(.081,2.005),(.109,1.925),(.059,1.843)]
    mesh("Sleeve • ember imprint",[(x,y,print_z) for x,y in icon],[tuple(reversed(range(len(icon))))],"Matchbox",saffron)
    line("Sleeve • icon highlight",[(-.03,1.854,print_z+.002),(-.046,1.912,print_z+.002),(.004,1.970,print_z+.002)],.008,cream,"Matchbox")

    # Checkerboard terrazzo inside the exposed drawer.
    box("Tile bed", (0,-.943,.261), (2.53,2.266,.035), walnut,"Terrace",.009)
    for row in range(9):
        for col in range(10):
            x=(col-4.5)*.25
            y=-2.049+row*.25+.125
            color = pale_tile if (row+col)%2==0 else coraltile
            box("Terracotta checker tile",(x,y,.29),(.244,.244,.028),color,"Terrace",.004)

    # Tiled counter, espresso station and the sign that identifies the café.
    box("Service counter • body", (0,-.126,.506), (1.962,.502,.417), ink,"Café counter",.035)
    for col in range(11):
        x=(col-5)*.169
        for row in range(2):
            box("Counter • glazed tile",(x,-.385,.449+row*.111),(.161,.020,.103),green if (row+col)%4 else mint,"Café counter",.006)
    box("Counter • kick plate",(0,-.391,.333),(1.892,.032,.065),brass,"Café counter",.006)
    box("Counter • walnut top",(0,-.131,.748),(2.065,.57,.088),walnut,"Café counter",.021)
    box("Counter • amber light rail",(0,-.405,.708),(1.935,.018,.018),ember,"Café counter",.004)
    for sx in (-1,1):
        box("Sign • brass support",(sx*.273,.083,.933),(.021,.025,.344),brass,"Café counter",.005)
    box("Café sign • brass frame",(0,.08,1.098),(.92,.076,.261),brass,"Café counter",.023)
    box("Café sign • navy enamel",(0,.036,1.098),(.86,.027,.208),ink,"Café counter",.014)
    text("Café lettering","EMBER CAFÉ",(0,.019,1.111),.115,cream,"Café counter",front=True,tracking=1.11)

    ex, ey = -.541,-.117
    box("Espresso machine • enamel case",(ex,ey,.924),(.576,.302,.254),paper,"Café counter",.033)
    box("Espresso machine • steel fascia",(ex,ey-.154,.979),(.534,.027,.11),steel,"Café counter",.012)
    box("Espresso machine • drip tray",(ex,ey-.136,.809),(.521,.234,.044),steel,"Café counter",.009)
    box("Espresso machine • warming rack",(ex,ey,1.061),(.52,.251,.023),steel,"Café counter",.009)
    for port in (-1,1):
        x=ex+port*.137
        disc("Espresso group head",(x,ey-.176,.918),.057,.039,steel,"Café counter")
        line("Portafilter handle",[(x,ey-.187,.908),(x,ey-.255,.891),(x+port*.07,ey-.312,.886)],.016,ink,"Café counter")
        balls("Espresso machine • illuminated button",[ ((x,ey-.171,.999),(.012,.007,.012)) ], ember,"Café counter")
    line("Steam wand",[(ex+.215,ey-.155,.955),(ex+.269,ey-.214,.891),(ex+.266,ey-.215,.84)],.009,steel,"Café counter")

    def cup(x,y,z,color=white,group="Terrace",scale=1):
        saucer, rim = .088*scale,.059*scale
        disc("Coffee saucer",(x,y,z+.008*scale),saucer,.016*scale,color,group)
        profile = [(.037, .012),(.042,.017),(.053,.050),(.059,.088),(.057,.091),(.051,.089),(.049,.076),(.043,.034),(.031,.029)]
        lathe("Coffee cup",(x,y,z),[(r*scale,h*scale) for r,h in profile],color,group)
        disc("Coffee surface",(x,y,z+.079*scale),.051*scale,.008*scale,espresso,group)
        points = [(x+scale*(.056+.033*math.sin(a)),y,z+scale*(.053+.028*math.cos(a))) for a in (math.pi*i/20 for i in range(21))]
        line("Cup • loop handle",points,.008*scale,color,group)
        ring("Coffee • crema", (x,y,z+.084*scale),.022*scale,.015*scale,.0025*scale,pastry,group,.2,5.5)

    cup(ex-.15,ey,1.076,white,"Café counter",.65)
    cup(ex+.12,ey+.019,1.076,cream,"Café counter",.60)
    cup(ex-.06,ey-.21,.833,white,"Café counter",.60)
    disc("Grinder • base",(.51,-.033,.814),.112,.044,ink,"Café counter")
    lathe("Grinder • coffee hopper",(.51,-.033,.83),[(.075,0),(.074,.106),(.112,.131),(.098,.204)],walnut,"Café counter")
    disc("Grinder • lid",(.51,-.033,1.040),.108,.022,brass,"Café counter")
    box("Pastry display • tray",(.69,-.247,.808),(.365,.207,.034),white,"Café counter",.016)
    rolls=[]
    for i in range(4):
        for j in range(2):
            rolls.append(((.57+i*.071,-.294+j*.089,.839),(.035,.034,.025)))
    balls("Pastry display • cardamom buns",rolls,pastry,"Café counter")
    box("Counter • order card",(.305,-.285,.815),(.139,.098,.025),cream,"Café counter",.005,angle=.11)

    # Tiny bistro seating, cups and a croissant.
    def table(x,y,z):
        disc("Bistro table • weighted foot",(x,y,.333),.14,.056,ink,"Terrace")
        lathe("Bistro table • brass pedestal",(x,y,.36),[(.057,0),(.041,.08),(.029,z-.42),(.09,z-.39)],brass,"Terrace")
        disc("Bistro table • edge",(x,y,z),.247,.063,brass,"Terrace")
        disc("Bistro table • dark top",(x,y,z+.025),.239,.038,ink,"Terrace")
        ring("Bistro table • decorative inlay",(x,y,z+.046),.217,.217,.003,brass,"Terrace")

    def chair(x,y,angle,color):
        def p(a,b,c):
            return x+a*math.cos(angle)-b*math.sin(angle),y+a*math.sin(angle)+b*math.cos(angle),c
        for sx in (-1,1):
            for sy in (-1,1):
                line("Chair • slender leg",[p(sx*.112,sy*.107,.32),p(sx*.088,sy*.078,.493)],.014,brass,"Terrace")
        box("Chair • painted seat",(x,y,.508),(.223,.21,.04),color,"Terrace",.024,angle)
        for sx in (-1,1):
            line("Chair • curved back support",[p(sx*.093,.08,.50),p(sx*.097,.125,.64),p(sx*.092,.135,.735)],.013,brass,"Terrace")
        box("Chair • upholstered back",p(0,.132,.703),(.224,.043,.095),color,"Terrace",.021,angle)

    table(-.665,-1.251,.651)
    chair(-.96,-.973,math.radians(-44),mint)
    chair(-.34,-1.528,math.radians(136),mint)
    cup(-.728,-1.268,.698)
    cup(-.535,-1.211,.699,cream,scale=.83)
    box("Table • folded napkin",(-.706,-1.409,.703),(.113,.073,.009),cream,"Terrace",.006,angle=.2)

    table(.667,-1.477,.651)
    chair(.875,-1.156,math.radians(37),paper)
    chair(.928,-1.789,math.radians(126),paper)
    cup(.601,-1.538,.698,white)
    disc("Croissant • plate",(.757,-1.395,.706),.094,.016,white,"Terrace")
    pieces=[]
    for i in range(7):
        a = -1.10+i*.37
        thickness = .015+.018*math.cos(a)
        pieces.append(((.744+.063*math.sin(a),-1.427+.045*math.cos(a),.727),(thickness,.031,thickness*.84)))
    balls("Croissant • laminated pastry",pieces,pastry,"Terrace")
    box("Table • printed menu",(.78,-1.551,.704),(.082,.112,.005),cream,"Terrace",.003,angle=-.27)

    def plant(x,y,z,scale):
        lathe("Plant • terracotta pot",(x,y,z),[(.061*scale,0),(.071*scale,.014*scale),(.091*scale,.124*scale),(.086*scale,.133*scale)],coraltile,"Terrace")
        disc("Plant • soil",(x,y,z+.134*scale),.072*scale,.013*scale,walnut,"Terrace")
        heads=[]
        for i in range(10):
            a=i*2.4
            d=rng.uniform(.048,.136)*scale
            tip=(x+d*math.cos(a),y+d*math.sin(a),z+rng.uniform(.20,.38)*scale)
            line("Plant • stem",[(x,y,z+.133*scale),tip],.004*scale,leaves,"Terrace")
            heads.append((tip,(.055*scale,.028*scale,.018*scale)))
        balls("Plant • foliage",heads,leaves,"Terrace")

    plant(-1.051,-.646,.306,.91)
    plant(1.047,-.645,.306,1.06)

    # A match planted outside the drawer doubles as the front streetlamp.
    lx,ly = 1.768,-1.845
    disc("Streetlamp • base",(lx,ly,.097),.183,.161,ink,"Matchstick lamp")
    disc("Streetlamp • brass base rim",(lx,ly,.167),.143,.045,brass,"Matchstick lamp")
    pole = box("Streetlamp • birch matchstick",(lx,ly,.874),(.102,.103,1.472),wood,"Matchstick lamp",.011,angle=.14)
    pole.rotation_euler.y=.049
    disc("Streetlamp • cap collar",(lx+.033,ly,1.551),.074,.055,brass,"Matchstick lamp")
    balls("Streetlamp • red match compound", [((lx+.036,ly,1.677),(.110,.100,.166))],ember_base,"Matchstick lamp")
    balls("Streetlamp • glowing tip", [((lx+.039,ly-.009,1.737),(.094,.094,.134))],ember,"Matchstick lamp")
    for z in (.285,.347):
        disc("Streetlamp • brass seam",(lx-.03,ly,z),.081,.022,brass,"Matchstick lamp")
    for i in range(3):
        boxes=[(.291,.261,.072),(.272,.232,.065),(.245,.207,.059)]
        box("Pavement • entrance slab",(1.448+i*.146,-1.454-i*.18,.074),boxes[i],pale_tile,"Matchstick lamp",.017,angle=-.25)
    # Two unlit matches on the table make the scale of the diorama clear.
    for i,(x,y,a) in enumerate(((-1.64,.80,.39),(-1.73,.73,.47))):
        box("Loose match • birch shaft",(x,y,.074),(.037,.74,.037),wood,"Matchbox",.008,angle=a)
        balls("Loose match • unlit head", [((x-.365*math.sin(a),y+.365*math.cos(a),.075),(.031,.048,.038))],ember_base,"Matchbox")

    # The amber lights come from the match head and under the counter.
    def light(name, position, target, energy, color, size, shape="DISK", height=None):
        data = bpy.data.lights.new(name,"AREA")
        data.energy=energy
        data.color=color
        data.shape=shape
        data.size=size
        if height is not None:
            data.size_y=height
        item=obj(name,data,"Studio")
        item.location=position
        item.rotation_euler=(Vector(target)-item.location).to_track_quat("-Z","Y").to_euler()
        return item

    practical = bpy.data.lights.new("Matchstick • amber practical","POINT")
    practical.energy=18
    practical.color=(1,.339,.081)
    practical.shadow_soft_size=.17
    obj("Matchstick • amber practical",practical,"Matchstick lamp").location=(lx+.145,ly-.17,1.7)
    box("Studio floor",(0,0,.006),(200,200,.082),ground,"Studio",0)
    light("Key • warm softbox",(-3.4,-4.5,7.3),(0,-.25,.4),645,(1,.85,.69),4.5)
    light("Fill • cool softbox",(4.0,-3.1,4.8),(0,-.2,.5),390,(.69,.88,1),4.0)
    light("Rim • blue strip",(1.2,4.5,5.5),(0,.2,.5),940,(.46,.74,1),3.3,"RECTANGLE",2.3)
    light("Café • warm interior fill",(-1.34,-.43,3.0),(0,-.56,.30),43,(1,.68,.39),1.3)
    world=bpy.data.worlds.new("Evening studio")
    world.use_nodes=True
    background=next(node for node in world.node_tree.nodes if node.type=="BACKGROUND")
    background.inputs["Color"].default_value=(.18,.30,.38,1)
    background.inputs["Strength"].default_value=.26
    scene.world=world
    camera_data=bpy.data.cameras.new("Product camera")
    camera_data.type="ORTHO"
    camera_data.ortho_scale=6.20
    camera=obj("Product camera",camera_data,"Studio")
    camera.location=(5.06,-8.33,7.10)
    camera.rotation_euler=(Vector((.05,-.04,.48))-camera.location).to_track_quat("-Z","Y").to_euler()
    scene.camera=camera
    scene.unit_settings.system="METRIC"
    configure_cycles(scene)
    scene.cycles.samples=48
    scene.cycles.max_bounces=7
    scene.render.resolution_x=1200
    scene.render.resolution_y=1120
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format="PNG"
    scene.view_settings.view_transform="AgX"
    return scene


def save_scene(output, render=False):
    output = Path(output).expanduser().resolve()
    if output.suffix.lower() != ".blend":
        raise ValueError("Choose an output path ending in .blend.")
    image = output.with_suffix(".png")
    for target in ((output,image) if render else (output,)):
        if target.exists():
            raise FileExistsError(target)
    output.parent.mkdir(parents=True,exist_ok=True)
    scene = build_scene()
    window = bpy.context.window
    window.scene = scene
    for area in window.screen.areas:
        if area.type == "VIEW_3D":
            space = area.spaces.active
            space.shading.color_type = "MATERIAL"
            space.overlay.show_overlays = False
            space.region_3d.view_perspective = "CAMERA"
            space.region_3d.view_camera_zoom = 2
    scene.render.filepath = "//" + image.name
    bpy.ops.wm.save_as_mainfile(filepath=str(output),compress=True)
    if render:
        bpy.ops.render.render(scene=scene.name,write_still=True)
    print(f"Saved {scene.name} with {len(scene.objects)} objects to {output}")


if __name__ == "__main__":
    save_scene(os.environ.get("MATCHBOX_OUTPUT", DEFAULT_OUTPUT), os.environ.get("MATCHBOX_RENDER") == "1")

