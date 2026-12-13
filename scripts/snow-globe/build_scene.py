"""Build the Cabin in a Snow Globe scene with Blender 5.2.

The scene includes an eight-second camera orbit with falling snow.
Run from the repository root:
    blender --background --factory-startup --python-exit-code 1 --python scripts/snow-globe/build_scene.py

Set SNOW_GLOBE_OUTPUT to choose a new .blend path.
Set SNOW_GLOBE_RENDER=1 to save a still PNG as well.
The script stops if a selected output already exists.
"""

import bpy
import bmesh
import math
import os
import random
import runpy
import sys
from pathlib import Path
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scene_tools import configure_cycles

rng = random.Random(168)
repo = Path(__file__).resolve().parents[2]
default_output = repo / "scenes" / "snow-globe" / "snow-globe-cabin-generated.blend"
output_path = os.environ.get("SNOW_GLOBE_OUTPUT", os.environ.get("SNOKULE_OUTPUT", str(default_output)))
output = Path(output_path).expanduser().resolve()
render_output = output.with_suffix(".png")
render_image = os.environ.get("SNOW_GLOBE_RENDER", os.environ.get("SNOKULE_RENDER")) == "1"
if output.suffix.lower() != ".blend":
    raise ValueError("SNOW_GLOBE_OUTPUT must point to a .blend file")
if output.exists():
    raise FileExistsError(output)
if render_image and render_output.exists():
    raise FileExistsError(render_output)
output.parent.mkdir(parents=True, exist_ok=True)

scene = bpy.data.scenes.new("Hytte i en snøkule")
groups = {}
for title in ("02 Hytte", "03 Landskap", "04 Glass og snøfnugg", "01 Sokkel", "05 Studio"):
    group = bpy.data.collections.new(title)
    scene.collection.children.link(group)
    groups[title[:2]] = group

def material(name, rgb, roughness=.45, metal=0, glow=0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*rgb, 1)
    mat.use_nodes = True
    shader = next(node for node in mat.node_tree.nodes if node.type == "BSDF_PRINCIPLED")
    shader.inputs["Base Color"].default_value = (*rgb, 1)
    shader.inputs["Roughness"].default_value = roughness
    shader.inputs["Metallic"].default_value = metal
    if glow:
        shader.inputs["Emission Color"].default_value = (*rgb, 1)
        shader.inputs["Emission Strength"].default_value = glow
    return mat

def texture(mat, scale, strength, distance):
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    coords = nodes.new("ShaderNodeTexCoord")
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = scale
    noise.inputs["Detail"].default_value = 2.4
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = strength
    bump.inputs["Distance"].default_value = distance
    shader = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    links.new(coords.outputs["Object"], noise.inputs["Vector"])
    links.new(noise.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], shader.inputs["Normal"])

def obj(name, data, group, mat=None):
    item = bpy.data.objects.new(name, data)
    groups[group].objects.link(item)
    if mat:
        data.materials.append(mat)
    return item

def mesh(name, verts, faces, group, mat):
    data = bpy.data.meshes.new(name)
    data.from_pydata(verts, [], faces)
    data.update()
    return obj(name, data, group, mat)

def soften(item, amount, segments=2):
    bevel = item.modifiers.new("Avrundede kanter", "BEVEL")
    bevel.width = amount
    bevel.segments = segments
    normals = item.modifiers.new("Vektede normaler", "WEIGHTED_NORMAL")
    normals.keep_sharp = True
    return item

def box(name, position, size, mat, group, edge=.012, rot=(0,0,0)):
    x,y,z = [dimension/2 for dimension in size]
    item = mesh(name, [(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)],
                [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)], group, mat)
    item.location = position
    item.rotation_euler = rot
    if edge:
        soften(item, edge)
    return item

