"""Shared modeling and lighting tools for the orbital and desert flights."""
import bpy
import random
from pathlib import Path
from math import sin, cos, pi, radians, exp
from mathutils import Vector
from scene_tools import configure_cycles

def key(o,prop,f):
    o.keyframe_insert(data_path=prop,frame=f)

rng = random.Random(1979)
tau = 2*pi
parent = None
def group(name):
    global collection
    collection = bpy.data.collections.new(name)
    scene.collection.children.link(collection)

def obj(name, data):
    o = bpy.data.objects.new(name, data)
    collection.objects.link(o)
    o.parent = parent
    return o

def pos(x,y,z):
    return Vector((x,y,z))

def paint(name, rgb, metal=.38, glow=0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*rgb,1)
    m.use_nodes = True
    p = next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value = m.diffuse_color
    p.inputs['Metallic'].default_value = metal
    p.inputs['Roughness'].default_value = .39
    p.inputs['Emission Color'].default_value = m.diffuse_color
    p.inputs['Emission Strength'].default_value = glow
    return m


V = Vector
Z = V((0,0,1))
Y = V((0,1,0))
X = V((1,0,0))
pick = rng.choice
rand = rng.uniform

def solid(name,rows,m,bevel=0,cap=True):
    n = len(rows[0])
    verts = [pos(*v) for row in rows for v in row]
    faces = []
    for k in range(len(rows)-1):
        for i in range(n):
            a,b = k*n+i,k*n+(i+1)%n
            faces.append((a,b,b+n,a+n))
    if cap:
        faces.extend([tuple(reversed(range(n))),tuple(range(len(verts)-n,len(verts)))])
    d = bpy.data.meshes.new(name)
    d.from_pydata(verts,[],faces)
    d.materials.append(m)
    d.update()
    o = obj(name,d)
    if bevel:
        b = o.modifiers.new('Machined edge','BEVEL')
        b.width = bevel
        b.segments = 2
        b.harden_normals = True
    return o

def box(c,w,l,h,m,a=0,b=0,name='Fitting',slope=0):
    u = V((cos(a),sin(a),0))*w/2
    v = V((-sin(a),cos(a),slope))*l/2
    return solid(name,[[V(c)+z*Z+q for q in [-u-v,u-v,u+v,-u+v]] for z in [-h/2,h/2]],m,b)

def lathe(name,c,axis,profile,m,n=48,cap=True):
    d = V(axis).normalized()
    u = d.cross(X if abs(d.x)<.8 else Y).normalized()
    v = d.cross(u)
    return solid(name,[[V(c)+d*z+r*(u*cos(i*tau/n)+v*sin(i*tau/n)) for i in range(n)] for z,r in profile],m,cap=cap)

def rod(a,b,r,m,n=12,name='Conduit'):
    return lathe(name,a,V(b)-V(a),[(0,r),((V(b)-V(a)).length,r)],m,n)

def rim(c,d,r,w,h,m,name='Collar'):
    lathe(name,c,d,[(0,r),(h,r),(h,r-w),(0,r-w),(0,r)],m,64,False)

def radial(a,r,z=0):
    return V((sin(a)*r,-cos(a)*r,z))

def worn(name,rgb):
    m = paint(name,rgb,.27)
    nodes,links = m.node_tree.nodes,m.node_tree.links
    p = next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
    tex = nodes.new('ShaderNodeTexCoord')
    tex.location = (-1100,0)
    noise = nodes.new('ShaderNodeTexNoise')
    noise.location = (-880,0)
    noise.inputs['Scale'].default_value = 8
    noise.inputs['Detail'].default_value = 7
    noise.inputs['Roughness'].default_value = .7
    links.new(tex.outputs['Object'],noise.inputs['Vector'])
    ramp = nodes.new('ShaderNodeValToRGB')
    ramp.location = (-620,100)
    for el,t,k in zip(ramp.color_ramp.elements,[.26,.61],[.39,1.04]):
        el.position = t
        el.color = (*[v*k for v in rgb],1)
    links.new(noise.outputs[0],ramp.inputs[0])
    links.new(ramp.outputs[0],p.inputs['Base Color'])
    bump = nodes.new('ShaderNodeBump')
    bump.location = (-400,-290)
    bump.inputs['Strength'].default_value = .23
    bump.inputs['Distance'].default_value = .008
    links.new(noise.outputs[0],bump.inputs['Height'])
    links.new(bump.outputs[0],p.inputs['Normal'])
    return m

