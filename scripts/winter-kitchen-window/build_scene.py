"""Build a blue-hour kitchen window with two animated focus settings."""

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
DEFAULT = ROOT / "scenes/winter-kitchen-window/winter-kitchen-window-generated.blend"


def build_scene():
    rng=random.Random(83)
    scene=bpy.data.scenes.new("A Winter Morning Through the Kitchen Window")
    groups={}
    for name in ("Kitchen","Window and frost","Snow outside","Neighbor","Lights and camera"):
        group=bpy.data.collections.new(name)
        scene.collection.children.link(group)
        groups[name]=group

    def material(name,color,rough=.5,metal=0,glow=0,texture=0):
        m=bpy.data.materials.new(name)
        m.diffuse_color=(*color,1)
        m.use_nodes=True
        n=m.node_tree.nodes
        p=next(node for node in n if node.type=="BSDF_PRINCIPLED")
        for k,v in (("Base Color",(*color,1)),("Roughness",rough),("Metallic",metal),
                    ("Emission Color",(*color,1)),("Emission Strength",glow)):
            p.inputs[k].default_value=v
        if texture:
            noise=n.new("ShaderNodeTexNoise")
            noise.inputs["Scale"].default_value=texture
            bump=n.new("ShaderNodeBump")
            bump.inputs["Strength"].default_value=.18
            bump.inputs["Distance"].default_value=.017
            m.node_tree.links.new(noise.outputs["Fac"],bump.inputs["Height"])
            m.node_tree.links.new(bump.outputs["Normal"],p.inputs["Normal"])
        return m

    oak=material("Window • warm oiled oak",(.352,.17,.073),.52,texture=35)
    walnut=material("Kitchen • walnut shadow",(.110,.047,.027),.62,texture=46)
    wall=material("Kitchen • warm olive plaster",(.26,.275,.165),.83,texture=61)
    porcelain=material("Coffee cup • cream glaze",(.90,.795,.58),.27)
    teal=material("Coffee cup • teal glaze",(.065,.289,.293),.28)
    coffee=material("Coffee • dark roast",(.054,.019,.010),.35)
    crema=material("Coffee • golden crema",(.57,.244,.070),.44)
    fabric=material("Kitchen • woven rust linen",(.48,.133,.077),.86,texture=118)
    white=material("Snow • blue morning",(.80,.888,.98),.72,texture=45)
    violet=material("Snow • compressed footprints",(.47,.61,.76),.78)
    green=material("Spruce • blue green",(.038,.128,.15),.74)
    bark=material("Spruce • bark",(.11,.079,.062),.83)
    blue=material("Winter coat • ochre canvas",(.55,.284,.078),.71,texture=83)
    black=material("Winter boots • deep blue",(.025,.054,.075),.55)
    scarf=material("Scarf • madder red",(.54,.087,.069),.72,texture=84)
    skin=material("Neighbor • rosy skin",(.64,.298,.196),.58)
    steel=material("Shovel • steel",(.30,.42,.47),.35,.55)
    lightbulb=material("Streetlamp • amber glass",(1,.55,.17),.43,glow=5)
    ice=material("Frost • white crystal",(.73,.88,.99),.5)
    glass=bpy.data.materials.new("Window • clear winter glass")
    glass.use_nodes=True
    nodes=glass.node_tree.nodes
    nodes.clear()
    transparent=nodes.new("ShaderNodeBsdfTransparent")
    transparent.inputs["Color"].default_value=(.965,.988,1,1)
    out=nodes.new("ShaderNodeOutputMaterial")
    glass.node_tree.links.new(transparent.outputs[0],out.inputs[0])

    def obj(name,data,group,mat=None):
        item=bpy.data.objects.new(name,data)
        groups[group].objects.link(item)
        if mat is not None:
            data.materials.append(mat)
        return item

    def mesh(name,verts,faces,mat,group):
        data=bpy.data.meshes.new(name)
        data.from_pydata(verts,[],faces)
        data.update()
        return obj(name,data,group,mat)

    def box(name,loc,size,mat,group,rounding=.012):
        x,y,z=(v/2 for v in size)
        item=mesh(name,[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)],
                  [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat,group)
        item.location=loc
        if rounding:
            bevel=item.modifiers.new("Soft edges","BEVEL")
            bevel.width,bevel.segments=rounding,4
            item.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
        return item

    def ovals(name,parts,mat,group,detail=16):
        bm=bmesh.new()
        for location,scale in parts:
            matrix=Matrix.Translation(Vector(location)) @ Matrix.Diagonal((*scale,1))
            bmesh.ops.create_uvsphere(bm,u_segments=detail,v_segments=max(5,detail//2),radius=1,matrix=matrix)
        data=bpy.data.meshes.new(name)
        bm.to_mesh(data)
        bm.free()
        for p in data.polygons:
            p.use_smooth=True
        return obj(name,data,group,mat)

    def tube(name,points,radius,mat,group):
        data=bpy.data.curves.new(name,"CURVE")
        data.dimensions,data.bevel_depth,data.bevel_resolution="3D",radius,3
        data.use_fill_caps=True
        spline=data.splines.new("POLY")
        spline.points.add(len(points)-1)
        spline.points.foreach_set("co",[coord for point in points for coord in (*point,1)])
        return obj(name,data,group,mat)

    def lathe(name,center,profile,mat,group,sides=48):
        verts=[(center[0]+r*math.cos(a),center[1]+r*math.sin(a),center[2]+z) for r,z in profile
               for a in (math.tau*i/sides for i in range(sides))]
        sides_faces=[(row*sides+i,row*sides+(i+1)%sides,(row+1)*sides+(i+1)%sides,(row+1)*sides+i)
                     for row in range(len(profile)-1) for i in range(sides)]
        item=mesh(name,verts,[*sides_faces,tuple(reversed(range(sides))),tuple(range(len(verts)-sides,len(verts)))],mat,group)
        for face in item.data.polygons:
            face.use_smooth=face.index<len(sides_faces)
        return item

    kitchen,window,outside,person,studio=("Kitchen","Window and frost","Snow outside","Neighbor","Lights and camera")
    box("Kitchen wall • under window",(0,.05,.44),(12,.24,.91),wall,kitchen)
    box("Kitchen wall • above window",(0,.05,3.15),(12,.24,1.02),wall,kitchen)
    for x in (-2.73,2.73):
        box("Kitchen wall • beside opening",(x,.05,1.77),(2.33,.24,1.77),wall,kitchen)
    box("Window • deep oak sill",(0,-.255,1.005),(3.33,.70,.123),oak,window,.040)
    box("Window • dark apron",(0,-.208,.907),(3.30,.27,.095),walnut,window,.018)
    for x in (-1.525,.093,1.525):
        box("Window • vertical woodwork",(x,.03,1.808),(.096,.222,1.57),oak,window,.018)
    for z in (1.121,2.55):
        box("Window • horizontal frame",(0,.039,z),(3.16,.222,.092),oak,window,.015)
    for x,width in ((-.717,1.51),(.805,1.34)):
        box("Window • clear glazing",(x,.049,1.817),(width,.012,1.385),glass,window,0)
    # Small branching frost crystals hug the edges and leave the view clear.
    for i in range(66):
        side=-1 if i%2==0 else 1
        z=rng.uniform(1.176,2.514)
        x=side*rng.uniform(1.36,1.469)
        reach=rng.uniform(.026,.093)
        tip=x-side*reach
        tube("Frost • branching crystal",[(x,.025,z),(tip,.026,z+.035)],rng.uniform(.0014,.0031),ice,window)
        tube("Frost • crystal tine",[(x-side*.51*reach,.023,z+.018),(x-side*.78*reach,.024,z-.004)],.0017,ice,window)
    grains=[]
    for i in range(135):
        x=rng.uniform(-1.47,1.47)
        z=1.159+rng.random()**2*.132
        r=rng.uniform(.003,.010)
        grains.append(((x,.027,z),(r,.003,r*1.45)))
    ovals("Frost • grain along the sill",grains,ice,window,8)

    cx,cy,cz=-.80,-.401,1.069
    lathe("Saucer • ivory clay",(cx,cy,cz),[(.131,0),(.232,.005),(.250,.018),(.247,.034),(.218,.042),(.154,.026)],porcelain,kitchen)
    lathe("Cup • glazed ceramic",(cx,cy,cz+.034),[(.123,0),(.129,.017),(.152,.085),(.173,.249),
          (.174,.272),(.170,.279),(.154,.273),(.150,.253),(.123,.069),(.101,.030)],porcelain,kitchen,64)
    lathe("Cup • teal band",(cx,cy,cz+.034),[(.165,.203),(.170,.239)],teal,kitchen,64)
    lathe("Cup • still coffee",(cx,cy,cz+.034),[(.146,.244),(.147,.248)],coffee,kitchen,64)
    tube("Cup • curved handle",[(cx+.151+.151*math.sin(a),cy,cz+.179+.094*math.cos(a)) for a in (math.pi*i/36 for i in range(37))],.029,porcelain,kitchen)
    tube("Coffee • crema curl",[(cx+.064*math.cos(a),cy+.034*math.sin(a),cz+.283) for a in (.45+5.18*i/30 for i in range(31))],.0038,crema,kitchen)
    linen=box("Sill • folded linen",(-.36,-.45,1.080),(.32,.24,.030),fabric,kitchen,.014)
    linen.rotation_euler.z=-.14

    steam=bpy.data.materials.new("Coffee • faint steam")
    steam.use_nodes=True
    nodes=steam.node_tree.nodes
    nodes.clear()
    empty=nodes.new("ShaderNodeBsdfTransparent")
    mist=nodes.new("ShaderNodeEmission")
    mist.inputs["Color"].default_value=(.76,.82,.86,1)
    mist.inputs["Strength"].default_value=.72
    mix=nodes.new("ShaderNodeMixShader")
    mix.inputs[0].default_value=.22
    out=nodes.new("ShaderNodeOutputMaterial")
    for a,b in ((empty.outputs[0],mix.inputs[1]),(mist.outputs[0],mix.inputs[2]),(mix.outputs[0],out.inputs[0])):
        steam.node_tree.links.new(a,b)
    for k in range(4):
        points=[]
        for i in range(36):
            t=i/35
            points.append((cx+(k-1.7)*.040+.075*t*math.sin(t*5.4+k*.77),
                           cy+.028*math.sin(6*t+k),cz+.320+t*(.40+k*.045)))
        wisp=tube("Coffee • rising steam",points,.007+k*.0014,steam,kitchen)
        for i,point in enumerate(wisp.data.splines[0].points):
            t=i/(len(points)-1)
            point.radius=.06+.94*math.sin(math.pi*t)**.57

    box("Snowfield",(0,5.25,.078),(27,12,.18),white,outside,.03)
    bumps=[((rng.uniform(-5,5),rng.uniform(.60,8.9),.16),(rng.uniform(.12,.43),rng.uniform(.09,.27),rng.uniform(.034,.080))) for _ in range(44)]
    ovals("Snow • scattered drifts",bumps,white,outside,12)
    path=[((.99-i*.132,1.99-i*.159+(i%2)*.109,.168),(.093,.060,.008)) for i in range(7)]
    ovals("Snow • neighbor's footprints",path,violet,outside,10)
    for i in range(11):
        x=-5.0+i*.98
        box("Fence • upright",(x,4.78,.50),(.132,.148,.674),bark,outside)
        box("Fence • snow cap",(x,4.78,.864),(.151,.159,.074),white,outside,.035)
    for z in (.386,.689):
        box("Fence • crossrail",(0,4.84,z),(10.4,.109,.119),bark,outside,.019)
    for x,y,h in ((-3.4,6.0,3.2),(-2.35,6.6,3.7),(-1.02,7.0,2.6),(3.0,6.1,3.2),(4.10,6.7,3.85)):
        tube("Spruce • trunk",[(x,y,.16),(x,y,h*.7)],.07,bark,outside)
        for k in range(4):
            b=.18+h*.173*k
            top=b+h*.43
            r=.63*(1-k*.17)
            lathe("Spruce • evergreen tier",(x,y,0),[(r*.65,b),(r,b+h*.03),(r*.75,b+h*.16),(.017,top)],green,outside,20)
            lathe("Spruce • snow cap",(x,y,0),[(r*.86,b+h*.074),(r*.88,b+h*.129),(r*.57,b+h*.245),(.016,top+.07)],white,outside,20)

    # Bundled neighbor working a shovel just outside the right pane.
    x,y,z=1.11,2.82,.19
    def loc(a,b,c):
        return x+a,y+b,z+c
    for side in (-1,1):
        ovals("Neighbor • trousers",[(loc(side*.117,0,.345),(.117,.118,.322))],black,person)
        box("Neighbor • snow boot",loc(side*.117,-.055,.085),(.179,.281,.171),black,person,.049)
    ovals("Neighbor • padded coat",[(loc(0,-.005,.840),(.271,.199,.421))],blue,person)
    ovals("Neighbor • scarf",[(loc(0,-.024,1.118),(.187,.176,.085))],scarf,person)
    ovals("Neighbor • face",[(loc(0,-.049,1.272),(.143,.137,.167))],skin,person)
    ovals("Neighbor • nose",[(loc(.014,-.179,1.257),(.041,.036,.038))],skin,person)
    ovals("Neighbor • eyes",[(loc(s*.048,-.168,1.294),(.014,.008,.015)) for s in (-1,1)],black,person)
    ovals("Neighbor • cap",[(loc(0,-.024,1.392),(.151,.142,.111)),(loc(0,-.023,1.501),(.051,.049,.056))],black,person)
    for s in (-1,1):
        arm=[loc(s*.205,-.019,1.01),loc(s*.208,-.155,.815),loc(-.085+s*.140,-.250,.832+s*.104)]
        tube("Neighbor • sleeve",arm,.087,blue,person)
        ovals("Neighbor • mitten",[(arm[-1],(.078,.064,.067))],black,person)
    tube("Shovel • wood handle",[loc(.195,-.238,1.016),loc(-.535,-.40,.731)],.029,oak,person)
    shovel=box("Shovel • steel scoop",loc(-.637,-.420,.695),(.299,.264,.078),steel,person,.041)
    shovel.rotation_euler.y=-.31

    lx,ly=1.84,3.34
    tube("Streetlamp • bent pole",[(lx,ly,.17),(lx,ly,2.42),(lx-.062,ly,2.58),(lx-.202,ly,2.67),(lx-.505,ly,2.67)],.044,black,outside)
    box("Streetlamp • hood",(lx-.57,ly,2.661),(.28,.166,.113),black,outside,.040)
    box("Streetlamp • honey glass",(lx-.57,ly,2.595),(.223,.133,.039),lightbulb,outside,.018)

    # A gradient backdrop stands behind the garden and fence.
    sky=bpy.data.materials.new("Dawn • pastel sky")
    sky.use_nodes=True
    nodes=sky.node_tree.nodes
    nodes.clear()
    coordinates=nodes.new("ShaderNodeTexCoord")
    split=nodes.new("ShaderNodeSeparateXYZ")
    gradient=nodes.new("ShaderNodeValToRGB")
    gradient.color_ramp.elements[0].color=(.48,.28,.231,1)
    gradient.color_ramp.elements[1].color=(.052,.117,.225,1)
    gradient.color_ramp.elements.new(.38).color=(.23,.30,.436,1)
    emission=nodes.new("ShaderNodeEmission")
    emission.inputs["Strength"].default_value=.71
    output=nodes.new("ShaderNodeOutputMaterial")
    for a,b in ((coordinates.outputs["Generated"],split.inputs[0]),(split.outputs["Z"],gradient.inputs[0]),
                (gradient.outputs[0],emission.inputs["Color"]),(emission.outputs[0],output.inputs[0])):
        sky.node_tree.links.new(a,b)
    box("Dawn sky",(0,13,3.1),(36,.1,8),sky,outside,0)

    def light(name,pos,target,power,color,size):
        data=bpy.data.lights.new(name,"AREA")
        data.energy,data.color,data.shape,data.size=power,color,"DISK",size
        item=obj(name,data,studio)
        item.location=pos
        item.rotation_euler=(Vector(target)-item.location).to_track_quat("-Z","Y").to_euler()
    light("Kitchen • warm window-side bounce",(-2.5,-2.3,3.2),(-.3,-.18,1.34),215,(1,.69,.40),2.6)
    light("Kitchen • gentle front fill",(1,-3,2.0),(-.7,-.35,1.14),44,(1,.85,.67),2.2)
    light("Garden • cool dawn",(-1.5,4.2,6.4),(.9,2.9,.76),935,(.57,.73,1),6.2)
    light("Garden • streetlamp pool",(lx-.57,ly,2.56),(1.04,2.64,.40),112,(1,.58,.26),.35)
    world=bpy.data.worlds.new("Quiet winter morning")
    world.use_nodes=True
    background=next(n for n in world.node_tree.nodes if n.type=="BACKGROUND")
    background.inputs["Color"].default_value=(.19,.29,.47,1)
    background.inputs["Strength"].default_value=.23
    scene.world=world
    data=bpy.data.cameras.new("Kitchen camera")
    data.lens=42
    camera=obj("Kitchen camera",data,studio)
    camera.location=(-.30,-3.49,1.864)
    camera.rotation_euler=(Vector((.095,.04,1.69))-camera.location).to_track_quat("-Z","Y").to_euler()
    scene.camera=camera
    data.dof.use_dof=True
    data.dof.aperture_fstop=2.0
    forward=camera.rotation_euler.to_matrix() @ Vector((0,0,-1))
    for frame,target in ((1,(cx,cy,cz+.18)),(17,(cx,cy,cz+.18)),(48,loc(0,-.04,1.15)),(72,loc(0,-.04,1.15))):
        data.dof.focus_distance=(Vector(target)-camera.location).dot(forward)
        data.dof.keyframe_insert(data_path="focus_distance",frame=frame)
    scene.timeline_markers.new("Coffee in focus",frame=1)
    scene.timeline_markers.new("Neighbor in focus",frame=48)
    scene.frame_end=72
    scene.render.fps=24
    configure_cycles(scene)
    scene.cycles.samples=48
    scene.render.resolution_x,scene.render.resolution_y=1200,900
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format="PNG"
    scene.view_settings.view_transform="AgX"
    scene.frame_set(1)
    return scene


if __name__=="__main__":
    output=Path(os.environ.get("WINTER_WINDOW_OUTPUT",DEFAULT)).expanduser().resolve()
    if output.suffix.lower()!=".blend" or output.exists():
        raise ValueError(f"Choose a new .blend output path: {output}")
    output.parent.mkdir(parents=True,exist_ok=True)
    scene=build_scene()
    window=bpy.context.window
    window.scene=scene
    for area in window.screen.areas:
        if area.type=="VIEW_3D":
            area.spaces.active.region_3d.view_perspective="CAMERA"
            area.spaces.active.shading.color_type="MATERIAL"
            area.spaces.active.overlay.show_overlays=False
    scene.render.filepath="//"+output.with_suffix(".png").name
    bpy.ops.wm.save_as_mainfile(filepath=str(output),compress=True)