def lathe(name, profile, mat, group, sides=96, wobble=0, cap=True, smooth=True):
    verts = []
    for k,(radius,z) in enumerate(profile):
        for i in range(sides):
            a = i*math.tau/sides
            r = radius*(1+wobble*(.55*math.sin(5*a+k*.3)+.34*math.cos(9*a-k*.6)))
            verts.append((r*math.cos(a), r*math.sin(a), z))
    faces = []
    for k in range(len(profile)-1):
        for i in range(sides):
            j = (i+1)%sides
            faces.append((k*sides+i,k*sides+j,(k+1)*sides+j,(k+1)*sides+i))
    side_count = len(faces)
    if cap:
        faces.extend([tuple(reversed(range(sides))),tuple((len(profile)-1)*sides+i for i in range(sides))])
    item = mesh(name, verts, faces, group, mat)
    for poly in item.data.polygons:
        poly.use_smooth = smooth and poly.index < side_count
    return item

def balls(name, points, mat, group, low=False):
    data = bpy.data.meshes.new(name)
    bm = bmesh.new()
    for center, scale in points:
        transform = Matrix.Translation(Vector(center)) @ Matrix.Diagonal((*scale, 1))
        bmesh.ops.create_uvsphere(bm, u_segments=8 if low else 16, v_segments=5 if low else 8, radius=1, matrix=transform)
    bm.to_mesh(data)
    bm.free()
    for poly in data.polygons:
        poly.use_smooth = True
    return obj(name, data, group, mat)

def strand(name, points, thickness, mat, group):
    data = bpy.data.curves.new(name, "CURVE")
    data.dimensions = "3D"
    data.bevel_depth = thickness
    data.bevel_resolution = 2
    spline = data.splines.new("POLY")
    spline.points.add(len(points)-1)
    for point, xyz in zip(spline.points, points):
        point.co = (*xyz, 1)
    return obj(name, data, group, mat)

snow = material("Snø • kjølig hvit", (.79,.88,.96), .72)
texture(snow, 42, .20, .023)
fresh = material("Nysnø • hvit", (.92,.96,1), .59)
texture(fresh, 55, .13, .015)
wood = [material("Panel • furu %d"%(i+1), (.16+i*.022,.061+i*.009,.027+i*.005), .57) for i in range(5)]
for mat in wood:
    texture(mat, 11, .18, .021)
trim = material("Beiset tre", (.075,.027,.016), .47)
texture(trim, 24, .15, .018)
roof = material("Tak • skiferblå", (.032,.074,.094), .48)
texture(roof, 26, .22, .027)
stone = [material("Skifer %d"%(i+1), rgb, .77) for i,rgb in enumerate(((.20,.24,.29),(.29,.32,.35),(.13,.17,.20)))]
for mat in stone:
    texture(mat, 18, .23, .019)
windows = material("Vinduslys • rav", (1,.45,.10), .29, glow=3.1)
door = material("Dør • dyp grønn", (.028,.106,.089), .55)
pine = [material("Gran %d"%(i+1), rgb, .66) for i,rgb in enumerate(((.031,.135,.117),(.039,.185,.145),(.059,.225,.175)))]
for mat in pine:
    texture(mat, 23, .24, .025)
blue = material("Sokkel • midnattsblå emalje", (.022,.058,.088), .27, .26)
gold = material("Børstet messing", (.56,.29,.093), .28, .72)
dark = material("Sokkel • matt underside", (.011,.019,.028), .48)
ground = material("Studio • blågrå", (.029,.056,.085), .82)
flake = material("Svevende snø", (.81,.91,1), .39, glow=.15)
ice = material("Istapper", (.43,.70,.88), .23, .16)

lathe("Sokkel • dreid emalje", [(1.66,.104),(1.77,.105),(1.88,.13),(1.96,.21),(1.98,.28),(1.98,.37),(1.94,.42),(1.86,.47),(1.82,.55),(1.80,.63),(1.80,.98),(1.83,1.08),(1.88,1.12),(1.93,1.17),(1.95,1.22),(1.95,1.31),(1.91,1.37),(1.83,1.41),(1.77,1.41)], blue, "01")
lathe("Sokkel • gummifot", [(1.53,.054),(1.69,.054),(1.73,.08),(1.73,.12),(1.69,.15)], dark, "01")

def band(name,z,r,thickness):
    lathe(name, [(r-.026,z-thickness/2),(r-.006,z-thickness/2),(r,z-thickness*.28),(r,z+thickness*.28),(r-.006,z+thickness/2),(r-.026,z+thickness/2)], gold, "01", cap=False)