def attach(o=None):
    global parent
    parent = o

def pivot(name,c=(0,0,0)):
    o = obj(name,None)
    o.location = c
    return o

def ball(c,r,m,name='Sphere',n=64):
    o = lathe(name,c,Z,[(r*sin(a),r*cos(a)) for a in
        [pi*(j/n-.5) for j in range(1,n)]],m,n*2)
    for f in o.data.polygons:
        f.use_smooth=True
    return o

def beam(a,b,w,h,m,name='Truss'):
    a,b=V(a),V(b)
    d=b-a
    o=box((0,0,0),w,h,d.length,m,name=name)
    o.location=(a+b)/2
    o.rotation_euler=d.to_track_quat('Z','Y').to_euler()
    return o

def label(text,c,size,m,rot=(pi/2,0,0)):
    d=bpy.data.curves.new(text,'FONT')
    d.body=text
    d.align_x=d.align_y='CENTER'
    d.size=size
    d.materials.append(m)
    o=obj(text,d)
    o.location=c
    o.rotation_euler=rot
    return o

def aim(o,c,target):
    o.location=c
    o.rotation_euler=(V(target)-V(c)).to_track_quat('-Z','Y').to_euler()
    return o

def light(name,c,target,power,color,size,kind='AREA'):
    d=bpy.data.lights.new(name,kind)
    d.color=color
    d.energy=power
    if kind=='AREA':
        d.size=size
        d.shape='DISK'
    if kind=='SUN':
        d.angle=size
    if kind=='SPOT':
        d.spot_size=size
        d.spot_blend=.67
        d.shadow_soft_size=.13
    return aim(obj(name,d),c,target)

def camera(c,target,lens=48):
    cam=obj('Shot',bpy.data.cameras.new('Optics'))
    cam.data.lens=lens
    cam.data.clip_end=1500
    cam.data.clip_start=.035
    scene.camera=cam
    return aim(cam,c,target)

def ease(x):
    t=max(0,min(1,x))
    return t*t*(3-2*t)

def animate(fn):
    for frame in range(1,scene.frame_end+1):
        fn(frame,(frame-1)/(scene.frame_end-1))
    scene.frame_set(1)

def shader(m):
    return next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')

def stars(count=4500):
    group('Stars')
    vs,fs=[],[]
    for i in range(count):
        v=V((rand(-1,1),rand(-1,1),rand(-1,1))).normalized()*600
        a=v.cross(Z).normalized()
        b=v.normalized().cross(a)
        w=rand(.09,.36)*(1.8 if i%18==0 else 1)
        j=len(vs)
        vs.extend([v+w*d for d in [a,b,-a,-b]])
        fs.append((j,j+1,j+2,j+3))
    mesh=bpy.data.meshes.new('Star field')
    mesh.from_pydata(vs,[],fs)
    mesh.materials.append(paint('Starlight',(.54,.72,1),0,3))
    obj('Star field',mesh)

