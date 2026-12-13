"""Build a mechanical marble run, domino cascade, and ringing desk bell."""

import math
import os
import runpy
import sys
from bisect import bisect_right
from pathlib import Path
from tempfile import TemporaryDirectory

import bmesh
import bpy
from mathutils import Matrix, Quaternion, Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scene_tools import configure_cycles


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUTPUT = ROOT / "scenes" / "marble-run" / "marble-run-generated.blend"
AUDIO = runpy.run_path(str(Path(__file__).with_name("synthesize_audio.py")))
FPS = AUDIO["FPS"]
END_FRAME = AUDIO["END_FRAME"]
BALL_HIT = AUDIO["BALL_HIT"]
DOMINO_STEP = AUDIO["DOMINO_STEP"]
DOMINO_COUNT = AUDIO["DOMINO_COUNT"]
BELL_FRAME = AUDIO["BELL_FRAME"]
HERO_FRAME = 76
BALL_RADIUS = .111


def cubic(points,t):
    a,b,c,d = points
    return a*(1-t)**3 + b*3*(1-t)**2*t + c*3*(1-t)*t*t + d*t**3


def build_scene(audio_file):
    scene=bpy.data.scenes.new("Marble Run")
    groups={}
    for name in ("Base", "Spiral track", "Marble", "Domino cascade", "Bell and trigger", "Studio"):
        collection=bpy.data.collections.new(name)
        scene.collection.children.link(collection)
        groups[name]=collection

    def material(name,color,roughness=.48,metal=0,texture=0):
        mat=bpy.data.materials.new(name)
        mat.diffuse_color=(*color,1)
        mat.use_nodes=True
        nodes=mat.node_tree.nodes
        links=mat.node_tree.links
        shader=next(node for node in nodes if node.type=="BSDF_PRINCIPLED")
        shader.inputs["Base Color"].default_value=(*color,1)
        shader.inputs["Roughness"].default_value=roughness
        shader.inputs["Metallic"].default_value=metal
        if texture:
            coordinates=nodes.new("ShaderNodeTexCoord")
            noise=nodes.new("ShaderNodeTexNoise")
            noise.inputs["Scale"].default_value=texture
            noise.inputs["Detail"].default_value=2.3
            bump=nodes.new("ShaderNodeBump")
            bump.inputs["Strength"].default_value=.18
            bump.inputs["Distance"].default_value=.009
            links.new(coordinates.outputs["Object"],noise.inputs["Vector"])
            links.new(noise.outputs["Fac"],bump.inputs["Height"])
            links.new(bump.outputs["Normal"],shader.inputs["Normal"])
        return mat,shader

    teal,_=material("Spiral • petrol enamel",(.043,.306,.321),.29,.36)
    shadow,_=material("Frame • dark petrol steel",(.029,.110,.12),.32,.45)
    cream,_=material("Cabinet • warm ivory lacquer",(.76,.627,.418),.45,texture=77)
    birch,_=material("Deck • light birch",(.62,.382,.194),.58,texture=33)
    ivory,_=material("Domino • ivory ceramic",(.88,.834,.690),.33)
    red,_=material("Domino • dark coral enamel",(.53,.094,.060),.39)
    saffron,_=material("Domino • saffron enamel",(.67,.334,.071),.40)
    navy,_=material("Domino • dark teal enamel",(.045,.182,.199),.38)
    brass,_=material("Bell • brushed brass",(.62,.326,.085),.30,.77,texture=60)
    steel,_=material("Fittings • satin steel",(.38,.44,.44),.28,.78)
    black,_=material("Feet and pips • charcoal",(.032,.046,.051),.59)
    background,_=material("Studio • smoky teal",(.047,.112,.123),.77)
    marble,ball_shader=material("Marble • coral lacquer with ivory bands",(.69,.072,.043),.23,.20)
    ball_shader.inputs["Coat Weight"].default_value=.43
    ball_shader.inputs["Coat Roughness"].default_value=.17
    nodes=marble.node_tree.nodes
    links=marble.node_tree.links
    coords=nodes.new("ShaderNodeTexCoord")
    separate=nodes.new("ShaderNodeSeparateXYZ")
    links.new(coords.outputs["Generated"],separate.inputs[0])
    centered=nodes.new("ShaderNodeMath")
    centered.operation="SUBTRACT"
    centered.inputs[1].default_value=.5
    links.new(separate.outputs["X"],centered.inputs[0])
    absolute=nodes.new("ShaderNodeMath")
    absolute.operation="ABSOLUTE"
    links.new(centered.outputs[0],absolute.inputs[0])
    bands=nodes.new("ShaderNodeValToRGB")
    bands.color_ramp.interpolation="CONSTANT"
    elements=bands.color_ramp.elements
    elements[0].color=(.69,.072,.043,1)
    elements.remove(elements[1])
    elements.new(.142).color=(.88,.82,.57,1)
    elements.new(.195).color=(.67,.078,.048,1)
    links.new(absolute.outputs[0],bands.inputs[0])
    links.new(bands.outputs["Color"],ball_shader.inputs["Base Color"])

    def obj(name,data,group,mat=None):
        item=bpy.data.objects.new(name,data)
        groups[group].objects.link(item)
        if mat is not None:
            data.materials.append(mat)
        return item

    def mesh(name,verts,faces,group,mat):
        data=bpy.data.meshes.new(name)
        data.from_pydata(verts,[],faces)
        data.update()
        return obj(name,data,group,mat)

    def bevel(item,amount,segments=4):
        if amount:
            modifier=item.modifiers.new("Rounded edges","BEVEL")
            modifier.width=amount
            modifier.segments=segments
            item.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
        return item

    def box(name,pos,size,mat,group,edge=.012):
        x,y,z=(dim/2 for dim in size)
        item=mesh(name,[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)],
                  [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],group,mat)
        item.location=pos
        return bevel(item,edge)

    def lathe(name,pos,profile,mat,group,sides=48,cap=True):
        verts=[]
        for radius,z in profile:
            for i in range(sides):
                a=math.tau*i/sides
                verts.append((radius*math.cos(a),radius*math.sin(a),z))
        faces=[]
        for row in range(len(profile)-1):
            for i in range(sides):
                j=(i+1)%sides
                faces.append((row*sides+i,row*sides+j,(row+1)*sides+j,(row+1)*sides+i))
        count=len(faces)
        if cap:
            faces.extend([tuple(reversed(range(sides))),tuple((len(profile)-1)*sides+i for i in range(sides))])
        item=mesh(name,verts,faces,group,mat)
        item.location=pos
        for poly in item.data.polygons:
            poly.use_smooth=poly.index<count
        return item

    def sphere(name,pos,scale,mat,group):
        bm=bmesh.new()
        detailed = max(scale) >= .10
        bmesh.ops.create_uvsphere(bm,u_segments=40 if detailed else 16,v_segments=22 if detailed else 8,radius=1,
            matrix=Matrix.Diagonal((*scale,1)))
        data=bpy.data.meshes.new(name)
        bm.to_mesh(data)
        bm.free()
        for poly in data.polygons:
            poly.use_smooth=True
        item=obj(name,data,group,mat)
        item.location=pos
        return item

    def tube(name,points,radius,mat,group):
        data=bpy.data.curves.new(name,"CURVE")
        data.dimensions="3D"
        data.bevel_depth=radius
        data.bevel_resolution=3
        data.use_fill_caps=True
        spline=data.splines.new("POLY")
        spline.points.add(len(points)-1)
        spline.points.foreach_set("co",[value for x,y,z in points for value in (x,y,z,1)])
        return obj(name,data,group,mat)

    def label(name,body,pos,size,mat,group,front=False):
        data=bpy.data.curves.new(name,"FONT")
        data.body=body
        data.align_x="CENTER"
        data.align_y="CENTER"
        data.size=size
        data.space_character=1.19
        data.extrude=.0008
        item=obj(name,data,group,mat)
        item.location=pos
        if front:
            item.rotation_euler.x=math.pi/2
        return item

    box("Base • painted frame",(.11,0,.096),(7.54,3.55,.236),shadow,"Base",.093)
    box("Base • brass reveal",(.11,0,.164),(7.49,3.51,.039),brass,"Base",.019)
    box("Base • engineered birch deck",(.11,0,.220),(7.40,3.43,.102),birch,"Base",.057)
    for x in (-3.05,3.28):
        for y in (-1.45,1.45):
            lathe("Rubber mounting foot",(x,y,0),[(.16,-.016),(.18,.019),(.17,.062)],black,"Base",24)
            lathe("Deck fastener",(x,y,.271),[(.047,-.003),(.046,.009),(.037,.014)],steel,"Base",24)
    box("Faceplate",(.10,-1.776,.094),(2.08,.023,.130),navy,"Base",.024)
    label("Faceplate lettering","MARBLE RUN",(.10,-1.79,.094),.099,ivory,"Base",front=True)
    for x in (-.843,1.043):
        sphere("Faceplate rivet",(x,-1.793,.094),(.026,.013,.026),steel,"Base")

    center=Vector((-1.67,.36,0))
    end_angle=-math.pi/2
    turns=2.14
    radius=1.11
    start_angle=end_angle-math.tau*turns
    helix=[]
    for i in range(353):
        t=i/352
        a=start_angle+(end_angle-start_angle)*t
        helix.append(Vector((center.x+radius*math.cos(a),center.y+radius*math.sin(a),3.105-2.612*t)))
    # Preserve the exit tangent, then settle to the deck at the first domino.
    exit_curve=(helix[-1],Vector((-.98,-.75,.373)),Vector((-.55,-.75,.268)),Vector((.115,-.75,.260)))
    runout=[cubic(exit_curve,i/79) for i in range(1,80)]
    full_track=helix+runout
    deck_track=full_track[:-7]
    normals=[]
    for i,point in enumerate(deck_track):
        tangent=deck_track[min(i+1,len(deck_track)-1)]-deck_track[max(0,i-1)]
        normals.append(Vector((-tangent.y,tangent.x,0)).normalized())
    profile=[(-.147,.050),(-.125,.054),(-.101,.009),(.101,.009),(.125,.054),(.147,.050),(.151,-.028),(-.151,-.028)]
    verts=[]
    for point,n in zip(deck_track,normals):
        verts.extend(tuple(point+n*offset+Vector((0,0,z))) for offset,z in profile)
    ring_count=len(profile)
    faces=[]
    for i in range(len(deck_track)-1):
        for j in range(ring_count):
            k=(j+1)%ring_count
            faces.append((i*ring_count+k,i*ring_count+j,(i+1)*ring_count+j,(i+1)*ring_count+k))
    faces.extend([tuple(range(ring_count)),tuple((len(deck_track)-1)*ring_count+j for j in reversed(range(ring_count)))])
    track=mesh("Spiral • powder-coated U-channel",verts,faces,"Spiral track",teal)
    for poly in track.data.polygons:
        poly.use_smooth=True
    for side in (-1,1):
        tube("Spiral • brass edge", [point+n*side*.128+Vector((0,0,.054)) for point,n in zip(deck_track,normals)],
             .017,brass,"Spiral track")
    lathe("Tower • weighted flange",(center.x,center.y,.279),[(.255,0),(.275,.027),(.263,.077),(.19,.104)],shadow,"Spiral track")
    lathe("Tower • upright column",(center.x,center.y,.349),[(.124,0),(.132,.06),(.132,2.916),(.117,2.966)],teal,"Spiral track")
    for i in range(12):
        t=.02+i*.087
        a=start_angle+(end_angle-start_angle)*t
        h=3.105-2.612*t
        lathe("Tower • machined collar",(center.x,center.y,h-.073),[(.153,-.037),(.167,-.020),(.167,.018),(.151,.035)],brass,"Spiral track")
        start=(center.x+.127*math.cos(a),center.y+.127*math.sin(a),h-.124)
        tip=(center.x+radius*math.cos(a),center.y+radius*math.sin(a),h-.040)
        tube("Tower • radial steel arm",[start,tip],.035,steel,"Spiral track")
        lathe("Spiral • rail attachment",tip,[(.056,-.029),(.065,-.017),(.065,.015)],shadow,"Spiral track",16)
    lathe("Tower • brass cap",(center.x,center.y,3.287),[(.147,0),(.156,.012),(.154,.055),(.128,.072)],brass,"Spiral track")
    lathe("Tower • top fixing",(center.x,center.y,3.363),[(.065,-.006),(.068,.043),(.053,.054)],steel,"Spiral track",6)
    for t in (.29,.62):
        point=cubic(exit_curve,t)
        height=point.z-.312
        if height>.007:
            lathe("Exit • support",(point.x,point.y,.272),[(.068,0),(.071,.25*height),(.038,.68*height),(.038,height)],shadow,"Spiral track",16)

    def key(item,field,frame,value):
        setattr(item,field,value)
        item.keyframe_insert(data_path=field,frame=frame)

    # Use sampled arc length for translation and integrate the no-slip roll.
    distance=[0.0]
    for a,b in zip(full_track,full_track[1:]):
        distance.append(distance[-1]+(b-a).length)
    def point_at(s):
        i=min(len(distance)-2,bisect_right(distance,s)-1)
        t=(s-distance[i])/(distance[i+1]-distance[i])
        return full_track[i].lerp(full_track[i+1],t)+Vector((0,0,BALL_RADIUS+.012))

    ball=sphere("Marble • striped lacquer ball",point_at(0),(BALL_RADIUS,)*3,marble,"Marble")
    ball.rotation_mode="QUATERNION"
    roll=Quaternion()
    previous=point_at(0)
    for frame in range(1,BALL_HIT+1):
        t=(frame-1)/(BALL_HIT-1)
        travel=distance[-1]*(.20*t+.80*t**1.55)
        position=point_at(travel)
        delta=position-previous
        if delta.length>1e-8:
            axis=Vector((0,0,1)).cross(delta).normalized()
            roll=Quaternion(axis,delta.length/BALL_RADIUS) @ roll
        key(ball,"location",frame,position)
        key(ball,"rotation_quaternion",frame,roll)
        previous=position
    key(ball,"location",BALL_HIT+5,previous+Vector((.023,.007,-.004)))
    key(ball,"location",END_FRAME,previous+Vector((.023,.007,-.004)))

    # Give each domino an independent hinge along its leading lower edge.
    domino_colors=(ivory,red,navy,saffron)
    pip_layout={
        1:[(0,0)],2:[(-1,1),(1,-1)],3:[(-1,1),(0,0),(1,-1)],
        4:[(-1,1),(-1,-1),(1,1),(1,-1)],
        5:[(-1,1),(-1,-1),(0,0),(1,1),(1,-1)],
        6:[(-1,1),(-1,0),(-1,-1),(1,1),(1,0),(1,-1)],
    }

    def domino_position(i):
        return Vector((.255+.188*i,-.750+.015*i+.0014*i*i,.275))

    domino_thickness=.063
    domino_height=.345
    for i in range(DOMINO_COUNT):
        origin=domino_position(i)
        direction=(domino_position(i+1)-origin).normalized()
        base=obj(f"Domino {i+1:02d} • heading",None,"Domino cascade")
        base.empty_display_size=.075
        base.location=origin+direction*domino_thickness/2
        base.rotation_euler.z=math.atan2(direction.y,direction.x)
        pivot=obj(f"Domino {i+1:02d} • hinge",None,"Domino cascade")
        pivot.empty_display_size=.055
        pivot.parent=base
        color=domino_colors[i%len(domino_colors)]
        body=box(f"Domino {i+1:02d}",(-domino_thickness/2,0,domino_height/2),(domino_thickness,.207,domino_height),color,"Domino cascade",.018)
        body.parent=pivot
        ink=navy if color==ivory else ivory
        for side in (-1,1):
            x=-.064 if side<0 else .0017
            groove=box("Domino • dividing line",(x,0,.173),(.005,.160,.007),ink,"Domino cascade",.002)
            groove.parent=pivot
            for group_height,count in ((.092,1+i%6),(.255,1+(i+2)%6)):
                for u,v in pip_layout[count]:
                    pip=sphere("Domino • pip",(x,u*.049,group_height+v*.036),(.0038,.014,.014),ink,"Domino cascade")
                    pip.parent=pivot
        start=BALL_HIT+i*DOMINO_STEP
        for frame,angle in ((1,0),(start,0),(start+2,.49),(start+5,1.12),(start+9,1.18)):
            key(pivot,"rotation_euler",frame,(0,angle,0))

    # A final tile hits the release lever beside a suspended brass bell.
    bell_x,bell_y=3.136,-.349
    for side in (-1,1):
        y=bell_y+side*.379
        lathe("Bell stand • circular foot",(bell_x,y,.273),[(.091,0),(.106,.011),(.094,.038)],brass,"Bell and trigger",24)
        tube("Bell stand • upright",[(bell_x,y,.299),(bell_x,y,1.218)],.047,shadow,"Bell and trigger")
        lathe("Bell stand • top collar",(bell_x,y,1.222),[(.059,-.037),(.063,.01),(.049,.037)],brass,"Bell and trigger",24)
    tube("Bell stand • hanger",[(bell_x,bell_y-.392,1.222),(bell_x,bell_y+.392,1.222)],.042,steel,"Bell and trigger")
    bell=obj("Bell • swing pivot",None,"Bell and trigger")
    bell.location=(bell_x,bell_y,1.206)
    bell.empty_display_size=.085
    profile=[(.292,-.557),(.297,-.525),(.263,-.491),(.228,-.414),(.196,-.307),(.142,-.246),
             (.085,-.230),(.066,-.197),(.041,-.193),(.027,-.219),(.081,-.272),(.126,-.286),
             (.159,-.332),(.195,-.432),(.228,-.508),(.255,-.551),(.292,-.557)]
    shell=lathe("Bell • hollow brass shell",(0,0,0),profile,brass,"Bell and trigger",64,False)
    shell.parent=bell
    rim=lathe("Bell • lower rim",(0,0,0),[(.258,-.560),(.291,-.560),(.302,-.551),(.299,-.536),(.284,-.529),(.259,-.542),(.258,-.560)],brass,"Bell and trigger",64,False)
    rim.parent=bell
    stem=lathe("Bell • hanger stem",(0,0,0),[(.048,-.234),(.053,-.190),(.036,-.138),(.034,-.043),(.021,.000)],brass,"Bell and trigger",32)
    stem.parent=bell
    clapper=sphere("Bell • clapper",(0,0,-.558),(.058,.058,.060),steel,"Bell and trigger")
    clapper.parent=bell
    rod=tube("Bell • clapper rod",[(0,0,-.231),(0,0,-.558)],.014,steel,"Bell and trigger")
    rod.parent=bell
    lever=obj("Trigger • hinged lever",None,"Bell and trigger")
    lever.location=(2.812,-.346,.378)
    lever.empty_display_size=.075
    trigger=box("Trigger • ivory trip plate",(0,0,.098),(.051,.165,.207),ivory,"Bell and trigger",.019)
    trigger.parent=lever
    arm=tube("Trigger • brass striker",[(0,0,.106),(.173,0,.176),(.236,0,.241)],.024,brass,"Bell and trigger")
    arm.parent=lever
    hammer=sphere("Trigger • striker head",(.24,0,.244),(.052,.045,.047),red,"Bell and trigger")
    hammer.parent=lever
    lathe("Trigger • pedestal",(2.812,-.346,.266),[(.099,0),(.102,.023),(.071,.047),(.067,.113)],shadow,"Bell and trigger",24)
    for frame,angle in ((1,0),(BELL_FRAME-3,0),(BELL_FRAME,.23),(BELL_FRAME+4,.39),(BELL_FRAME+13,.32)):
        key(lever,"rotation_euler",frame,(0,angle,0))
    for offset,angle in ((-1,0),(0,0),(3,-.29),(7,.23),(11,-.16),(16,.12),(21,-.062),(END_FRAME-BELL_FRAME,0)):
        key(bell,"rotation_euler",BELL_FRAME+offset,(0,angle,0))
    key(bell,"rotation_euler",1,(0,0,0))

    box("Studio floor",(0,0,-.091),(200,200,.1),background,"Studio",0)
    def light(name,position,target,energy,color,size,shape="DISK",height=None):
        data=bpy.data.lights.new(name,"AREA")
        data.energy,data.color,data.shape,data.size=energy,color,shape,size
        if height is not None:
            data.size_y=height
        lamp=obj(name,data,"Studio")
        lamp.location=position
        lamp.rotation_euler=(Vector(target)-lamp.location).to_track_quat("-Z","Y").to_euler()

    light("Key • warm softbox",(-4.5,-5.6,7.7),(0,0,.8),1050,(1,.82,.62),5.1)
    light("Fill • cool overhead",(4.3,-3.0,6.2),(0,0,.7),740,(.68,.88,1),4.2)
    light("Rim • amber strip",(3.4,5.5,6.9),(0,0,.8),1420,(1,.72,.40),4.2,"RECTANGLE",2.0)
    world=bpy.data.worlds.new("Warm workshop")
    world.use_nodes=True
    bg=next(node for node in world.node_tree.nodes if node.type=="BACKGROUND")
    bg.inputs["Color"].default_value=(.17,.28,.37,1)
    bg.inputs["Strength"].default_value=.28
    scene.world=world

    cam_data=bpy.data.cameras.new("Product camera")
    cam_data.type="ORTHO"
    cam_data.ortho_scale=9.15
    camera=obj("Product camera",cam_data,"Studio")
    camera.location=(5.1,-10.6,7.6)
    camera.rotation_euler=(Vector((.07,0,1.20))-camera.location).to_track_quat("-Z","Y").to_euler()
    scene.camera=camera
    configure_cycles(scene)
    scene.cycles.samples=42
    scene.cycles.max_bounces=6
    scene.render.resolution_x=1200
    scene.render.resolution_y=900
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format="PNG"
    scene.render.fps=FPS
    scene.render.fps_base=1
    scene.frame_start=1
    scene.frame_end=END_FRAME
    scene.unit_settings.system="METRIC"
    scene.view_settings.view_transform="AgX"
    for title,frame in (("Start",1),("Rolling marble",HERO_FRAME),("First domino",BALL_HIT),("Bell strike",BELL_FRAME)):
        scene.timeline_markers.new(title,frame=frame)
    editor=scene.sequence_editor_create()
    sound=editor.strips.new_sound("Rail, dominoes and brass bell",str(audio_file),channel=1,frame_start=1)
    sound.sound.pack()
    scene.frame_set(HERO_FRAME)
    return scene


def save_scene(output):
    output=Path(output).expanduser().resolve()
    if output.suffix.lower()!=".blend":
        raise ValueError("Choose an output filename ending in .blend.")
    if output.exists():
        raise FileExistsError(output)
    output.parent.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(prefix="marble-sound-") as folder:
        sound_file=Path(folder)/"marble-run-sound.wav"
        AUDIO["write_sound"](sound_file)
        scene=build_scene(sound_file)
        window=bpy.context.window
        window.scene=scene
        for area in window.screen.areas:
            if area.type=="VIEW_3D":
                space=area.spaces.active
                space.shading.color_type="MATERIAL"
                space.overlay.show_overlays=False
                space.region_3d.view_perspective="CAMERA"
                space.region_3d.view_camera_zoom=0
        scene.render.filepath="//"+output.with_suffix(".png").name
        bpy.ops.wm.save_as_mainfile(filepath=str(output),compress=True)
    print(f"Saved {scene.name} with {len(scene.objects)} objects to {output}")


if __name__=="__main__":
    save_scene(os.environ.get("MARBLE_RUN_OUTPUT",DEFAULT_OUTPUT))