band("Nedre messingbånd", .365, 1.991, .034)
band("Midtre messingbånd", .473, 1.891, .015)
band("Øvre messingbånd", 1.226, 1.961, .031)
band("Glassfatning", 1.393, 1.865, .039)

a = math.radians(25)
out = Vector((math.sin(a),-math.cos(a),0))
tangent = Vector((math.cos(a),math.sin(a),0))
up = Vector((0,0,1))
plaque = out*1.770 + up*.807
box("Messingskilt • ramme", plaque, (1.16,.145,.34), gold, "01", .062, (0,0,a))
box("Messingskilt • emaljefelt", plaque + out*.078, (1.08,.028,.268), dark, "01", .040, (0,0,a))
for side in (-1,1):
    pos = plaque + out*.099+tangent*side*.48
    balls("Skiltfeste", [(pos,(.024,.024,.024))], gold, "01")

def label(name, body, size, vertical):
    data = bpy.data.curves.new(name, "FONT")
    data.body = body
    data.align_x = "CENTER"
    data.align_y = "CENTER"
    data.size = size
    data.space_character = 1.15
    data.extrude = .0017
    data.bevel_depth = .001
    item = obj(name, data, "01", gold)
    item.matrix_world = Matrix((tangent, up, out)).transposed().to_4x4()
    item.location = plaque + out*.099 + up*vertical
label("Skilt • hovedtittel", "VINTERRO", .134, .035)
label("Skilt • undertittel", "FJELLHYTTA", .053, -.071)

# Curved snow terrain, with a flatter clearing at the cabin.
def terrain_z(x,y):
    hills = .065*math.sin(2.8*x+1.3)*math.cos(2.3*y-.5)
    drift = .122*math.exp(-((x+.85)**2+(y-.76)**2)*3)
    return 1.453 + hills + drift - .07*((x*x+y*y)/1.82**2)**3
n = 88
rings = 18
verts = [(0,0,terrain_z(0,0))]
for j in range(1,rings+1):
    r = 1.81*j/rings
    for i in range(n):
        angle = i*math.tau/n
        x,y = r*math.cos(angle),r*math.sin(angle)
        verts.append((x,y,terrain_z(x,y)))
faces = [(0,1+i,1+(i+1)%n) for i in range(n)]
for j in range(1,rings):
    inner = 1+(j-1)*n
    outer = inner+n
    for i in range(n):
        k = (i+1)%n
        faces.append((inner+i,outer+i,outer+k,inner+k))
terrain = mesh("Snølandskap • bølgende terreng", verts, faces, "03", snow)
for poly in terrain.data.polygons:
    poly.use_smooth = True
solid = terrain.modifiers.new("Snølag", "SOLIDIFY")
solid.thickness = .105

# Cabin shell and overlapping courses of timber.
cx, cy = -.18,.10
floor, wall_top, ridge = 1.56,2.48,3.055
width, depth = 1.46,1.12
front = cy-depth/2
back = cy+depth/2
box("Hytte • steingrunnmur", (cx,cy,1.51), (width+.083,depth+.071,.15), stone[2], "02",.035)
for i in range(9):
    x = cx-width/2+(i+.5)*width/9
    box("Grunnmur • skiferstein", (x,front-.042,1.523+rng.uniform(-.016,.016)), (.145,.065,.095), rng.choice(stone), "02",.02)
for j in range(8):
    z = floor+(j+.5)*(wall_top-floor)/8
    for side in (-1,1):
        box("Liggende panel • gavlvegg", (cx,cy+side*depth/2,z), (width+.022,.112,.118), rng.choice(wood), "02",.015)
        box("Liggende panel • sidevegg", (cx+side*width/2,cy,z-.013), (.112,depth+.11,.118), rng.choice(wood), "02",.016)
for side in (-1,1):
    for j in range(5):
        z = wall_top+(j+.5)*(ridge-wall_top)/5
        span = width*(ridge-z)/(ridge-wall_top)
        box("Gavl • furu", (cx,cy+side*depth/2,z), (span+.09,.105,.117), rng.choice(wood), "02",.012)