def vapor(c,scale,color,density,name):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    tree=m.node_tree
    tree.nodes.clear()
    def add(kind,x,y):
        n=tree.nodes.new(kind)
        n.location=(x,y)
        return n
    def op(kind,a,b,x,y):
        n=add('ShaderNodeMath',x,y)
        n.operation=kind
        for i,v in enumerate([a,b]):
            if isinstance(v,(int,float)):
                n.inputs[i].default_value=v
            else:
                tree.links.new(v,n.inputs[i])
        return n.outputs[0]
    coord=add('ShaderNodeTexCoord',-1100,0)
    noise=add('ShaderNodeTexNoise',-860,380)
    noise.noise_dimensions='4D'
    noise.inputs['Scale'].default_value=4.4
    noise.inputs['Detail'].default_value=4
    for f,w in [(1,.1),(scene.frame_end,1.95)]:
        noise.inputs['W'].default_value=w
        noise.inputs['W'].keyframe_insert('default_value',frame=f)
    tree.links.new(coord.outputs['Generated'],noise.inputs[0])
    dist=add('ShaderNodeVectorMath',-850,-90)
    dist.operation='DISTANCE'
    dist.inputs[1].default_value=(.5,.5,.5)
    tree.links.new(coord.outputs['Generated'],dist.inputs[0])
    fall=op('MAXIMUM',op('SUBTRACT',.49,dist.outputs['Value'],-610,-50),0,-400,-50)
    n=op('MAXIMUM',op('SUBTRACT',noise.outputs[0],.38,-610,320),0,-400,320)
    strength=op('MULTIPLY',op('MULTIPLY',fall,n,-200,140),density,0,150)
    vol=add('ShaderNodeVolumePrincipled',210,150)
    vol.inputs['Color'].default_value=(*color,1)
    tree.links.new(strength,vol.inputs['Density'])
    tree.links.new(vol.outputs[0],add('ShaderNodeOutputMaterial',540,0).inputs['Volume'])
    o=box((0,0,0),2,2,2,m,name=name)
    o.location=c
    o.scale=scale
    o.display_type='WIRE'
    return o

def save(actor):
    scene['actor']=actor.name
    scene.frame_set(1)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                v=area.spaces.active
                v.overlay.show_overlays=False
                v.shading.color_type='MATERIAL'
                v.region_3d.view_perspective='CAMERA'
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)

def start(file,title,seconds,world=(.001,.002,.006)):
    global scene,out
    folder=Path(file).resolve().parent
    out=folder.parents[1]/'scenes'/folder.name/(folder.name+'-generated.blend')
    if out.exists():
        raise FileExistsError(out)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.name=title
    scene['seconds']=seconds
    scene.frame_end=seconds*24
    scene.render.fps=24
    configure_cycles(scene)
    scene.cycles.samples=32
    scene.cycles.max_bounces=2
    scene.cycles.volume_bounces=0
    scene.render.use_persistent_data=True
    scene.render.resolution_x,scene.render.resolution_y=1920,1080
    scene.render.resolution_percentage=100
    scene.world=bpy.data.worlds.new('Ambient')
    scene.world.use_nodes=True
    next(n for n in scene.world.node_tree.nodes if n.type=='BACKGROUND').inputs[0].default_value=(*world,1)
    return scene
O = V((0,0,0))

def planet(name,c,r,colors,glow):
    """Layered rock or ice with a thin luminous limb."""
    m=paint(name,colors[0],.08)
    tree=m.node_tree
    def node(kind,x,y):
        n=tree.nodes.new(kind)
        n.location=(x,y)
        return n
    link=tree.links.new
    p=shader(m)
    p.location=(180,280)
    next(n for n in tree.nodes if n.type=='OUTPUT_MATERIAL').location=(490,280)
    coords=node('ShaderNodeTexCoord',-1100,200)
    noise=node('ShaderNodeTexNoise',-830,170)
    noise.inputs['Scale'].default_value=8.8
    noise.inputs['Detail'].default_value=9
    noise.inputs['Roughness'].default_value=.69
    noise.inputs['Distortion'].default_value=.36
    link(coords.outputs['Generated'],noise.inputs[0])
    ramp=node('ShaderNodeValToRGB',-510,270)
    link(noise.outputs[0],ramp.inputs[0])
    for e,t,rgb in zip(ramp.color_ramp.elements,[.38,.61],colors):
        e.position=t
        e.color=(*rgb,1)
    link(ramp.outputs[0],p.inputs['Base Color'])
    bump=node('ShaderNodeBump',-295,-90)
    bump.inputs['Strength'].default_value=.42
    bump.inputs['Distance'].default_value=r*.011
    link(noise.outputs[0],bump.inputs['Height'])
    link(bump.outputs[0],p.inputs['Normal'])
    fresnel=node('ShaderNodeLayerWeight',-810,-370)
    power=node('ShaderNodeMath',-532,-400)
    power.operation='POWER'
    power.inputs[1].default_value=8
    link(fresnel.outputs['Facing'],power.inputs[0])
    link(power.outputs[0],p.inputs['Emission Strength'])
    p.inputs['Emission Color'].default_value=(*glow,1)
    return ball(c,r,m,name,160)

