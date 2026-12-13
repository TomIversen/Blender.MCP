"""Build an original BLENDER.MCP neon sign and its power-on animation."""

import math
import os
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scene_tools import configure_cycles


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUTPUT = ROOT / "scenes" / "logo-sign" / "blender-mcp-sign-generated.blend"
HERO_FRAME = 72
FPS = 24
FRAMES = 96

# Original monoline letterforms. Points are in the plane of the sign.
GLYPHS = {
    "B": (.52, [
        [(.0,0),(.0,1),(.34,1),(.49,.88),(.49,.68),(.34,.52),(.0,.52)],
        [(.34,.52),(.53,.37),(.53,.16),(.36,0),(.0,0)],
    ]),
    "L": (.48, [[(.0,1),(.0,0),(.48,0)]]),
    "E": (.49, [[(.49,1),(.0,1),(.0,0),(.49,0)],[(.0,.52),(.40,.52)]]),
    "N": (.56, [[(.0,0),(.0,1),(.56,0),(.56,1)]]),
    "D": (.54, [[(.0,0),(.0,1),(.31,1),(.54,.78),(.54,.22),(.31,0),(.0,0)]]),
    "R": (.53, [[(.0,0),(.0,1),(.34,1),(.52,.87),(.52,.67),(.34,.54),(.0,.54)],[(.24,.54),(.55,0)]]),
    ".": (.10, [[(.05,0),(.05,.018)]]),
    "M": (.65, [[(.0,0),(.0,1),(.325,.48),(.65,1),(.65,0)]]),
    "C": (.53, [[(.53,.88),(.42,1),(.17,1),(.0,.82),(.0,.18),(.17,0),(.42,0),(.53,.12)]]),
    "P": (.52, [[(.0,0),(.0,1),(.34,1),(.52,.84),(.52,.66),(.34,.52),(.0,.52)]]),
}


def rounded_path(points, radius=.10):
    """Sample a quadratic rounding at each interior corner."""
    points = [Vector(point) for point in points]
    rounded = [points[0]]
    for a,b,c in zip(points,points[1:],points[2:]):
        first, last = a-b, c-b
        cut = min(radius, first.length*.35, last.length*.35)
        start, end = b + first.normalized()*cut, b + last.normalized()*cut
        for i in range(9):
            t=i/8
            rounded.append(start*(1-t)**2 + b*2*t*(1-t) + end*t*t)
    return rounded+[points[-1]]