for sx in (-1,1):
    for sy in (-1,1):
        box("Hjørnestolpe", (cx+sx*width/2,cy+sy*depth/2,2.021), (.108,.108,.96), trim,"02",.016)

# Door and glowing windows on the front and right wall.
def facade(name, x, y, z, w, h, angle):
    outward = Vector((math.sin(angle),-math.cos(angle),0))
    across = Vector((math.cos(angle),math.sin(angle),0))
    p = Vector((x,y,z))
    def piece(n, side, height, dist, size, mat, edge=.012):
        return box(name+" • "+n, p+across*side+up*height+outward*dist,size,mat,"02",edge,(0,0,angle))
    piece("ramme",0,0,.062,(w+.066,.12,h+.077),trim)
    piece("varmt glass",0,0,.126,(w,.014,h),windows,.006)
    piece("horisontal sprosse",0,0,.144,(w,.033,.026),wood[3],.004)
    piece("vertikal sprosse",0,0,.147,(.023,.035,h),wood[3],.004)
    piece("vinduskarm",0,-h/2-.019,.109,(w+.111,.148,.052),trim)
    piece("snø på karmen",0,-h/2+.014,.150,(w+.082,.082,.018),fresh,.008)
facade("Frontvindu",cx+.40,front,2.069,.306,.334,0)
facade("Sidevindu",cx+width/2,cy-.075,2.10,.365,.363,math.pi/2)
facade("Loftsvindu",cx,front,2.649,.163,.158,0)
dx = cx-.27
box("Dørkarm", (dx,front-.065,1.904), (.397,.125,.674),trim,"02",.018)
box("Grønn hyttedør", (dx,front-.135,1.900), (.313,.032,.588),door,"02",.014)
for x in (dx-.085,dx,dx+.085):
    box("Dørfylling", (x,front-.156,1.825), (.059,.018,.285),door,"02",.009)
box("Dørvindu • ramme", (dx,front-.159,2.064), (.169,.024,.161),trim,"02",.009)
box("Dørvindu • lys", (dx,front-.176,2.064), (.121,.012,.110),windows,"02",.006)
balls("Messinghåndtak", [((dx+.113,front-.168,1.887),(.024,.019,.024))],gold,"02")
box("Dørtrinn", (dx,front-.167,1.563), (.43,.237,.077),stone[0],"02",.025)

# Snow slabs follow both roof pitches, with irregular eaves and rounded corners.
half = .885
eave = 2.43
slope = (ridge-eave)/half
pitch = math.atan(slope)
rafter = math.hypot(half,ridge-eave)
for side in (-1,1):
    box("Takflate • skifer", (cx+side*half/2,cy,(ridge+eave)/2), (rafter+.023,1.405,.093),roof,"02",.023,(0,side*pitch,0))
    for fy in (-1,1):
        box("Vindskibord", (cx+side*half/2,cy+fy*.713,(ridge+eave)/2-.035), (rafter+.04,.057,.142),trim,"02",.014,(0,side*pitch,0))
    roof_verts = []
    steps = 16
    for row in range(7):
        f = row/6
        for j in range(steps+1):
            q = j/steps
            u = f*(half+.028+.025*math.sin(q*19+side)+.015*math.cos(q*37))
            y = cy+(q-.5)*(1.468+.047*math.sin(f*9+side))+.014*math.sin(f*11+q*15)
            z = ridge-u*slope+.107+.017*math.sin(q*13+f*5)+.012*math.cos(q*27-f*7)
            roof_verts.append((cx+side*u,y,z))
    roof_faces = []
    for row in range(6):
        for j in range(steps):
            p = row*(steps+1)+j
            q = p+steps+1
            face=(p,q,q+1,p+1)
            roof_faces.append(face if side==1 else face[::-1])
    blanket = mesh("Tak • snøfonn", roof_verts,roof_faces,"02",fresh)
    for poly in blanket.data.polygons:
        poly.use_smooth=True
    subdiv = blanket.modifiers.new("Myke snøformer","SUBSURF")
    subdiv.levels=2
    layer = blanket.modifiers.new("Snøtykkelse","SOLIDIFY")
    layer.thickness=.083
    soften(blanket,.021,3)
