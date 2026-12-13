"""Generate an architectural city model with three Geometry Nodes controls."""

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


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUTPUT = ROOT / "scenes" / "parametric-city" / "parametric-city-generated.blend"
PITCH = 1.50
DEFAULT_BLOCKS = 5
DEFAULT_HEIGHT = 1.0
DEFAULT_GREEN = .27


def material(name, color, roughness=.45, metallic=0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    shader = next(node for node in mat.node_tree.nodes if node.type == "BSDF_PRINCIPLED")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Roughness"].default_value = roughness
    shader.inputs["Metallic"].default_value = metallic
    return mat


class MeshParts:
    """Collect small pieces into one lightweight mesh per reusable module."""

    def __init__(self):
        self.vertices = []
        self.faces = []
        self.materials = []
        self.face_materials = []

    def append(self, vertices, faces, mat):
        offset = len(self.vertices)
        self.vertices.extend(vertices)
        self.faces.extend(tuple(index + offset for index in face) for face in faces)
        if mat not in self.materials:
            self.materials.append(mat)
        self.face_materials.extend([self.materials.index(mat)] * len(faces))

    def box(self, pos, size, mat, angle=0):
        x, y, z = (value / 2 for value in size)
        corners = [(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
        c, s = math.cos(angle), math.sin(angle)
        verts = [(pos[0]+c*u-s*v, pos[1]+s*u+c*v, pos[2]+w) for u,v,w in corners]
        faces = [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
        self.append(verts, faces, mat)

    def cylinder(self, pos, radius, height, mat, sides=12):
        x,y,z = pos
        circle = [(x+radius*math.cos(a),y+radius*math.sin(a)) for a in (math.tau*i/sides for i in range(sides))]
        verts = [(u,v,z+d) for d in (-height/2,height/2) for u,v in circle]
        faces = [(i,(i+1)%sides,(i+1)%sides+sides,i+sides) for i in range(sides)]
        faces.extend([tuple(reversed(range(sides))),tuple(range(sides,2*sides))])
        self.append(verts, faces, mat)

    def crown(self, pos, scale, mat):
        bm = bmesh.new()
        transform = Matrix.Translation(Vector(pos)) @ Matrix.Diagonal((*scale,1))
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1, matrix=transform)
        bm.verts.index_update()
        self.append([tuple(v.co) for v in bm.verts], [tuple(v.index for v in face.verts) for face in bm.faces], mat)
        bm.free()

    def mesh(self, name):
        data = bpy.data.meshes.new(name)
        data.from_pydata(self.vertices, [], self.faces)
        data.update()
        for mat in self.materials:
            data.materials.append(mat)
        data.polygons.foreach_set("material_index", self.face_materials)
        return data

    def object(self, name, collection):
        obj = bpy.data.objects.new(name, self.mesh(name))
        collection.objects.link(obj)
        return obj


def palette():
    return {
        "asphalt": material("Road • charcoal asphalt", (.048,.072,.083), .83),
        "sidewalk": material("Block • limestone sidewalk", (.55,.51,.40), .73),
        "curb": material("Curb • warm concrete", (.73,.67,.52), .62),
        "paint": material("Street markings • ivory", (.88,.83,.64), .66),
        "yellow": material("Street markings • gold", (.86,.50,.14), .59),
        "foundation": material("Building • foundation stone", (.73,.67,.55), .58),
        "stone": material("Building • ivory stone", (.81,.75,.63), .55),
        "clay": material("Building • burnt terracotta", (.55,.197,.106), .59),
        "green": material("Building • copper patina", (.085,.34,.33), .44,.09),
        "navy": material("Building • blue graphite", (.078,.16,.229), .42,.13),
        "cream": material("Building • sandstone", (.75,.48,.24), .54),
        "glass": material("Building • teal glazing", (.034,.19,.24), .23,.30),
        "glint": material("Building • pale glazing", (.18,.37,.40), .27,.18),
        "warm": material("Building • amber windows", (.68,.31,.078), .32,.15),
        "roof": material("Building • roof gravel", (.145,.173,.168), .72),
        "grass": material("Park • meadow", (.19,.36,.16), .82),
        "grass_dark": material("Park • planted ground", (.107,.25,.106), .79),
        "path": material("Park • gravel paths", (.68,.56,.36), .82),
        "trunk": material("Tree • bark", (.22,.103,.048), .80),
        "leaf": material("Tree • sage green", (.30,.48,.145), .68),
        "leaf_dark": material("Tree • deep jade", (.092,.30,.168), .70),
        "leaf_gold": material("Tree • golden leaves", (.66,.44,.103), .67),
        "water": material("Park • dark blue water", (.024,.266,.35), .21,.14),
        "red": material("Vehicle • vermilion", (.62,.13,.077), .38),
        "van": material("Vehicle • warm cream", (.85,.61,.24), .40),
        "wheels": material("Vehicle • charcoal rubber", (.031,.040,.044), .74),
        "plinth": material("Model plinth • midnight blue", (.024,.073,.102), .32,.36),
        "trim": material("Model plinth • brass trim", (.55,.34,.12), .27,.72),
        "backdrop": material("Studio • petrol backdrop", (.035,.094,.108), .72),
    }


def tree(parts, x, y, z, scale, color, mats):
    parts.cylinder((x,y,z+.12*scale),.024*scale,.24*scale,mats["trunk"],8)
    parts.crown((x,y,z+.31*scale),(.128*scale,.112*scale,.177*scale),mats[color])
    parts.crown((x-.060*scale,y+.032*scale,z+.255*scale),(.081*scale,.088*scale,.105*scale),mats[color])


def vehicle(parts, x, y, angle, paint, mats):
    def local(u,v,z):
        return x+u*math.cos(angle)-v*math.sin(angle),y+u*math.sin(angle)+v*math.cos(angle),z
    parts.box(local(0,0,.136),(.173,.084,.047),mats[paint],angle)
    parts.box(local(-.009,0,.17),(.095,.069,.028),mats["glass"],angle)
    parts.box(local(-.009,0,.188),(.070,.063,.010),mats[paint],angle)
    for u in (-.051,.052):
        for v in (-.042,.042):
            parts.box(local(u,v,.122),(.027,.012,.023),mats["wheels"],angle)
    for side in (-1,1):
        parts.box(local(.087,side*.025,.144),(.005,.017,.014),mats["paint"],angle)


def street_tile(mats):
    parts = MeshParts()
    parts.box((0,0,.067),(PITCH,PITCH,.088),mats["asphalt"])
    parts.box((0,0,.138),(1.126,1.126,.056),mats["sidewalk"])
    for s in (-1,1):
        for pos, size in (((s*.553,0,.168),(.024,1.097,.021)),((0,s*.553,.168),(1.097,.024,.021))):
            parts.box(pos,size,mats["curb"])
    # Each block owns the road markings on its east and north edges.
    for step in (-.34,-.11,.12,.35):
        parts.box((.735,step,.112),(.027,.120,.006),mats["paint"])
        parts.box((step,.735,.112),(.120,.027,.006),mats["paint"])
    for offset in (-.119,-.062,-.005,.052):
        parts.box((.649+offset*.55,-.548,.112),(.021,.093,.007),mats["paint"])
        parts.box((-.548,.649+offset*.55,.112),(.093,.021,.007),mats["paint"])
    for x,y in ((-.490,-.483),(.492,.486)):
        parts.box((x,y,.184),(.052,.046,.017),mats["grass_dark"])
        parts.cylinder((x,y,.233),.008,.12,mats["navy"],6)
        parts.box((x+.015,y,.293),(.043,.021,.014),mats["curb"])
    return parts


def architecture(parts, x, y, width, depth, floors, finish, mats, rng, crown=False):
    level = .142
    base = .070
    height = base + floors*level
    parts.box((x,y,height/2),(width,depth,height),mats[finish])
    parts.box((x,y,.032),(width+.039,depth+.039,.064),mats["foundation"])
    parts.box((x,y,height+.016),(width+.046,depth+.046,.042),mats["stone"])
    parts.box((x,y,height+.041),(width*.84,depth*.85,.014),mats["roof"])
    for ix, (span, other) in enumerate(((width,depth),(depth,width))):
        count = max(2, round(span/.137))
        for row in range(floors):
            z = base+(row+.45)*level
            for column in range(count):
                u = (column-(count-1)/2)*(span/count)*.90
                pane = rng.choices(("glass","glint","warm"),(.64,.27,.09))[0]
                for direction in (-1,1):
                    v = direction*(other/2+.005)
                    if ix == 0:
                        pos = (x+u,y+v,z)
                        dims = (span/count*.62,.016,.082)
                    else:
                        pos = (x+v,y+u,z)
                        dims = (.016,span/count*.62,.082)
                    parts.box(pos,dims,mats[pane])
            if row % (2 if finish in {"clay","navy"} else 3) == 1:
                v = other/2
                for direction in (-1,1):
                    if ix == 0:
                        pos,size=(x,y+v*direction,z-.062),(span+.015,.024,.018)
                    else:
                        pos,size=(x+v*direction,y,z-.062),(.024,span+.015,.018)
                    parts.box(pos,size,mats["stone"])
    if crown:
        parts.box((x,y,height+.125),(width*.67,depth*.68,.157),mats[finish])
        parts.box((x,y,height+.206),(width*.71,depth*.72,.031),mats["stone"])
        parts.cylinder((x,y,height+.27),.018,.134,mats["roof"],8)
    else:
        for t in (-.17,.15):
            parts.box((x+t*width,y+.12*depth,height+.084),(width*.19,depth*.28,.075),mats["stone"])


def building_variants(mats, collection):
    rng = random.Random(91)
    styles = (
        ((-.245,.12,.43,.61,8,"green",True),(.239,-.16,.37,.39,3,"stone",False)),
        ((-.218,-.204,.43,.42,4,"clay",False),(.235,.15,.40,.60,6,"cream",False)),
        ((.0,.085,.78,.69,7,"navy",True),(-.320,-.358,.19,.183,1,"stone",False)),
        ((-.236,.02,.38,.72,5,"stone",False),(.231,.12,.44,.48,5,"clay",True)),
        ((-.225,.18,.39,.42,7,"cream",True),(.255,-.13,.43,.64,3,"green",False)),
        ((0,.077,.85,.59,4,"clay",False),(.257,-.355,.31,.24,2,"stone",False)),
        ((-.215,-.106,.44,.60,5,"navy",False),(.277,.18,.33,.42,7,"stone",True)),
    )
    for index,style in enumerate(styles,1):
        parts = MeshParts()
        for x,y,w,d,floors,finish,crown in style:
            architecture(parts,x,y,w,d,floors,finish,mats,rng,crown)
        parts.object(f"Architecture {index:02d}",collection)


def park_module(mats, kind):
    parts = MeshParts()
    parts.box((0,0,.026),(1.02,1.02,.051),mats["grass"])
    if kind == 0:
        parts.box((0,0,.056),(.142,1.01,.014),mats["path"],.10)
        parts.box((0,0,.055),(1.012,.125,.014),mats["path"])
        parts.cylinder((.233,.206,.064),.194,.033,mats["path"],20)
        parts.cylinder((.233,.206,.083),.147,.019,mats["water"],24)
        parts.cylinder((.233,.206,.106),.036,.038,mats["curb"],12)
        for x,y,s,c in ((-.29,.31,1.17,"leaf"),(-.32,-.26,1.08,"leaf_dark"),(.31,-.31,.92,"leaf_gold"),(-.162,.24,.76,"leaf_dark")):
            tree(parts,x,y,.055,s,c,mats)
    else:
        parts.box((0,0,.057),(1.02,.137,.017),mats["path"],.54)
        parts.cylinder((-.06,.062,.062),.176,.026,mats["path"],24)
        parts.cylinder((-.06,.062,.106),.075,.081,mats["curb"],16)
        for x,y,s,c in ((-.32,.28,1.04,"leaf_dark"),(.28,.305,1.0,"leaf"),(-.31,-.27,.98,"leaf_gold"),(.29,-.23,1.17,"leaf_dark"),(.104,-.345,.78,"leaf")):
            tree(parts,x,y,.055,s,c,mats)
    for x,y,angle in ((-.343,.02,0),(.20,-.108,0)):
        parts.box((x,y,.112),(.138,.046,.022),mats["trunk"],angle)
        for d in (-.046,.046):
            parts.box((x+d,y,.083),(.018,.037,.049),mats["roof"])
    return parts


def geometry_nodes(city, road, buildings, parks, traffic, mats):
    tree = bpy.data.node_groups.new("Parametric City • geometry","GeometryNodeTree")
    tree.interface.new_socket(name="Geometry",in_out="OUTPUT",socket_type="NodeSocketGeometry")
    controls = {}
    for name,kind,low,high,default,description in (
        ("Blocks per side","NodeSocketInt",2,8,DEFAULT_BLOCKS,"Grid width and length. The total number of blocks is this value squared."),
        ("Building height","NodeSocketFloat",.45,1.8,DEFAULT_HEIGHT,"Vertical scale of the buildings, independent of streets and parks."),
        ("Green space","NodeSocketFloat",0,1,DEFAULT_GREEN,"Share of blocks assigned to parks. The layout is deterministic."),
    ):
        socket = tree.interface.new_socket(name=name,in_out="INPUT",socket_type=kind)
        socket.min_value, socket.max_value, socket.default_value = low,high,default
        socket.description = description
        if name == "Green space":
            socket.subtype = "FACTOR"
        controls[name] = socket

    def node(kind,label,x,y):
        n = tree.nodes.new(kind)
        n.label=label
        n.location=(x,y)
        return n

    def connect(value, target):
        if isinstance(value,bpy.types.NodeSocket):
            tree.links.new(value,target)
        else:
            target.default_value=value

    def scalar(operation,label,x,y,a,b):
        n=node("ShaderNodeMath",label,x,y)
        n.operation=operation
        connect(a,n.inputs[0])
        connect(b,n.inputs[1])
        return n.outputs[0]

    def vector(label,x,y,a,b,c):
        n=node("ShaderNodeCombineXYZ",label,x,y)
        for value,target in zip((a,b,c),n.inputs):
            connect(value,target)
        return n.outputs[0]

    def random_value(label,x,y,kind,low,high,seed):
        n=node("FunctionNodeRandomValue",label,x,y)
        n.data_type=kind
        for name,value in (("Min",low),("Max",high),("Seed",seed)):
            connect(value,next(s for s in n.inputs if s.name==name and s.enabled))
        return next(s for s in n.outputs if s.enabled)

    def object_info(label,x,y,obj):
        n=node("GeometryNodeObjectInfo",label,x,y)
        n.inputs["Object"].default_value=obj
        n.inputs["As Instance"].default_value=True
        return n.outputs["Geometry"]

    def variants(label,x,y,collection):
        n=node("GeometryNodeCollectionInfo",label,x,y)
        n.inputs["Collection"].default_value=collection
        n.inputs["Separate Children"].default_value=True
        n.inputs["Reset Children"].default_value=True
        return n.outputs[0]

    def instance(label,x,y,points,asset,selection=True,index=None,rotation=None,scale=None):
        n=node("GeometryNodeInstanceOnPoints",label,x,y)
        for name,value in (("Points",points),("Instance",asset),("Selection",selection)):
            connect(value,n.inputs[name])
        if index is not None:
            n.inputs["Pick Instance"].default_value=True
            connect(index,n.inputs["Instance Index"])
        if rotation is not None:
            connect(rotation,n.inputs["Rotation"])
        if scale is not None:
            connect(scale,n.inputs["Scale"])
        return n.outputs["Instances"]

    def plate(label,x,y,span,thickness,z,mat):
        dimensions=vector(label+" dimensions",x,y,span,span,thickness)
        cube=node("GeometryNodeMeshCube",label,x+180,y)
        connect(dimensions,cube.inputs["Size"])
        shift=node("GeometryNodeTransform",label+" position",x+370,y)
        connect(cube.outputs["Mesh"],shift.inputs["Geometry"])
        shift.inputs["Translation"].default_value=(0,0,z)
        surface=node("GeometryNodeSetMaterial",label+" material",x+565,y)
        connect(shift.outputs["Geometry"],surface.inputs["Geometry"])
        surface.inputs["Material"].default_value=mat
        return surface.outputs["Geometry"]

    settings=node("NodeGroupInput","City controls",-1410,450)
    n=settings.outputs["Blocks per side"]
    outer=scalar("MULTIPLY","Full city span",-1170,200,n,PITCH)
    grid_span=scalar("SUBTRACT","Distance between outer block centres",-975,490,outer,PITCH)
    grid=node("GeometryNodeMeshGrid","Street grid",-755,520)
    for axis in ("X","Y"):
        connect(grid_span,grid.inputs[f"Size {axis}"])
        connect(n,grid.inputs[f"Vertices {axis}"])
    points=node("GeometryNodeMeshToPoints","One point per block",-530,520)
    connect(grid.outputs["Mesh"],points.inputs["Mesh"])
    sort=node("GeometryNodeSortElements","Stable shuffled block order",-316,850)
    sort.domain="POINT"
    connect(points.outputs["Points"],sort.inputs["Geometry"])
    connect(random_value("Deterministic park order",-560,1010,"FLOAT",0.0,1.0,17),sort.inputs["Sort Weight"])
    points=sort.outputs["Geometry"]

    roads=instance("Street and sidewalk",950,680,points,object_info("Street tile",730,850,road))
    raised=node("GeometryNodeTransform","Lift assets onto sidewalk",-300,540)
    connect(points,raised.inputs["Geometry"])
    raised.inputs["Translation"].default_value=(0,0,.176)
    raised=raised.outputs["Geometry"]

    block_count=scalar("MULTIPLY","Total blocks",-1360,12,n,n)
    coverage=scalar("MULTIPLY","Park allocation",-1115,12,block_count,settings.outputs["Green space"])
    park_count=scalar("ROUND","Whole park blocks",-899,12,coverage,0)
    index=node("GeometryNodeInputIndex","Shuffled block index",-1115,-132)
    is_park=scalar("LESS_THAN","Use a park",-681,12,index.outputs["Index"],park_count)
    is_building=scalar("SUBTRACT","Use buildings",-913,-32,1,is_park)
    turns=random_value("Quarter turns",-1330,-234,"INT",0,3,44)
    rotation=vector("Block rotation",-895,-235,0,0,scalar("MULTIPLY","Convert to radians",-1105,-237,turns,math.pi/2))
    building_choice=random_value("Architecture palette",-784,-435,"INT",0,len(buildings.objects)-1,87)
    park_choice=random_value("Park palette",-784,-620,"INT",0,len(parks.objects)-1,78)
    jitter=random_value("Height variation",-1360,-480,"FLOAT",.73,1.16,112)

    position=node("GeometryNodeInputPosition","Block position",-1380,-705)
    length=node("ShaderNodeVectorMath","Distance from centre",-1185,-690)
    length.operation="LENGTH"
    connect(position.outputs["Position"],length.inputs[0])
    falloff=node("ShaderNodeMapRange","Taller downtown blocks",-973,-805)
    connect(length.outputs["Value"],falloff.inputs["Value"])
    connect(outer,falloff.inputs["From Max"])
    falloff.inputs["To Min"].default_value=1.22
    falloff.inputs["To Max"].default_value=.66
    local_height=scalar("MULTIPLY","Neighbourhood height",-565,-460,jitter,falloff.outputs["Result"])
    scaled=scalar("MULTIPLY","Apply height control",-360,-455,local_height,settings.outputs["Building height"])
    scale=vector("Only scale Z",-157,-455,1,1,scaled)

    towers=instance("Architecture",950,450,raised,variants("Building modules",710,430,buildings),is_building,building_choice,rotation,scale)
    gardens=instance("Parks",950,180,raised,variants("Park modules",710,130,parks),is_park,park_choice,rotation)
    traffic_chance=random_value("Light traffic",-740,112,"FLOAT",0.0,1.0,144)
    occupied=scalar("LESS_THAN","Place a vehicle",-545,126,traffic_chance,.45)
    cars=instance("Street traffic",950,-82,points,object_info("Vehicle",720,-120,traffic),occupied)
    frame_span=scalar("ADD","Plinth footprint",-955,-1088,outer,.32)
    trim_span=scalar("ADD","Lower trim footprint",-955,-1335,outer,.36)
    frame=plate("Raised plinth",-700,-1088,frame_span,.294,-.127,mats["plinth"])
    trim=plate("Brass reveal",-700,-1335,trim_span,.028,-.262,mats["trim"])
    foot=plate("Lower plinth",-700,-1580,frame_span,.046,-.299,mats["plinth"])

    join=node("GeometryNodeJoinGeometry","Assemble the model",1205,370)
    for component in (roads,towers,gardens,cars,frame,trim,foot):
        connect(component,join.inputs["Geometry"])
    realize=node("GeometryNodeRealizeInstances","City geometry",1430,370)
    connect(join.outputs["Geometry"],realize.inputs["Geometry"])
    output=node("NodeGroupOutput","City",1648,370)
    connect(realize.outputs["Geometry"],output.inputs["Geometry"])

    modifier=city.modifiers.new("City controls","NODES")
    modifier.node_group=tree
    return modifier,controls


def build_scene():
    scene=bpy.data.scenes.new("Parametric City")
    studio=bpy.data.collections.new("Studio")
    scene.collection.children.link(studio)
    assets=bpy.data.collections.new("Source modules")
    buildings=bpy.data.collections.new("Building modules")
    parks=bpy.data.collections.new("Park modules")
    # The source collections are evaluated through the node tree only.
    mats=palette()
    roads=street_tile(mats).object("Street block module",assets)
    building_variants(mats,buildings)
    for kind in range(2):
        park_module(mats,kind).object(f"Park {kind+1:02d}",parks)
    vehicle_parts=MeshParts()
    vehicle(vehicle_parts,.646,-.30,math.pi/2,"red",mats)
    vehicle(vehicle_parts,-.19,.685,math.pi,"van",mats)
    traffic=vehicle_parts.object("Miniature traffic module",assets)
    city=MeshParts().object("Parametric City",studio)
    modifier,controls=geometry_nodes(city,roads,buildings,parks,traffic,mats)

    ground=MeshParts()
    ground.box((0,0,-.378),(200,200,.10),mats["backdrop"])
    ground.object("Studio floor",studio)

    def lamp(name,position,target,energy,color,size,shape="DISK"):
        data=bpy.data.lights.new(name,"AREA")
        data.energy, data.color, data.shape, data.size = energy,color,shape,size
        light=bpy.data.objects.new(name,data)
        studio.objects.link(light)
        light.location=position
        light.rotation_euler=(Vector(target)-light.location).to_track_quat("-Z","Y").to_euler()

    lamp("Key • warm evening",(-5.4,-6.9,11.7),(0,0,.4),1740,(1,.78,.57),6.4)
    lamp("Fill • pale cyan",(7.1,-2.0,9.0),(0,0,.8),1370,(.57,.77,1),6.2)
    lamp("Rim • late sun",(-1.9,8.4,7.4),(0,0,.9),2350,(1,.77,.51),5.7)
    world=bpy.data.worlds.new("City studio world")
    world.use_nodes=True
    background=next(node for node in world.node_tree.nodes if node.type=="BACKGROUND")
    background.inputs["Color"].default_value=(.23,.34,.43,1)
    background.inputs["Strength"].default_value=.28
    scene.world=world

    data=bpy.data.cameras.new("Architectural camera")
    data.type="ORTHO"
    data.ortho_scale=13.6
    camera=bpy.data.objects.new("Architectural camera",data)
    studio.objects.link(camera)
    camera.location=(10.3,-13.6,12.2)
    camera.rotation_euler=(Vector((0,0,.47))-camera.location).to_track_quat("-Z","Y").to_euler()
    scene.camera=camera
    driver=data.driver_add("ortho_scale").driver
    blocks=driver.variables.new()
    blocks.name="blocks"
    blocks.targets[0].id=city
    input_value = getattr(modifier.properties.inputs,controls["Blocks per side"].identifier)
    blocks.targets[0].data_path=input_value.path_from_id("value")
    driver.expression="1.37 + 2.40 * blocks"

    configure_cycles(scene)
    scene.cycles.samples=48
    scene.cycles.max_bounces=6
    scene.render.resolution_x=1200
    scene.render.resolution_y=1050
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format="PNG"
    scene.unit_settings.system="METRIC"
    scene.view_settings.view_transform="AgX"
    return scene,city


def save_scene(output,render=False):
    output=Path(output).expanduser().resolve()
    if output.suffix.lower()!=".blend":
        raise ValueError("Choose an output filename ending in .blend.")
    image=output.with_suffix(".png")
    for target in ((output,image) if render else (output,)):
        if target.exists():
            raise FileExistsError(target)
    output.parent.mkdir(parents=True,exist_ok=True)
    scene,city=build_scene()
    window=bpy.context.window
    window.scene=scene
    bpy.context.view_layer.objects.active=city
    city.select_set(True)
    for area in window.screen.areas:
        if area.type=="VIEW_3D":
            space=area.spaces.active
            space.shading.color_type="MATERIAL"
            space.overlay.show_overlays=False
            space.region_3d.view_perspective="CAMERA"
            space.region_3d.view_camera_zoom=1
        elif area.type=="PROPERTIES":
            area.spaces.active.context="MODIFIER"
    scene.render.filepath="//"+image.name
    bpy.ops.wm.save_as_mainfile(filepath=str(output),compress=True)
    if render:
        bpy.ops.render.render(scene=scene.name,write_still=True)
    print(f"Saved {scene.name} to {output}")


if __name__=="__main__":
    save_scene(os.environ.get("PARAMETRIC_CITY_OUTPUT",DEFAULT_OUTPUT),os.environ.get("PARAMETRIC_CITY_RENDER")=="1")

