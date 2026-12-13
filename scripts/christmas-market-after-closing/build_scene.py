"""Build and animate The Christmas Market After Closing in Blender 5.2."""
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

ROOT=Path(__file__).resolve().parents[2]
DEFAULT=ROOT/"scenes/christmas-market-after-closing/christmas-market-after-closing-generated.blend"
HERO=32
END=120
MITTEN=(.23,.42)


def build_scene():
    rng=random.Random(37)
    scene=bpy.data.scenes.new("The Christmas Market After Closing")
    groups={}
    for title in ("Snowy street","Closed stalls","Christmas lights","Mitten","Forest backdrop","Camera and lighting"):
        groups[title]=bpy.data.collections.new(title)
        scene.collection.children.link(groups[title])
    street,stalls,lights,glove,woods,studio=groups

    def mat(name,color,rough=.52,metal=0,emission=0,texture=0):
        m=bpy.data.materials.new(name)
        m.diffuse_color=(*color,1)
        m.use_nodes=True
        n=m.node_tree.nodes
        p=next(n for n in n if n.type=="BSDF_PRINCIPLED")
        for k,v in (("Base Color",(*color,1)),("Roughness",rough),("Metallic",metal),
                    ("Emission Color",(*color,1)),("Emission Strength",emission)):
            p.inputs[k].default_value=v
        if texture:
            noise=n.new("ShaderNodeTexNoise")
            noise.inputs["Scale"].default_value=texture
            noise.inputs["Detail"].default_value=2.7
            bump=n.new("ShaderNodeBump")
            bump.inputs["Strength"].default_value=.20
            bump.inputs["Distance"].default_value=.016
            m.node_tree.links.new(noise.outputs["Fac"],bump.inputs["Height"])
            m.node_tree.links.new(bump.outputs["Normal"],p.inputs["Normal"])
        return m

    snow=mat("Snow • evening powder",(.76,.855,.960),.73,texture=52)
    white=mat("Snow • roof dusting",(.91,.95,.995),.65,texture=61)
    wood=[mat(f"Stall plank • brown {i+1}",(.185+.024*i,.084+.010*i,.041+.008*i),.57,texture=29) for i in range(5)]
    dark=mat("Stall • dark stained timber",(.080,.037,.025),.64,texture=33)
    trim=mat("Stall • pale varnished oak",(.49,.235,.091),.53,texture=32)
    evergreen=mat("Trim • deep Christmas green",(.045,.121,.096),.54)
    slate=mat("Roof • muted slate blue",(.033,.073,.108),.65,texture=42)
    gold=mat("Hooks and trim • warm brass",(.60,.36,.122),.32,.68)
    ink=mat("Lantern • graphite",(.037,.047,.055),.49,.40)
    paper=mat("Sign • warm ivory paint",(.91,.740,.459),.51)
    amber=mat("Festoon • honey amber",(1,.54,.127),.36,emission=5.4)
    pale=mat("Festoon • warm ivory",(1,.779,.428),.40,emission=4.15)
    ruby=mat("Festoon • muted ruby",(1,.196,.113),.42,emission=3.25)
    red=mat("Mitten • red knitted wool",(.58,.040,.037),.81,texture=129)
    cuff=mat("Mitten • carmine cuff",(.32,.026,.037),.82,texture=131)
    yarn=mat("Mitten • red stitching",(.702,.080,.064),.78,texture=124)
    frost=mat("Icicles • blue glass",(.39,.65,.80),.26,.13)
    spruce=[mat(f"Forest • spruce {i}",c,.76) for i,c in enumerate(((.022,.085,.090),(.030,.121,.119),(.047,.154,.139)))]

    def obj(name,data,group,mat=None,parent=None):
        o=bpy.data.objects.new(name,data)
        groups[group].objects.link(o)
        o.parent=parent
        if mat is not None:
            data.materials.append(mat)
        return o

    def mesh(name,v,f,mat,group,parent=None):
        data=bpy.data.meshes.new(name)
        data.from_pydata(v,[],f)
        data.update()
        return obj(name,data,group,mat,parent)

    def box(name,xyz,size,mat,group,r=.012,parent=None,rot=(0,0,0)):
        x,y,z=(d/2 for d in size)
        o=mesh(name,[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)],
               [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat,group,parent)
        o.location,o.rotation_euler=xyz,rot
        if r:
            b=o.modifiers.new("Soft edges","BEVEL")
            b.width,b.segments=r,3
            o.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
        return o

    def spheres(name,parts,mat,group,parent=None,sides=16):
        bm=bmesh.new()
        for pos,scale in parts:
            matrix=Matrix.Translation(Vector(pos)) @ Matrix.Diagonal((*scale,1))
            bmesh.ops.create_uvsphere(bm,u_segments=sides,v_segments=max(5,sides//2),radius=1,matrix=matrix)
        data=bpy.data.meshes.new(name)
        bm.to_mesh(data)
        bm.free()
        for p in data.polygons:
            p.use_smooth=True
        return obj(name,data,group,mat,parent)

    def oval(name,pos,scale,mat,group,parent=None,rot=(0,0,0)):
        o=spheres(name,[((0,0,0),scale)],mat,group,parent,24)
        o.location,o.rotation_euler=pos,rot
        return o

    def tube(name,points,radius,mat,group,parent=None):
        c=bpy.data.curves.new(name,"CURVE")
        c.dimensions,c.bevel_depth,c.bevel_resolution="3D",radius,3
        c.use_fill_caps=True
        spline=c.splines.new("POLY")
        spline.points.add(len(points)-1)
        spline.points.foreach_set("co",[v for p in points for v in (*p,1)])
        return obj(name,c,group,mat,parent)

    def lathe(name,center,profile,mat,group,sides=28,rough=0,parent=None):
        verts=[]
        for j,(r,z) in enumerate(profile):
            for i in range(sides):
                a=i*math.tau/sides
                rr=r*(1+rough*(.6*math.sin(5*a+j*.41)+.29*math.cos(9*a)))
                verts.append((rr*math.cos(a),rr*math.sin(a),z))
        faces=[(j*sides+i,j*sides+(i+1)%sides,(j+1)*sides+(i+1)%sides,(j+1)*sides+i)
               for j in range(len(profile)-1) for i in range(sides)]
        count=len(faces)
        faces.extend([tuple(reversed(range(sides))),tuple(range(len(verts)-sides,len(verts)))])
        ob=mesh(name,verts,faces,mat,group,parent)
        ob.location=center
        for p in ob.data.polygons:
            p.use_smooth=p.index<count
        return ob

    def pointlight(name,pos,color,power,size,group=studio):
        data=bpy.data.lights.new(name,"POINT")
        data.energy,data.color,data.shadow_soft_size=power,color,size
        obj(name,data,group).location=pos

    # A single staggered boot trail is carved into the snow mesh.
    footsteps=[]
    for i in range(18):
        y=-4.56+i*.267
        x=.07+.198*math.sin(i*.25)+(.117 if i%2==0 else -.117)
        footsteps.append((x,y,.32 if i%2 else -.25))

    def snow_level(x,y):
        side=max(abs(x)-.77,0)
        return .139+.029*math.sin(1.65*x+.9)*math.cos(1.81*y)+.093*min(1,side**1.25)

    def footprint_strength(x,y):
        strongest=0.0
        for px,py,angle in footsteps:
            if abs(y-py)>.207 or abs(x-px)>.158:
                continue
            dx,dy=x-px,y-py
            u=math.cos(angle)*dx+math.sin(angle)*dy
            v=-math.sin(angle)*dx+math.cos(angle)*dy
            toe=(u/.081)**2+((v-.041)/.092)**2
            heel=(u/.062)**2+((v+.067)/.068)**2
            strongest=max(strongest,max(0,1-min(toe,heel))**.48)
        return strongest

    width,depth=8.5,15.6
    cols,rows=264,464
    verts=[]
    strengths=[]
    for i in range(rows+1):
        y=-6.1+depth*i/rows
        for j in range(cols+1):
            x=-width/2+width*j/cols
            pressure=footprint_strength(x,y)
            verts.append((x,y,snow_level(x,y)-.035*pressure))
            strengths.append(pressure)
    faces=[]
    for i in range(rows):
        for j in range(cols):
            q=i*(cols+1)+j
            faces.append((q,q+1,q+cols+2,q+cols+1))
    ground=mesh("Street • sculpted boot impressions",verts,faces,snow,street)

    # Interpolate the compressed blue snow across each impression.
    pressure=ground.data.attributes.new("footprint_pressure","FLOAT","POINT")
    pressure.data.foreach_set("value",strengths)
    nodes=snow.node_tree.nodes
    attribute=nodes.new("ShaderNodeAttribute")
    attribute.attribute_name=pressure.name
    ramp=nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation="EASE"
    ramp.color_ramp.elements[0].position=.10
    ramp.color_ramp.elements[0].color=(.76,.855,.960,1)
    ramp.color_ramp.elements[1].color=(.46,.60,.75,1)
    shader=next(n for n in nodes if n.type=="BSDF_PRINCIPLED")
    snow.node_tree.links.new(attribute.outputs["Fac"],ramp.inputs[0])
    snow.node_tree.links.new(ramp.outputs["Color"],shader.inputs["Base Color"])
    for p in ground.data.polygons:
        p.use_smooth=True

    def booth(title,loc,side,accent):
        rig=obj(title,None,stalls)
        rig.location=(loc[0],loc[1],snow_level(*loc))
        rig.rotation_euler.z=side*math.pi/2
        rig.empty_display_size=.13
        def plank(name,p,s,m,r=.013,rot=(0,0,0)):
            return box(name,p,s,m,stalls,r,rig,rot)
        plank("Stall • low deck",(0,0,.096),(1.90,1.18,.18),dark,.030)
        for i in range(11):
            z=.224+i*.138
            plank("Stall • rear cladding",(0,.512,z),(1.78,.106,.137),rng.choice(wood))
            for dx in (-.872,.872):
                plank("Stall • side cladding",(dx,0,z),(.106,1.08,.137),rng.choice(wood))
            if i<4:
                plank("Stall • below shutter",(0,-.526,z),(1.77,.105,.136),rng.choice(wood))
        for dx in (-.866,.866):
            for dy in (-.506,.511):
                plank("Stall • cedar post",(dx,dy,.948),(.136,.132,1.750),trim,.018)
        plank("Shutter • glowing seam behind boards",(0,-.553,1.098),(1.536,.035,.769),amber,.007)
        for d in (-1,1):
            y=-.589
            for k in range(8):
                x=d*(.056+.095*k)
                plank("Shutter • closed timber board",(x,y,1.101),(.093,.062,.753),rng.choice(wood),.009)
            for z in (.77,1.426):
                plank("Shutter • painted edge",(d*.401,y-.04,z),(.764,.032,.062),accent,.008)
            x=d*.071
            tube("Shutter • iron pull",[(x,y-.053,1.026),(x,y-.087,1.041),(x,y-.088,1.15),(x,y-.051,1.163)],.011,ink,stalls,rig)
        plank("Stall • snow-dusted counter",(0,-.632,.707),(1.72,.287,.101),trim,.024)
        plank("Stall • frost at counter edge",(0,-.713,.765),(1.65,.112,.021),white,.009)
        plank("Stall • dark gable",(0,0,1.655),(1.93,1.15,.22),dark,.022)
        roof_half=1.05
        pitch=math.radians(22)
        rise=roof_half*math.tan(pitch)
        for sign in (-1,1):
            r=(roof_half/math.cos(pitch),1.46,.093)
            plank("Stall • pitched slate roof",(sign*roof_half/2,0,1.842+rise/2),r,slate,.023,(0,sign*pitch,0))
            plank("Roof • thick snow",(sign*roof_half/2,0,1.924+rise/2),(r[0]+.028,1.483,.097),white,.042,(0,sign*pitch,0))
            for dx in (.575,.677,.845):
                h=rng.uniform(.065,.139)
                lathe("Roof • icicle",(sign*dx,-.714,1.91+rise-dx*math.tan(pitch)-.06),
                      [(.002,-h),(.012,-.02),(.016,.023)],frost,stalls,9,parent=rig)
        plank("Stall • lettered fascia",(0,-.700,1.713),(1.17,.064,.183),accent,.019)
        text=bpy.data.curves.new(title,"FONT")
        text.body,text.size,text.align_x,text.align_y=title,.112,"CENTER","CENTER"
        ob=obj(title+" • lettering",text,stalls,paper,rig)
        ob.location,ob.rotation_euler=(0,-.735,1.721),(math.pi/2,0,0)
        for sign in (-1,1):
            x=sign*.795
            plank("Stall lantern • top cap",(x,-.651,1.581),(.138,.128,.047),ink,.013)
            plank("Stall lantern • warm glass",(x,-.653,1.488),(.095,.091,.146),pale,.017)
            plank("Stall lantern • lantern base",(x,-.653,1.401),(.131,.117,.047),ink,.012)
            for a in (-.052,.052):
                plank("Stall lantern • cage bar",(x+a,-.707,1.487),(.010,.013,.153),ink,.003)

    booth("COCOA",(-1.69,-.50),1,evergreen)
    booth("CANDLES",(1.72,.17),-1,evergreen)
    booth("BAKERY",(-1.69,2.33),1,dark)
    booth("GIFTS",(1.71,3.13),-1,evergreen)

    def festoon(y,left,right,base,dip):
        points=[]
        for i in range(61):
            t=i/60
            points.append((left+(right-left)*t,y+.07*math.sin(math.pi*t),base-dip*math.sin(math.pi*t)))
        tube("Festoon • wire",points,.010,ink,lights)
        for i in range(13):
            p=Vector(points[4+i*4])
            oval("Festoon • dark socket",p+Vector((0,0,-.022)),(.024,.023,.028),ink,lights)
            oval("Festoon • hanging bulb",p+Vector((0,0,-.059)),(.030,.028,.042),(amber,pale,amber,ruby)[i%4],lights)
        for i in (3,8):
            p=points[4+i*4]
            pointlight("Festoon • reflected warm light",(p[0],p[1]-.023,p[2]-.13),(1,.53,.185),10,.26)

    for y in (-.26,1.80,3.78):
        for x in (-1.36,1.36):
            tube("Festoon • timber post",[(x,y,snow_level(x,y)),(x,y,2.70)],.053,dark,lights)
            oval("Festoon • post cap",(x,y,2.707),(.071,.071,.031),white,lights)
        festoon(y,-1.37,1.37,2.70,.265)

    # A single dropped mitten. The thumb and yarn ribs are separate geometry.
    mx,my=MITTEN
    mitten_z=snow_level(mx,my)
    mitten=obj("Red mitten • placement",None,glove)
    mitten.location,mitten.rotation_euler.z=(mx,my,mitten_z+.016),-.47
    mitten.empty_display_size=.055
    oval("Mitten • rounded palm",(0,.045,.064),(.140,.220,.067),red,glove,mitten)
    oval("Mitten • thumb",(-.135,-.014,.059),(.062,.116,.054),red,glove,mitten,(0,-.26,-.76))
    oval("Mitten • folded cuff",(0,-.168,.068),(.136,.076,.065),cuff,glove,mitten)
    for i in range(11):
        x=-.102+i*.0204
        height=.068+.062*math.sqrt(max(0,1-(x/.136)**2))
        tube("Mitten • cuff rib",[(x,-.219,height-.011),(x,-.179,height+.003),(x,-.132,height-.012)],.0047,yarn,glove,mitten)
    for row in range(8):
        for i in range(7):
            x=-.094+i*.031+.006*(row%2)
            y=-.077+.035*row
            mask=1-(x/.141)**2-((y-.045)/.221)**2
            if mask>.09:
                h=.064+.067*math.sqrt(mask)
                tube("Mitten • knit stitch",[(x-.005,y-.008,h),(x,y+.006,h+.004),(x+.006,y-.008,h)],.0029,yarn,glove,mitten)
    flecks=[]
    for _ in range(23):
        x,y=rng.uniform(-.116,.11),rng.uniform(-.143,.225)
        inside=1-(x/.14)**2-((y-.045)/.220)**2
        if inside>.08:
            r=rng.uniform(.004,.011)
            flecks.append(((x,y,.064+.067*math.sqrt(inside)),(r,r,r*.66)))
    spheres("Mitten • a dusting of snow",flecks,white,glove,mitten,sides=8)
    mound=[]
    for i in range(41):
        x,y=rng.uniform(-3.6,3.6),rng.uniform(-3.9,6.7)
        if abs(x)<1.03:
            continue
        r=rng.uniform(.075,.246)
        mound.append(((x,y,snow_level(x,y)+.007),(r*1.49,r,r*.44)))
    spheres("Street • small snowbanks",mound,white,street,sides=12)

    # Dark evergreens and a few warm windows at the far end of the lane.
    for x,y,h,r in ((-2.85,1.2,3.39,.65),(2.95,1.51,3.78,.71),(-2.67,4.67,4.23,.69),(2.75,4.98,4.12,.70),
                    (-1.59,6.29,4.26,.69),(-.79,7.17,3.55,.59),(.43,7.40,5.25,.86),(2.06,6.58,4.93,.77),
                    (3.34,6.19,3.17,.56)):
        z=snow_level(x,y)
        tube("Forest • upright trunk",[(x,y,z),(x,y,z+h*.67)],.084,dark,woods)
        for tier,(a,b,size) in enumerate(((.13,.54,1),(.31,.71,.79),(.52,.86,.64),(.70,1,.44))):
            lo,hi=z+h*a,z+h*b
            span=hi-lo
            radius=r*size
            tree=lathe("Forest • dark spruce tier",(x,y,0),[(.61*radius,lo-.029),(radius,lo),(.83*radius,lo+.20*span),(.57*radius,lo+.48*span),(.023,hi)],spruce[tier%3],woods,19,.19)
            snowcap=lathe("Forest • snow on branches",(x,y,0),[(.75*radius,lo+.105*span),(.92*radius,lo+.244*span),(.77*radius,lo+.421*span),(.45*radius,lo+.70*span),(.011,hi+.043)],snow,woods,19,.19)
            tree.rotation_euler.z=snowcap.rotation_euler.z=rng.uniform(0,math.tau)
    for x,y in ((-1.13,5.25),(1.12,5.42)):
        z=snow_level(x,y)
        tube("Distant lamp • standing post",[(x,y,z),(x,y,1.75)],.043,ink,woods)
        oval("Distant lamp • amber glow",(x,y,1.771),(.099,.091,.127),amber,woods)
        lathe("Distant lamp • hood",(x,y,1.885),[(.137,0),(.097,.077),(.035,.096)],ink,woods,24)
        pointlight("Distant lamp • small glow",(x,y-.11,1.75),(1,.55,.22),14,.18,woods)

    snowfall=[]
    for i in range(160):
        x,y,z=rng.uniform(-3.58,3.58),rng.uniform(-4.95,6.9),rng.uniform(.31,4.3)
        r=rng.uniform(.008,.022)
        snowfall.append(((x,y,z),(r,r,r*1.24)))
    flurry=spheres("Quiet snowfall",snowfall,white,street,sides=8)

    def key(ob,attr,f,value):
        setattr(ob,attr,value)
        ob.keyframe_insert(data_path=attr,frame=f)

    key(flurry,"location",1,(-.14,0,.24))
    key(flurry,"location",END,(.24,-.04,-.27))

    def area(name,pos,target,power,color,size):
        data=bpy.data.lights.new(name,"AREA")
        data.energy,data.color,data.shape,data.size=power,color,"DISK",size
        ob=obj(name,data,studio)
        ob.location=pos
        ob.rotation_euler=(Vector(target)-ob.location).to_track_quat("-Z","Y").to_euler()

    area("Night • blue overhead",(-3.4,-2.4,6.0),(0,1,.18),645,(.49,.69,1),5.3)
    area("Night • cool rear outline",(1.8,6.7,5.6),(0,1.3,.5),1100,(.38,.58,1),5.9)
    area("Cocoa stall • amber spill",(-1.002,-.33,1.56),(.04,.11,.21),85,(1,.62,.25),.86)
    area("Candle stall • warm spill",(1.13,.36,1.42),(.15,.39,.19),72,(1,.50,.17),.70)
    area("Warm light across the mitten",(-.80,.29,.89),(mx,my,mitten_z),34,(1,.60,.30),.58)
    area("Bakery • amber spill",(-1.015,2.50,1.59),(.10,2.55,.23),83,(1,.57,.25),.78)

    world=bpy.data.worlds.new("Dark Christmas blue")
    world.use_nodes=True
    bg=next(n for n in world.node_tree.nodes if n.type=="BACKGROUND")
    bg.inputs["Color"].default_value=(.122,.205,.363,1)
    bg.inputs["Strength"].default_value=.249
    scene.world=world
    camera_data=bpy.data.cameras.new("Footprint trail camera")
    camera_data.lens=34
    camera_data.dof.use_dof=True
    camera_data.dof.aperture_fstop=4.0
    camera=obj("Footprint trail camera",camera_data,studio)
    scene.camera=camera
    for f,pos,target,lens in (
        (1,(-.46,-5.54,2.16),(.02,1.04,1.09),34),
        (32,(-.22,-4.60,1.82),(.16,.70,.83),34),
        (75,(-.10,-2.67,1.17),(.23,.48,.44),35),
        (103,(.015,-1.56,.82),(mx,my+.030,mitten_z+.083),39),
        (END,(.015,-1.56,.82),(mx,my+.030,mitten_z+.083),39),
    ):
        key(camera,"location",f,pos)
        direction=Vector(target)-Vector(pos)
        key(camera,"rotation_euler",f,direction.to_track_quat("-Z","Y").to_euler())
        key(camera_data,"lens",f,lens)
        focus_z=mitten_z+.086
        distance=(Vector((mx,my,focus_z))-Vector(pos)).dot(direction.normalized())
        key(camera_data.dof,"focus_distance",f,distance)
    for title,f in (("The market is closed",1),("Follow the footprints",32),("The last traces",75),("The red mitten",103)):
        scene.timeline_markers.new(title,frame=f)

    configure_cycles(scene)
    scene.cycles.samples=52
    scene.render.resolution_x,scene.render.resolution_y=1200,960
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format="PNG"
    scene.render.fps,scene.render.fps_base=24,1
    scene.frame_start,scene.frame_end=1,END
    scene.view_settings.view_transform="AgX"
    scene.frame_set(HERO)
    return scene


if __name__=="__main__":
    output=Path(os.environ.get("CHRISTMAS_MARKET_OUTPUT",DEFAULT)).expanduser().resolve()
    if output.suffix.lower()!=".blend" or output.exists():
        raise ValueError(f"Choose a new .blend output path: {output}")
    output.parent.mkdir(parents=True,exist_ok=True)
    scene=build_scene()
    window=bpy.context.window
    window.scene=scene
    for area in window.screen.areas:
        if area.type=="VIEW_3D":
            space=area.spaces.active
            space.region_3d.view_perspective="CAMERA"
            space.shading.color_type="MATERIAL"
            space.overlay.show_overlays=False
    scene.render.filepath="//"+output.with_suffix(".png").name
    bpy.ops.wm.save_as_mainfile(filepath=str(output),compress=True)