for i in range(10):
    side = -1 if i%4==0 else 1
    y = cy+rng.uniform(-.67,.64)
    x = cx+side*(half-.025)
    h = rng.uniform(.044,.15)
    icicle = lathe("Istapp", [(.002,2.473-h),(.011,2.445),(.016,2.485)],ice,"02",sides=9)
    icicle.location.x,icicle.location.y=x,y
chimney_x, chimney_y = cx+.40,cy+.33
box("Pipe • skiferkjerne", (chimney_x,chimney_y,2.986),(.254,.25,.514),stone[2],"02",.018)
for j in range(5):
    z=2.816+j*.085
    for i in (-1,1):
        box("Pipe • steinrad",(chimney_x+i*.058,chimney_y-.128,z),(.109,.028,.072),stone[(j+(i==1))%3],"02",.012)
    box("Pipe • sidestein",(chimney_x+.131,chimney_y,z),(.028,.245,.071),stone[j%3],"02",.012)
box("Pipehatt", (chimney_x,chimney_y,3.238), (.326,.319,.084),stone[0],"02",.019)
box("Pipehatt • snø", (chimney_x,chimney_y,3.285), (.332,.323,.048),fresh,"02",.021)
box("Pipeåpning", (chimney_x,chimney_y,3.313), (.151,.124,.015),dark,"02",.016)

# Small Christmas lights hang under the front eave.
points = []
bulbs = []
for i in range(31):
    t = i/30
    x = cx+(2*t-1)*.83
    z = ridge-slope*abs(x-cx)-.087-.044*math.sin(3*math.pi*t)**2
    points.append((x,front-.168,z))
    if i%2==0:
        bulbs.append(((x,front-.179,z-.025),(.021,.021,.027)))
strand("Lyslenke • kabel",points,.008,trim,"02")
balls("Lyslenke • ravgule pærer",bulbs,windows,"02")
for i in range(5):
    t=i/4
    x=dx+.51*t+.093*math.sin(math.pi*t)
    y=front-.26-.76*t
    b=box("Gangsti • tråkkhelle",(x,y,terrain_z(x,y)+.016),(.24-.04*t,.13,.057),stone[i%3],"03",.033,(0,0,.36*t-.14))
    balls("Gangsti • snøkant", [((x-.081,y+.028,terrain_z(x,y)+.032),(.090,.047,.032))],fresh,"03")

# Tiered miniature spruce trees with asymmetric snow skirts.
def tree(name, x, y, h, radius):
    z0 = terrain_z(x,y)-.025
    trunk = lathe(name+" • stamme",[(radius*.19,z0),(radius*.13,z0+h*.62)],trim,"03",sides=12)
    trunk.location.x,trunk.location.y=x,y
    tiers = [(0.18,0.57,1),(0.35,.73,.82),(.52,.89,.64),(.68,1,.44)]
    for j,(bottom,top,spread) in enumerate(tiers):
        z = z0+bottom*h
        dz = (top-bottom)*h
        r = spread*radius
        green_profile=[(.48*r,z-.024),(.98*r,z),(r,z+.043*dz),(.82*r,z+.32*dz),(.60*r,z+.55*dz),(.35*r,z+.77*dz),(.012,z+dz)]
        snow_profile=[(.89*r,z+.12*dz),(.95*r,z+.22*dz),(.81*r,z+.41*dz),(.58*r,z+.62*dz),(.34*r,z+.82*dz),(.018,z+dz+.04)]
        branch = lathe(name+" • grankrans",green_profile,pine[j%3],"03",sides=22,wobble=.19)
        powder = lathe(name+" • snøkappe",snow_profile,fresh,"03",sides=22,wobble=.19)
        turn = rng.uniform(0,math.tau)
        for item in (branch,powder):
            item.location.x,item.location.y=x,y
            item.rotation_euler.z=turn

tree("Gran vest", -1.17,.33,1.62,.42)
tree("Gran bak hytta", -.78,1.02,1.79,.38)
tree("Gran på høyre side", .98,.56,1.47,.38)
tree("Liten gran ved stien", 1.19,-.40,.91,.26)
tree("Liten gran ved skogkanten", -1.12,-.52,.79,.24)
rocks=[]
for i in range(19):
    a0 = rng.uniform(0,math.tau)
    r = rng.uniform(1.21,1.62)
    x,y = r*math.cos(a0),r*math.sin(a0)
    if y<-.65 and abs(x-dx)<.47:
        continue
    s = rng.uniform(.032,.094)
    rocks.append(((x,y,terrain_z(x,y)+.01),(s*1.6,s,.54*s)))