def build_scene():
    scene = bpy.data.scenes.new("3D Logo Sign")
    groups = {}
    for name in ("Sign housing", "Brushed letter channels", "Neon circuits", "Studio"):
        collection=bpy.data.collections.new(name)
        scene.collection.children.link(collection)
        groups[name]=collection

    def item(name,data,group,mat=None):
        ob=bpy.data.objects.new(name,data)
        groups[group].objects.link(ob)
        if mat is not None:
            data.materials.append(mat)
        return ob

    def material(name,color,roughness=.44,metal=0,anisotropy=0):
        mat=bpy.data.materials.new(name)
        mat.diffuse_color=(*color,1)
        mat.use_nodes=True
        shader=next(node for node in mat.node_tree.nodes if node.type=="BSDF_PRINCIPLED")
        shader.inputs["Base Color"].default_value=(*color,1)
        shader.inputs["Roughness"].default_value=roughness
        shader.inputs["Metallic"].default_value=metal
        shader.inputs["Anisotropic"].default_value=anisotropy
        return mat,shader

    def grain(mat,shader,scale,stretch,strength,distance):
        nodes=mat.node_tree.nodes
        links=mat.node_tree.links
        coords=nodes.new("ShaderNodeTexCoord")
        direction=nodes.new("ShaderNodeVectorMath")
        direction.operation="MULTIPLY"
        direction.inputs[1].default_value=stretch
        noise=nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value=scale
        noise.inputs["Detail"].default_value=2.2
        bump=nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value=strength
        bump.inputs["Distance"].default_value=distance
        links.new(coords.outputs["Object"],direction.inputs[0])
        links.new(direction.outputs["Vector"],noise.inputs["Vector"])
        links.new(noise.outputs["Fac"],bump.inputs["Height"])
        links.new(bump.outputs["Normal"],shader.inputs["Normal"])

    face,face_shader=material("Panel • midnight blue enamel",(.022,.048,.071),.30,.43)
    grain(face,face_shader,46,(1,1,1),.16,.018)
    brushed,brushed_shader=material("Channels • brushed aluminum",(.38,.43,.48),.29,.89,.64)
    grain(brushed,brushed_shader,72,(.21,2.0,5.5),.29,.010)
    edge,edge_shader=material("Frame • brushed blackened steel",(.105,.132,.15),.26,.82,.52)
    grain(edge,edge_shader,61,(.21,2.0,4.0),.21,.010)
    black,_=material("Channel recess • rubber",(.011,.021,.027),.37,.12)
    bolt,_=material("Fasteners • satin titanium",(.275,.32,.34),.31,.82)
    wall,wall_shader=material("Backdrop • blue concrete",(.061,.089,.106),.91)
    grain(wall,wall_shader,40,(1,1,1),.26,.034)
    blue,blue_shader=material("Cyan neon circuit",(.16,.62,.72),.28,.04)
    amber,amber_shader=material("Amber neon circuit",(.80,.26,.067),.28,.04)
    blue_shader.inputs["Emission Color"].default_value=(.095,.85,1,1)
    amber_shader.inputs["Emission Color"].default_value=(1,.325,.066,1)

    def box(name,pos,size,bevel,mat,group="Sign housing"):
        x,y,z=(value/2 for value in size)
        verts=[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
        faces=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
        data=bpy.data.meshes.new(name)
        data.from_pydata(verts,[],faces)
        data.update()
        ob=item(name,data,group,mat)
        ob.location=pos
        if bevel:
            modifier=ob.modifiers.new("Machined radius","BEVEL")
            modifier.width=bevel
            modifier.segments=6
            ob.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
        return ob

    def tube(name,points,depth,y,mat,group,flatten=1):
        curve=bpy.data.curves.new(name,"CURVE")
        curve.dimensions="3D"
        curve.bevel_depth=depth
        curve.bevel_resolution=4
        curve.use_fill_caps=True
        spline=curve.splines.new("POLY")
        spline.points.add(len(points)-1)
        spline.points.foreach_set("co",[coordinate for x,z in points for coordinate in (x,0,z,1)])
        ob=item(name,curve,group,mat)
        ob.location.y=y
        ob.scale.y=flatten
        return ob

    def fastener(x,z):
        name="Recessed hex fastener"
        verts=[]
        for radius,y,offset in ((.15,-.168,0),(.135,-.195,0),(.104,-.203,0),(.052,-.203,math.pi/6),(.049,-.182,math.pi/6)):
            for i in range(24):
                a=math.tau*i/24
                if radius<.06:
                    sector=(a-offset+math.pi/6)%(math.pi/3)-math.pi/6
                    width=radius*math.cos(math.pi/6)/math.cos(sector)
                else:
                    width=radius
                verts.append((x+width*math.cos(a),y,z+width*math.sin(a)))
        faces=[]
        for row in range(4):
            for i in range(24):
                j=(i+1)%24
                faces.append((row*24+j,row*24+i,(row+1)*24+i,(row+1)*24+j))
        faces.append(tuple(range(96,120)))
        data=bpy.data.meshes.new(name)
        data.from_pydata(verts,[],faces)
        data.update()
        ob=item(name,data,"Sign housing",bolt)
        data.materials.append(black)
        data.polygons[-1].material_index=1
        for polygon in data.polygons:
            polygon.use_smooth=polygon.index<48
        return ob

    center=2.15
    box("Wall • concrete", (0,1.00,4.5),(80,.54,9),.0,wall,"Studio")
    box("Floor • concrete",(0,-5.5,-.12),(80,13.3,.23),0,wall,"Studio")
    box("Mount • recessed standoff",(0,.48,center),(6.98,.47,1.83),.065,black)
    box("Housing • anodized outer frame",(0,.191,center),(8.0,.34,2.64),.152,edge)
    box("Housing • thin front bezel",(0,.002,center),(7.93,.15,2.57),.070,brushed)
    box("Housing • enamel face",(0,-.084,center),(7.78,.144,2.42),.067,face)

    for sign in (-1,1):
        z=center+sign*.77
        for start,end in ((-3.21,-.27),(.27,3.21)):
            tube("Inset rule",[(start,z),(end,z)],.015,-.160,edge,"Sign housing",.44)
        for x in (-3.62,3.62):
            fastener(x,center+sign*.90)

    word="BLENDER.MCP"
    letter_scale=.83
    spacing=.197
    total=(sum(GLYPHS[letter][0] for letter in word)+spacing*(len(word)-1))*letter_scale
    x=-total/2
    line_base=center-.5*letter_scale
    for index,letter in enumerate(word):
        width,paths=GLYPHS[letter]
        mat=blue if index<7 else amber
        for stroke,points in enumerate(paths,1):
            path=[(x+point.x*letter_scale,line_base+point.y*letter_scale) for point in rounded_path(points,.115)]
            start,end=path[0],path[-1]
            label=f"{index+1:02d} {letter} / {stroke}"
            if letter==".":
                # The dot uses a round machined socket rather than a letter channel.
                box("Separator • recessed socket",(start[0],-.181,start[1]+.022),(.197,.09,.197),.043,edge)
                tube(label+" • neon",[(start[0],start[1]+.001),(end[0],end[1]+.037)],.045,-.249,mat,"Neon circuits")
            else:
                tube(label+" • aluminum channel",path,.081,-.186,brushed,"Brushed letter channels",.66)
                tube(label+" • channel liner",path,.051,-.234,black,"Brushed letter channels",.51)
                tube(label+" • neon tube",path,.029,-.263,mat,"Neon circuits")
        x+=(width+spacing)*letter_scale

    def area(name,position,target,energy,color,size,shape="DISK",height=None,group="Studio"):
        data=bpy.data.lights.new(name,"AREA")
        data.energy=energy
        data.color=color
        data.shape=shape
        data.size=size
        if height is not None:
            data.size_y=height
        ob=item(name,data,group)
        ob.location=position
        ob.rotation_euler=(Vector(target)-ob.location).to_track_quat("-Z","Y").to_euler()
        return ob

    area("Studio • upper softbox",(-4.8,-5.6,7.7),(0,0,2.0),630,(.73,.84,1),4.9,"RECTANGLE",2.3)
    area("Studio • rim strip",(4.9,-1.3,5.9),(1,0,2.1),365,(.73,.87,1),3.8,"RECTANGLE",.73)
    area("Studio • underfill",(0,-3.4,.40),(0,0,1.8),66,(.50,.66,1),5.4,"RECTANGLE",.55)
    blue_wash=area("Cyan spill • lower edge",(-1.30,.07,1.02),(-1.30,.735,.67),0,(.05,.62,1),3.20,"RECTANGLE",.30,"Neon circuits")
    amber_wash=area("Amber spill • lower edge",(2.20,.067,1.02),(2.20,.735,.69),0,(1,.28,.052),1.94,"RECTANGLE",.27,"Neon circuits")
    cyan_face=area("Cyan spill • letter channels",(-1.30,-.48,2.13),(-1.30,-.14,2.13),0,(.045,.56,1),3.63,"RECTANGLE",.20,"Neon circuits")
    amber_face=area("Amber spill • letter channels",(1.94,-.47,2.13),(1.94,-.14,2.13),0,(1,.31,.047),1.75,"RECTANGLE",.22,"Neon circuits")

    def animate_socket(socket,events,scale):
        for frame,value in events:
            socket.default_value=scale*value
            socket.keyframe_insert("default_value",frame=frame)

    def animate_energy(light,events,scale):
        for frame,value in events:
            light.data.energy=scale*value
            light.data.keyframe_insert("energy",frame=frame)

    cyan_events=[(1,.005),(15,.005),(17,.24),(18,.055),(21,.42),(23,.13),(31,.84),(43,1),(96,1)]
    amber_events=[(1,.002),(33,.002),(35,.23),(36,.065),(39,.61),(41,.22),(49,.85),(60,1),(96,1)]
    for shader,lights,events,strength in ((blue_shader,((blue_wash,30),(cyan_face,12)),cyan_events,5.5),(amber_shader,((amber_wash,23),(amber_face,9)),amber_events,6.6)):
        animate_socket(shader.inputs["Emission Strength"],events,strength)
        for light,energy in lights:
            animate_energy(light,events,energy)

    camera_data=bpy.data.cameras.new("Hero camera")
    camera_data.type="ORTHO"
    camera_data.ortho_scale=9.30
    camera=item("Hero camera",camera_data,"Studio")
    camera.location=(2.95,-14.0,5.68)
    camera.rotation_euler=(Vector((0,0,1.97))-camera.location).to_track_quat("-Z","Y").to_euler()
    scene.camera=camera

    world=bpy.data.worlds.new("Night studio")
    world.use_nodes=True
    background=next(node for node in world.node_tree.nodes if node.type=="BACKGROUND")
    background.inputs["Color"].default_value=(.10,.155,.215,1)
    background.inputs["Strength"].default_value=.20
    scene.world=world

    compositor=bpy.data.node_groups.new("Neon bloom","CompositorNodeTree")
    compositor.interface.new_socket(name="Image",in_out="OUTPUT",socket_type="NodeSocketColor")
    scene.compositing_node_group=compositor
    layers=compositor.nodes.new("CompositorNodeRLayers")
    layers.scene=scene
    layers.location=(-320,0)
    glare=compositor.nodes.new("CompositorNodeGlare")
    glare.inputs["Type"].default_value="Fog Glow"
    glare.inputs["Quality"].default_value="High"
    glare.location=(-80,0)
    for name,value in (("Threshold",1.15),("Strength",.84),("Size",.31)):
        if glare.inputs.get(name) is not None:
            glare.inputs[name].default_value=value
    output=compositor.nodes.new("NodeGroupOutput")
    output.location=(210,0)
    compositor.links.new(layers.outputs["Image"],glare.inputs["Image"])
    compositor.links.new(glare.outputs["Image"],output.inputs["Image"])

    configure_cycles(scene)
    scene.cycles.samples=40
    scene.cycles.max_bounces=6
    scene.render.resolution_x=1200
    scene.render.resolution_y=800
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format="PNG"
    scene.render.fps=FPS
    scene.render.fps_base=1.0
    scene.frame_start=1
    scene.frame_end=FRAMES
    scene.unit_settings.system="METRIC"
    scene.view_settings.view_transform="AgX"
    for label,frame in (("Standby",1),("Cyan circuit",15),("Amber circuit",33),("Full power",60)):
        scene.timeline_markers.new(label,frame=frame)
    scene.frame_set(HERO_FRAME)
    return scene


def save_scene(output):
    output=Path(output).expanduser().resolve()
    if output.suffix.lower()!=".blend":
        raise ValueError("Choose an output filename ending in .blend.")
    if output.exists():
        raise FileExistsError(output)
    output.parent.mkdir(parents=True,exist_ok=True)
    scene=build_scene()
    window=bpy.context.window
    window.scene=scene
    for area in window.screen.areas:
        if area.type=="VIEW_3D":
            space=area.spaces.active
            space.shading.color_type="MATERIAL"
            space.overlay.show_overlays=False
            space.region_3d.view_perspective="CAMERA"
            space.region_3d.view_camera_zoom=3
    scene.render.filepath="//"+output.with_suffix(".png").name
    bpy.ops.wm.save_as_mainfile(filepath=str(output),compress=True)
    print(f"Saved {scene.name} with {len(scene.objects)} objects to {output}")


if __name__=="__main__":
    save_scene(os.environ.get("LOGO_SIGN_OUTPUT",DEFAULT_OUTPUT))

