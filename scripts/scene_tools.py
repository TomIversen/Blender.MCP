"""Shared Blender primitives for the winter scene collection."""
import math
import os
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector


def configure_cycles(scene):
    """Set the saved GPU render and viewport denoising options."""
    scene.render.engine = "CYCLES"
    cycles = scene.cycles
    cycles.device = "GPU"
    cycles.use_denoising = True
    cycles.denoiser = "OPENIMAGEDENOISE"
    cycles.denoising_use_gpu = True
    cycles.use_preview_denoising = True
    cycles.preview_denoising_use_gpu = True
    try:
        cycles.preview_denoiser = "OPTIX"
    except TypeError:
        # A headless builder may have no NVIDIA device at save time.
        cycles.preview_denoiser = "AUTO"
    cycles.preview_denoising_start_sample = 1


def key(item, property_name, frame, value):
    setattr(item, property_name, value)
    item.keyframe_insert(data_path=property_name, frame=frame)


class Stage:
    def __init__(self, name):
        self.scene=bpy.data.scenes.new(name)
        self.group(name)

    def group(self, name):
        self.collection=bpy.data.collections.new(name)
        self.scene.collection.children.link(self.collection)

    def obj(self,name,data=None,material=None,parent=None,location=(0,0,0)):
        item=bpy.data.objects.new(name,data)
        self.collection.objects.link(item)
        item.parent=parent
        item.location=location
        if material is not None:
            data.materials.append(material)
        return item

    def mat(self,name,color,roughness=.51,metal=0,emission=0,texture=0,stretch=(1,1,1)):
        material=bpy.data.materials.new(name)
        material.diffuse_color=(*color,1)
        material.use_nodes=True
        nodes,links=material.node_tree.nodes,material.node_tree.links
        shader=next(node for node in nodes if node.type=="BSDF_PRINCIPLED")
        for label,value in (("Base Color",(*color,1)),("Roughness",roughness),("Metallic",metal),
                            ("Emission Color",(*color,1)),("Emission Strength",emission)):
            shader.inputs[label].default_value=value
        if texture:
            coord=nodes.new("ShaderNodeTexCoord")
            vector=nodes.new("ShaderNodeVectorMath")
            vector.operation="MULTIPLY"
            vector.inputs[1].default_value=stretch
            noise=nodes.new("ShaderNodeTexNoise")
            noise.inputs["Scale"].default_value=texture
            noise.inputs["Detail"].default_value=2.5
            bump=nodes.new("ShaderNodeBump")
            bump.inputs["Strength"].default_value=.22
            bump.inputs["Distance"].default_value=.014
            links.new(coord.outputs["Object"],vector.inputs[0])
            links.new(vector.outputs["Vector"],noise.inputs["Vector"])
            links.new(noise.outputs["Fac"],bump.inputs["Height"])
            links.new(bump.outputs["Normal"],shader.inputs["Normal"])
        return material

    @staticmethod
    def shader(material):
        return next(n for n in material.node_tree.nodes if n.type=="BSDF_PRINCIPLED")

    def mesh(self,name,v,f,mat,parent=None,location=(0,0,0)):
        data=bpy.data.meshes.new(name)
        data.from_pydata(v,[],f)
        data.update()
        return self.obj(name,data,mat,parent,location)

    @staticmethod
    def bevel(item,edge,segments=3):
        if edge:
            b=item.modifiers.new("Soft edges","BEVEL")
            b.width,b.segments=edge,segments
            item.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
        return item

    def box(self,name,pos,size,mat,edge=.015,parent=None,rot=(0,0,0)):
        x,y,z=(d/2 for d in size)
        item=self.mesh(name,[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)],
                       [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat,parent,pos)
        item.rotation_euler=rot
        return self.bevel(item,edge)

    def tube(self,name,points,radius,mat,parent=None):
        data=bpy.data.curves.new(name,"CURVE")
        data.dimensions,data.bevel_depth,data.bevel_resolution="3D",radius,3
        data.use_fill_caps=True
        spline=data.splines.new("POLY")
        spline.points.add(len(points)-1)
        spline.points.foreach_set("co",[v for p in points for v in (*p,1)])
        return self.obj(name,data,mat,parent)

    def beam(self,name,start,end,width,depth,mat,parent=None):
        a,b=Vector(start),Vector(end)
        ob=self.box(name,(a+b)/2,(width,depth,(b-a).length),mat,.015,parent)
        ob.rotation_euler=(b-a).to_track_quat("Z","Y").to_euler()
        return ob

    def balls(self,name,entries,mat,parent=None,sides=16):
        bm=bmesh.new()
        for pos,scale in entries:
            transform=Matrix.Translation(Vector(pos)) @ Matrix.Diagonal((*scale,1))
            bmesh.ops.create_uvsphere(bm,u_segments=sides,v_segments=max(5,sides//2),radius=1,matrix=transform)
        d=bpy.data.meshes.new(name)
        bm.to_mesh(d)
        bm.free()
        for poly in d.polygons:
            poly.use_smooth=True
        return self.obj(name,d,mat,parent)

    def oval(self,name,pos,size,mat,parent=None,rot=(0,0,0),sides=22):
        item=self.balls(name,[((0,0,0),size)],mat,parent,sides)
        item.location,item.rotation_euler=pos,rot
        return item

    def lathe(self,name,center,profile,mat,sides=32,wobble=0,parent=None,scale=(1,1)):
        verts=[]
        for row,(r,z) in enumerate(profile):
            for i in range(sides):
                a=i*math.tau/sides
                rad=r*(1+wobble*(.61*math.sin(5*a+row*.29)+.23*math.cos(9*a)))
                verts.append((rad*math.cos(a)*scale[0],rad*math.sin(a)*scale[1],z))
        faces=[(j*sides+i,j*sides+(i+1)%sides,(j+1)*sides+(i+1)%sides,(j+1)*sides+i)
               for j in range(len(profile)-1) for i in range(sides)]
        count=len(faces)
        faces.extend([tuple(reversed(range(sides))),tuple(range(len(verts)-sides,len(verts)))])
        item=self.mesh(name,verts,faces,mat,parent,center)
        for poly in item.data.polygons:
            poly.use_smooth=poly.index<count
        return item

    def patch(self,name,x_lim,y_lim,steps,height,mat):
        nx,ny=steps
        verts=[]
        for j in range(ny+1):
            y=y_lim[0]+(y_lim[1]-y_lim[0])*j/ny
            for i in range(nx+1):
                x=x_lim[0]+(x_lim[1]-x_lim[0])*i/nx
                verts.append((x,y,height(x,y)))
        faces=[]
        for j in range(ny):
            for i in range(nx):
                p=j*(nx+1)+i
                faces.append((p,p+1,p+nx+2,p+nx+1))
        ob=self.mesh(name,verts,faces,mat)
        for p in ob.data.polygons:
            p.use_smooth=True
        return ob

    def text(self,name,text,position,size,mat,parent=None,angle=(math.pi/2,0,0)):
        data=bpy.data.curves.new(name,"FONT")
        data.body,data.size,data.align_x,data.align_y=text,size,"CENTER","CENTER"
        item=self.obj(name,data,mat,parent,position)
        item.rotation_euler=angle
        return item

    def light(self,name,pos,target,energy,color,size,kind="AREA"):
        data=bpy.data.lights.new(name,kind)
        data.energy,data.color=energy,color
        if kind=="AREA":
            data.shape,data.size="DISK",size
        else:
            data.shadow_soft_size=size
        item=self.obj(name,data,location=pos)
        item.rotation_euler=(Vector(target)-item.location).to_track_quat("-Z","Y").to_euler()
        return item

    def world(self,color,strength):
        world=bpy.data.worlds.new("Studio world")
        world.use_nodes=True
        bg=next(n for n in world.node_tree.nodes if n.type=="BACKGROUND")
        bg.inputs["Color"].default_value=(*color,1)
        bg.inputs["Strength"].default_value=strength
        self.scene.world=world

    def gradient_backdrop(self,y,low,high,strength=.65):
        m=bpy.data.materials.new("Sky • vertical color gradient")
        m.use_nodes=True
        nodes,links=m.node_tree.nodes,m.node_tree.links
        nodes.clear()
        coord=nodes.new("ShaderNodeTexCoord")
        split=nodes.new("ShaderNodeSeparateXYZ")
        ramp=nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].color=(*low,1)
        ramp.color_ramp.elements[1].color=(*high,1)
        em=nodes.new("ShaderNodeEmission")
        em.inputs["Strength"].default_value=strength
        out=nodes.new("ShaderNodeOutputMaterial")
        for a,b in ((coord.outputs["Generated"],split.inputs[0]),(split.outputs["Z"],ramp.inputs[0]),
                    (ramp.outputs["Color"],em.inputs["Color"]),(em.outputs[0],out.inputs[0])):
            links.new(a,b)
        self.box("Distant sky gradient",(0,y,5),(60,.10,14),m,0)

    def camera(self,pos,target,lens=40,ortho=None,focus=None,fstop=4):
        data=bpy.data.cameras.new("Scene camera")
        data.lens=lens
        if ortho:
            data.type,data.ortho_scale="ORTHO",ortho
        cam=self.obj("Scene camera",data,location=pos)
        cam.rotation_euler=(Vector(target)-cam.location).to_track_quat("-Z","Y").to_euler()
        if focus is not None:
            data.dof.use_dof=True
            data.dof.focus_distance=(Vector(focus)-cam.location).dot(cam.rotation_euler.to_matrix()@Vector((0,0,-1)))
            data.dof.aperture_fstop=fstop
        self.scene.camera=cam
        return cam

    def spruce(self,x,y,z,h,r,needles,snow,bark):
        self.lathe("Spruce • trunk",(x,y,z),[(.065,0),(.048,h*.62)],bark,10)
        for j,(a,b,w) in enumerate(((.12,.57,1),(.32,.72,.82),(.51,.87,.62),(.68,1,.45))):
            low,high=z+h*a,z+h*b
            span=high-low
            radius=r*w
            self.lathe("Spruce • evergreen bough",(x,y,0),[(.63*radius,low-.018),(radius,low),(.86*radius,low+.19*span),(.55*radius,low+.48*span),(.019,high)],needles,19,.18)
            self.lathe("Spruce • dusted branches",(x,y,0),[(.79*radius,low+.132*span),(.93*radius,low+.253*span),(.77*radius,low+.414*span),(.45*radius,low+.71*span),(.014,high+.034)],snow,19,.18)

    def finish(self,default,hero=1,end=1,size=(1200,900),samples=44,fps=24):
        output=Path(os.environ.get("BLENDER_SCENE_OUTPUT",default)).expanduser().resolve()
        if output.suffix.lower()!=".blend" or output.exists():
            raise ValueError(f"Choose a new .blend output path: {output}")
        output.parent.mkdir(parents=True,exist_ok=True)
        scene=self.scene
        configure_cycles(scene)
        scene.cycles.samples=samples
        scene.render.resolution_x,scene.render.resolution_y=size
        scene.render.resolution_percentage=100
        scene.render.fps,scene.render.fps_base=fps,1
        scene.render.image_settings.file_format="PNG"
        scene.view_settings.view_transform="AgX"
        scene.frame_start,scene.frame_end=1,end
        scene.frame_set(hero)
        scene.render.filepath="//"+output.with_suffix(".png").name
        window=bpy.context.window
        window.scene=scene
        for area in window.screen.areas:
            if area.type=="VIEW_3D":
                area.spaces.active.region_3d.view_perspective="CAMERA"
                area.spaces.active.shading.color_type="MATERIAL"
                area.spaces.active.overlay.show_overlays=False
        bpy.ops.wm.save_as_mainfile(filepath=str(output),compress=True)