balls("Snøfonner ved kanten",rocks,fresh,"03")
boulders=[]
for x,y,s in ((1.11,-.98,.11),(-.93,-.95,.13),(-1.37,.74,.085),(.88,1.25,.083)):
    boulders.append(((x,y,terrain_z(x,y)+.035),(s*1.25,s,s*.64)))
balls("Skifer langs snøkanten",boulders,stone[0],"03",True)

# Open-bottom spherical shell seated in the brass collar.
radius, center, opening = 2.29,2.78,1.385
angle0 = math.acos((opening-center)/radius)
profile = [(radius*math.sin(angle0*(1-i/60)),center+radius*math.cos(angle0*(1-i/60))) for i in range(60)]
profile.append((.0004,center+radius))
glass = bpy.data.materials.new("Glass • transparente flater med Fresnel-refleks")
glass.diffuse_color=(.49,.73,.85,.12)
glass.use_nodes=True
nodes=glass.node_tree.nodes
nodes.clear()
links=glass.node_tree.links
transparent=nodes.new("ShaderNodeBsdfTransparent")
transparent.inputs["Color"].default_value=(.988,.996,1,1)
reflection=nodes.new("ShaderNodeBsdfAnisotropic")
reflection.inputs["Color"].default_value=(.75,.90,1,1)
reflection.inputs["Roughness"].default_value=.084
fresnel=nodes.new("ShaderNodeFresnel")
fresnel.inputs["IOR"].default_value=1.34
geometry=nodes.new("ShaderNodeNewGeometry")
backface=nodes.new("ShaderNodeMath")
backface.operation="SUBTRACT"
backface.inputs[0].default_value=1
gate=nodes.new("ShaderNodeMath")
gate.operation="MULTIPLY"
mix=nodes.new("ShaderNodeMixShader")
out_node=nodes.new("ShaderNodeOutputMaterial")
transparent.location=(-360,110)
reflection.location=(-360,-20)
fresnel.location=(-580,330)
geometry.location=(-800,540)
backface.location=(-580,520)
gate.location=(-360,320)
mix.location=(-90,180)
out_node.location=(160,180)
links.new(geometry.outputs["Backfacing"],backface.inputs[1])
links.new(backface.outputs[0],gate.inputs[1])
links.new(fresnel.outputs[0],gate.inputs[0])
links.new(gate.outputs[0],mix.inputs[0])
links.new(transparent.outputs[0],mix.inputs[1])
links.new(reflection.outputs[0],mix.inputs[2])
links.new(mix.outputs[0],out_node.inputs["Surface"])
shell=lathe("Snøkule • glasskuppel",profile,glass,"04",sides=120,cap=False)
shell.display_type="WIRE"

flakes=[]
for i in range(255):
    x,y = rng.uniform(-2.1,2.1),rng.uniform(-2.0,2.0)
    z=rng.uniform(1.58,4.98)
    if x*x+y*y+(z-center)**2>2.10**2:
        continue
    if z<3.18 and abs(x-cx)<.95 and abs(y-cy)<.76:
        continue
    s=rng.uniform(.008,.025)*(1.25 if i%19==0 else 1)
    flakes.append(((x,y,z),(s,s,s*rng.uniform(.8,1.6))))
balls("Snødryss i glasskulen",flakes,flake,"04",True)

# Studio lighting, including two large sources that read as reflections on the glass.
box("Studiogulv", (0,0,.005),(200,200,.08),ground,"05",0)
def aim(item, target):
    item.rotation_euler=(Vector(target)-item.location).to_track_quat("-Z","Y").to_euler()
def light(name, position, target, energy, color, shape, size, height=None, camera_gloss=True):
    data=bpy.data.lights.new(name,"AREA")
    data.energy=energy
    data.color=color
    data.shape=shape
    data.size=size
    if height is not None:
        data.size_y=height
    if not camera_gloss:
        data.specular_factor=0
    item=obj(name,data,"05")
    item.location=position
    aim(item,target)
    return item
