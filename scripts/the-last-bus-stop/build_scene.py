"""Build a blue-hour bus stop diorama in Blender 5.2."""

import math
import os
import random
import runpy
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scene_tools import configure_cycles


ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "scenes/the-last-bus-stop/the-last-bus-stop-generated.blend"


def build():
    rng = random.Random(46)
    scene = bpy.data.scenes.new("The Last Bus Stop")
    collection = bpy.data.collections.new("Winter roadside")
    scene.collection.children.link(collection)

    def mat(name,color,rough=.54,metal=0,glow=0,texture=0):
        m=bpy.data.materials.new(name)
        m.diffuse_color=(*color,1)
        m.use_nodes=True
        n=m.node_tree.nodes
        p=next(s for s in n if s.type=="BSDF_PRINCIPLED")
        for k,v in (("Base Color",(*color,1)),("Roughness",rough),("Metallic",metal),("Emission Color",(*color,1)),("Emission Strength",glow)):
            p.inputs[k].default_value=v
        if texture:
            noise=n.new("ShaderNodeTexNoise")
            noise.inputs["Scale"].default_value=texture
            bump=n.new("ShaderNodeBump")
            bump.inputs["Strength"].default_value=.24
            bump.inputs["Distance"].default_value=.015
            m.node_tree.links.new(noise.outputs["Fac"],bump.inputs["Height"])
            m.node_tree.links.new(bump.outputs["Normal"],p.inputs["Normal"])
        return m

    snow=mat("Snow • blue powder",(.77,.87,.97),.72,texture=52)
    powder=mat("Snow • fresh white",(.92,.96,1),.68,texture=60)
    blue=mat("Shelter • petrol enamel",(.043,.177,.228),.32,.40)
    dark=mat("Plinth and steel • midnight",(.026,.061,.086),.42,.42)
    road=mat("Road • damp asphalt",(.042,.060,.074),.40,texture=82)
    backdrop=mat("Studio • blue hour",(.022,.064,.105),.77)
    slate=mat("Concrete curb",(.29,.346,.362),.74)
    wood=mat("Bench • weathered ash",(.47,.225,.096),.56,texture=40)
    amber=mat("Lamp • amber diffuser",(1,.59,.209),.33,glow=4)
    white=mat("Sign • ivory enamel",(.88,.861,.734),.40)
    paper=mat("Timetable • warm paper",(.82,.722,.518),.70)
    coat=mat("Coat • moss wool",(.092,.197,.155),.76,texture=91)
    scarf=mat("Scarf • rust wool",(.68,.127,.054),.72,texture=98)
    pants=mat("Clothing • navy twill",(.041,.072,.096),.75,texture=75)
    skin=mat("Face • peach",(.59,.276,.142),.60)
    bark=mat("Spruce • bark",(.141,.084,.052),.82)
    pine=mat("Spruce • cold green",(.04,.16,.155),.73)
    compressed=mat("Snow • compacted footprints",(.48,.64,.76),.77)
    glass=bpy.data.materials.new("Shelter • clear glass")
    glass.diffuse_color=(.5,.71,.82,.15)
    glass.use_nodes=True
    nodes=glass.node_tree.nodes
    nodes.clear()
    trans=nodes.new("ShaderNodeBsdfTransparent")
    trans.inputs["Color"].default_value=(.95,.985,1,1)
    gloss=nodes.new("ShaderNodeBsdfAnisotropic")
    gloss.inputs["Roughness"].default_value=.16
    mix=nodes.new("ShaderNodeMixShader")
    mix.inputs[0].default_value=.075
    target=nodes.new("ShaderNodeOutputMaterial")
    for a,b in ((trans.outputs[0],mix.inputs[1]),(gloss.outputs[0],mix.inputs[2]),(mix.outputs[0],target.inputs[0])):
        glass.node_tree.links.new(a,b)

    def obj(name,data,m=None):
        ob=bpy.data.objects.new(name,data)
        collection.objects.link(ob)
        if m is not None:
            data.materials.append(m)
        return ob

    def mesh(name,v,f,m):
        x=bpy.data.meshes.new(name)
        x.from_pydata(v,[],f)
        x.update()
        return obj(name,x,m)

    def box(name,pos,size,m,r=.012,ang=0):
        x,y,z=(a/2 for a in size)
        o=mesh(name,[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)],
               [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
        o.location,o.rotation_euler.z=pos,ang
        if r:
            b=o.modifiers.new("Soft edges","BEVEL")
            b.width,b.segments=r,3
            o.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
        return o

    def spheres(name,entries,m,detail=16):
        bm=bmesh.new()
        for pos,size in entries:
            transform=Matrix.Translation(Vector(pos))@Matrix.Diagonal((*size,1))
            bmesh.ops.create_uvsphere(bm,u_segments=detail,v_segments=max(5,detail//2),radius=1,matrix=transform)
        data=bpy.data.meshes.new(name)
        bm.to_mesh(data)
        bm.free()
        for poly in data.polygons:
            poly.use_smooth=True
        return obj(name,data,m)

    def oval(name,pos,size,m,rotation=(0,0,0)):
        o=spheres(name,[((0,0,0),size)],m)
        o.location,o.rotation_euler=pos,rotation
        return o

    def line(name,points,r,m):
        c=bpy.data.curves.new(name,"CURVE")
        c.dimensions,c.bevel_depth,c.bevel_resolution="3D",r,3
        c.use_fill_caps=True
        s=c.splines.new("POLY")
        s.points.add(len(points)-1)
        s.points.foreach_set("co",[v for p in points for v in (*p,1)])
        return obj(name,c,m)

    def text(name,body,pos,size,m):
        c=bpy.data.curves.new(name,"FONT")
        c.body,c.size,c.align_x,c.align_y=body,size,"CENTER","CENTER"
        o=obj(name,c,m)
        o.location=pos
        o.rotation_euler.x=math.pi/2
        return o

    # Snow platform and wet road at the front of the diorama.
    box("Midnight plinth",(0,0,.04),(8.55,4.66,.32),dark,.17)
    box("Damp road",(0,-1.28,.208),(8.39,1.97,.041),road,.032)
    for i in range(8):
        box("Faded road marking",(-3.66+i*1.046,-1.40,.232),(.56,.042,.008),white,.003)
    box("Raised concrete curb",(0,-.277,.247),(8.37,.099,.111),slate,.022)
    footprints=[(-3.57+i*.322,-.02+i*.047+(.10 if i%2 else -.064)) for i in range(9)]
    def surface(x,y):
        drift=.107*math.exp(-((x+3.35)**2/.63+(y-1.51)**2/1.02))
        drift+=.100*math.exp(-((x-3.35)**2/1.22+(y-1.73)**2/.82))
        dip=sum(.030*math.exp(-((x-a)**2/.014+(y-b)**2/.0047)) for a,b in footprints)
        return .315+drift+.019*math.sin(3.0*x)*math.sin(2.2*y)-dip

    cols,rows=140,44
    verts=[]
    for i in range(rows+1):
        for j in range(cols+1):
            x,y=-4.15+8.3*j/cols,-.244+2.49*i/rows
            verts.append((x,y,surface(x,y)))
    faces=[]
    for i in range(rows):
        for j in range(cols):
            q=i*(cols+1)+j
            faces.append((q,q+1,q+cols+2,q+cols+1))
    terrain=mesh("Snow • footprints pressed into raised bank",verts,faces,snow)
    terrain.data.materials.append(compressed)
    for p in terrain.data.polygons:
        p.use_smooth=True
        if any((p.center.x-a)**2/.010+(p.center.y-b)**2/.0038<1 for a,b in footprints):
            p.material_index=1
    terrain.modifiers.new("Packed snow edge","SOLIDIFY").thickness=.115

    # Shelter with a timber bench, clear panes, and a readable stop sign.
    for x in (-.57,1.80):
        for y in (.44,1.57):
            box("Shelter • enamel post",(x,y,1.32),(.083,.083,2.10),blue,.012)
    for x in (-.57,1.80):
        box("Shelter • side glazing",(x,1.030,1.45),(.02,1.07,1.66),glass,.004)
        box("Shelter • side rail",(x,1.01,.60),(.058,1.14,.066),blue)
    for x in (-.12,.78,1.42):
        box("Shelter • back glazing",(x,1.568,1.45),(.91,.018,1.65),glass,.003)
    for x in (.24,1.02):
        box("Shelter • back mullion",(x,1.58,1.43),(.055,.068,1.93),blue)
    box("Shelter • back rail",(.615,1.576,.605),(2.36,.065,.073),blue)
    box("Shelter • rounded roof",(.615,1.008,2.429),(2.72,1.40,.171),blue,.065)
    box("Shelter • snow on roof",(.615,1.018,2.545),(2.745,1.412,.141),powder,.068)
    box("Shelter • lit fascia",(.615,.286,2.403),(2.20,.041,.202),dark,.023)
    text("Stop name","LAST STOP",(.615,.263,2.408),.134,white)
    box("Shelter • warm strip",(.615,.839,2.326),(1.85,.055,.030),amber,.010)
    for x in (-.25,1.47):
        box("Bench • brackets",(x,1.25,.53),(.071,.27,.418),blue)
    for y in (1.07,1.18,1.29):
        box("Bench • ash seat slat",(.61,y,.776),(1.92,.093,.065),wood,.019)
    for z in (1.02,1.13):
        box("Bench • ash back slat",(.61,1.365,z),(1.92,.067,.083),wood,.016)
    box("Timetable • steel holder",(1.32,1.521,1.72),(.383,.041,.534),blue,.018)
    box("Timetable • printed card",(1.32,1.493,1.72),(.319,.014,.467),paper,.009)
    text("Timetable heading","BUS", (1.32,1.484,1.868),.091,blue)
    for row in range(6):
        box("Timetable • rule",(1.32,1.484,1.782-row*.052),(.232,.004,.008),blue,.001)
        for col in range(3):
            box("Timetable • departure entry",(1.246+col*.075,1.482,1.764-row*.052),(.031,.004,.006),dark,0)

    # One winter traveler, facing the road with hands tucked into the coat.
    x,y=-1.00,.244
    z=surface(x,y)
    for s in (-1,1):
        oval("Traveler • trousers",(x+s*.102,y,z+.329),(.102,.107,.304),pants)
        box("Traveler • winter boot",(x+s*.102,y-.080,z+.087),(.167,.294,.172),dark,.052)
    oval("Traveler • long wool coat",(x,y,z+.849),(.273,.196,.450),coat)
    oval("Traveler • coat hem",(x,y+.002,z+.592),(.244,.178,.189),coat)
    for s in (-1,1):
        oval("Traveler • tucked sleeve",(x+s*.201,y-.061,z+.847),(.105,.100,.265),coat,(.28,s*.22,0))
        oval("Traveler • mitten",(x+s*.141,y-.157,z+.692),(.077,.060,.096),pants,(.20,0,s*.2))
    oval("Traveler • neck scarf",(x,y-.014,z+1.111),(.190,.169,.096),scarf)
    box("Traveler • loose scarf end",(x+.103,y-.182,z+.976),(.122,.057,.300),scarf,.026,-.18)
    oval("Traveler • face",(x,y-.023,z+1.287),(.145,.135,.182),skin)
    oval("Traveler • nose",(x+.015,y-.150,z+1.272),(.040,.047,.041),skin)
    for s in (-1,1):
        oval("Traveler • eye",(x+s*.051,y-.137,z+1.306),(.014,.009,.014),dark)
    oval("Traveler • knitted cap",(x,y-.015,z+1.418),(.153,.139,.126),pants)
    oval("Traveler • beanie cuff",(x,y-.015,z+1.366),(.157,.145,.044),pants)
    oval("Traveler • hat pompom",(x-.023,y-.004,z+1.539),(.047,.044,.052),scarf)

    # An amber streetlight above the waiting figure and the stop marker.
    line("Streetlamp • bent steel pole",[(-1.90,.37,.31),(-1.90,.37,2.68),(-1.875,.37,2.91),
         (-1.75,.37,3.045),(-1.58,.37,3.093),(-1.32,.37,3.093)],.053,dark)
    box("Streetlamp • hood",(-1.233,.37,3.083),(.36,.193,.119),dark,.050)
    box("Streetlamp • glowing lens",(-1.236,.37,3.017),(.281,.142,.039),amber,.018)
    line("Bus sign • pole",[(2.24,.18,.30),(2.24,.18,2.49)],.039,blue)
    box("Bus sign • petrol plaque",(2.24,.166,2.267),(.402,.083,.417),blue,.052)
    box("Bus sign • ivory field",(2.24,.119,2.267),(.314,.014,.312),white,.031)
    text("Bus sign lettering","BUS",(2.24,.109,2.265),.113,blue)

    for i,(x,y,h,r) in enumerate(((-3.21,1.52,1.84,.48),(-2.63,1.83,2.37,.53),(2.94,1.74,1.93,.43),(3.64,1.48,1.29,.33))):
        z=surface(x,y)
        line("Spruce • trunk",[(x,y,z),(x,y,z+h*.76)],.064,bark)
        for a,b,ratio in ((.12,.54,1),(.31,.72,.81),(.55,.89,.62),(.69,1,.40)):
            for dr,m in ((0,pine),(.075,powder)):
                rings=[]
                for radius,height in ((r*ratio*.92,a+dr),(r*ratio,b*.33+a*.67+dr),(.029,min(b+dr,1.04))):
                    rings.extend((x+radius*(1+.11*math.sin(5*u))*math.cos(u),y+radius*(1+.11*math.sin(5*u))*math.sin(u),z+h*height) for u in (math.tau*j/18 for j in range(18)))
                faces=[(offset+j,offset+(j+1)%18,offset+18+(j+1)%18,offset+18+j) for offset in (0,18) for j in range(18)]
                faces.append(tuple(range(36,54)))
                mesh("Spruce • layered crown",rings,faces,m)
    particles=[]
    for i in range(102):
        x,y,z=rng.uniform(-4.08,4.08),rng.uniform(-1.40,2.22),rng.uniform(.48,3.27)
        r=rng.uniform(.009,.026)
        particles.append(((x,y,z),(r,r,r*1.13)))
    spheres("Drifting snow",particles,powder,8)
    box("Studio floor",(0,0,-.165),(170,170,.07),backdrop,0)

    def light(name,pos,target,energy,color,size,shape="DISK",height=0):
        d=bpy.data.lights.new(name,"AREA")
        d.energy,d.color,d.shape,d.size=energy,color,shape,size
        if height:
            d.size_y=height
        o=obj(name,d)
        o.location=pos
        o.rotation_euler=(Vector(target)-o.location).to_track_quat("-Z","Y").to_euler()
    light("Blue dusk key",(-3.8,-3.4,7.5),(0,0,1.1),665,(.57,.75,1),5.4)
    light("Cool rim",(2.2,4.0,5.9),(0,0,1.0),1420,(.43,.65,1),5.2)
    light("Road bounce",(5.2,-4.0,3.1),(0,-.6,.9),237,(.70,.85,1),4.3)
    light("Streetlamp • warm pool",(-1.24,.37,2.985),(-.94,.11,.40),253,(1,.52,.17),.34)
    light("Shelter • interior strip",(.65,.84,2.299),(.62,1.2,.63),68,(1,.69,.37),1.63,"RECTANGLE",.14)
    world=bpy.data.worlds.new("Blue hour")
    world.use_nodes=True
    background=next(n for n in world.node_tree.nodes if n.type=="BACKGROUND")
    background.inputs["Color"].default_value=(.13,.23,.41,1)
    background.inputs["Strength"].default_value=.24
    scene.world=world

    data=bpy.data.cameras.new("Roadside camera")
    data.type,data.ortho_scale="ORTHO",10.38
    cam=obj("Roadside camera",data)
    cam.location=(4.48,-9.75,5.34)
    cam.rotation_euler=(Vector((0,.01,1.23))-cam.location).to_track_quat("-Z","Y").to_euler()
    scene.camera=cam
    configure_cycles(scene)
    scene.cycles.samples=40
    scene.render.resolution_x,scene.render.resolution_y=1200,900
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format="PNG"
    scene.view_settings.view_transform="AgX"
    return scene


if __name__=="__main__":
    output=Path(os.environ.get("BUS_STOP_OUTPUT",OUTPUT)).expanduser().resolve()
    if output.suffix.lower()!=".blend" or output.exists():
        raise ValueError(f"Choose a new .blend output path: {output}")
    render=os.environ.get("BUS_STOP_RENDER")=="1"
    image=output.with_suffix(".png")
    if render and image.exists():
        raise FileExistsError(image)
    output.parent.mkdir(parents=True,exist_ok=True)
    scene=build()
    if os.environ.get("BUS_STOP_ANIMATE") == "1":
        runpy.run_path(str(Path(__file__).with_name("animate_scene.py")))["animate"](scene)
    window=bpy.context.window
    window.scene=scene
    for area in window.screen.areas:
        if area.type=="VIEW_3D":
            area.spaces.active.region_3d.view_perspective="CAMERA"
            area.spaces.active.shading.color_type="MATERIAL"
            area.spaces.active.overlay.show_overlays=False
    scene.render.filepath="//"+image.name
    bpy.ops.wm.save_as_mainfile(filepath=str(output),compress=True)
    if render:
        bpy.ops.render.render(write_still=True)