light("Hovedlys • myk boks",(-4.2,-4.3,7.9),(0,0,2.0),720,(.80,.89,1),"DISK",4.1)
light("Glassrefleks • vertikal stripe",(4.8,.17,6.0),(0,0,3.0),530,(.58,.78,1),"RECTANGLE",1.1,4.2)
light("Kantlys • vinterblå",(-1.3,4.5,6.1),(0,0,2.3),950,(.48,.69,1),"RECTANGLE",3.0,2.6)
light("Fyll • varm",(.5,-5.5,4.5),(0,0,2.2),155,(1,.78,.53),"DISK",3.5,camera_gloss=False)
light("Gulv • bakgrunn",(-3.1,5.0,4.1),(0,4,0),275,(.31,.55,1),"DISK",4.0,camera_gloss=False)
data=bpy.data.lights.new("Lys ved inngangen","POINT")
data.energy=13
data.color=(1,.35,.10)
data.shadow_soft_size=.27
entrance=obj("Lys ved inngangen",data,"05")
entrance.location=(dx,front-.38,2.17)

cam_data=bpy.data.cameras.new("Produktkamera")
cam_data.type="ORTHO"
cam_data.ortho_scale=6.4
camera=obj("Produktkamera",cam_data,"05")
camera.location=(6.6,-12.3,6.6)
aim(camera,(0,0,2.55))
scene.camera=camera
world=bpy.data.worlds.new("Kaldt studiomiljø")
world.use_nodes=True
bg=next(n for n in world.node_tree.nodes if n.type=="BACKGROUND")
bg.inputs["Color"].default_value=(.19,.28,.46,1)
bg.inputs["Strength"].default_value=.22
scene.world=world
scene.unit_settings.system="METRIC"
configure_cycles(scene)
scene.cycles.samples=48
scene.cycles.transparent_max_bounces=6
scene.cycles.max_bounces=6
scene.render.resolution_x=1000
scene.render.resolution_y=1120
scene.render.resolution_percentage=100
scene.render.filepath = "//" + render_output.name
scene.render.image_settings.file_format="PNG"
scene.view_settings.view_transform="AgX"

# Final camera-render adjustments: keep the snow above the rim and settle the path.
def lift_above_rim(z):
    return max(0, 1.425-z)

for vertex in terrain.data.vertices:
    vertex.co.z += lift_above_rim(vertex.co.z)
for item in groups["03"].objects:
    if item.name.startswith("Gangsti • tråkkhelle"):
        item.location.z += lift_above_rim(item.location.z-.016)
    elif item.name.startswith("Gangsti • snøkant"):
        for vertex in item.data.vertices:
            vertex.co.z += lift_above_rim(vertex.co.z-.014)
        item.location.z += .005
    elif item.name == "Skifer langs snøkanten":
        for vertex in item.data.vertices:
            vertex.co.z += lift_above_rim(vertex.co.z-.014)
        item.location.z += .008

# Keep the optional edge drifts stored in the scene.
edge_drifts = scene.objects["Snøfonner ved kanten"]
edge_drifts.hide_render = True
scene.view_layers[0].update()
edge_drifts.hide_set(True, view_layer=scene.view_layers[0])

window=bpy.context.window
if window is None:
    raise RuntimeError("No Blender window found")
window.scene=scene
animation = runpy.run_path(str(Path(__file__).with_name("animate_scene.py")))
animation["animate_scene"](scene)
for area in window.screen.areas:
    if area.type=="VIEW_3D":
        space=area.spaces.active
        space.shading.type="SOLID"
        space.shading.color_type="MATERIAL"
        space.overlay.show_overlays=False
        space.region_3d.view_perspective="CAMERA"
        space.region_3d.view_camera_zoom=8
bpy.ops.wm.save_as_mainfile(filepath=str(output))
print(f"Created {len(scene.objects)} objects in {scene.name}: {output}")

if render_image:
    bpy.ops.render.render(scene=scene.name, write_still=True)
    print(f"Saved camera render: {render_output}")

