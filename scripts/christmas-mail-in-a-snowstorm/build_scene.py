"""Build and animate Christmas Mail in a Snowstorm in Blender 5.2."""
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
DEFAULT=ROOT/"scenes/christmas-mail-in-a-snowstorm/christmas-mail-in-a-snowstorm-generated.blend"
HERO,END=25,132
MAILBOX_X=.96
SLOT_Z=1.57
SLOT_FACE=.108


def build_scene():
    rng=random.Random(82)
    scene=bpy.data.scenes.new("Christmas Mail in a Snowstorm")
    groups={}
    names=("Blowing snow","Mail post","Gnome on skis","The letter","Winter forest","Lights and camera")
    for name in names:
        groups[name]=bpy.data.collections.new(name)
        scene.collection.children.link(groups[name])
    snow_group,post,gnome,letter_group,trees,studio=names

    def material(name,color,rough=.5,metal=0,glow=0,texture=0):
        mat=bpy.data.materials.new(name)
        mat.diffuse_color=(*color,1)
        mat.use_nodes=True
        nodes=mat.node_tree.nodes
        shader=next(n for n in nodes if n.type=="BSDF_PRINCIPLED")
        for k,v in (("Base Color",(*color,1)),("Roughness",rough),("Metallic",metal),
                    ("Emission Color",(*color,1)),("Emission Strength",glow)):
            shader.inputs[k].default_value=v
        if texture:
            noise=nodes.new("ShaderNodeTexNoise")
            noise.inputs["Scale"].default_value=texture
            noise.inputs["Detail"].default_value=2.4
            bump=nodes.new("ShaderNodeBump")
            bump.inputs["Strength"].default_value=.20
            bump.inputs["Distance"].default_value=.016
            mat.node_tree.links.new(noise.outputs["Fac"],bump.inputs["Height"])
            mat.node_tree.links.new(bump.outputs["Normal"],shader.inputs["Normal"])
        return mat

    snow=material("Snow • violet blue powder",(.76,.855,.96),.73,texture=60)
    white=material("Snow • fresh crust",(.91,.95,.993),.64,texture=70)
    ice=material("Base • glacial blue",(.093,.245,.341),.38,.16,texture=23)
    base=material("Base • midnight enamel",(.020,.052,.085),.35,.31)
    ground=material("Stage • storm blue",(.023,.060,.094),.78)
    red=material("Mailbox • scarlet lacquer",(.58,.043,.046),.37,.26,texture=55)
    lip=material("Mailbox • red enamel trim",(.389,.031,.039),.39,.34)
    brass=material("Hardware • aged brass",(.58,.325,.103),.34,.72)
    wood=material("Post and skis • weathered ash",(.29,.137,.062),.58,texture=44)
    dark=material("Hardware • blue-black iron",(.029,.050,.067),.51,.48)
    paper=material("Letter • warm cream paper",(.90,.791,.57),.78)
    fold=material("Letter • folded paper seam",(.62,.481,.274),.78)
    wax=material("Letter • carmine wax seal",(.54,.059,.054),.38)
    amber=material("Lamp • pale amber glass",(1,.53,.144),.32,glow=5.4)
    coat=material("Gnome • warm petrol coat",(.052,.200,.222),.73,texture=96)
    hat=material("Gnome • ochre wool hat",(.64,.302,.072),.77,texture=115)
    scarf=material("Gnome • red knitted scarf",(.527,.077,.064),.80,texture=109)
    fur=material("Gnome • ash white beard",(.87,.787,.626),.80,texture=111)
    nose=material("Gnome • rosy nose",(.70,.353,.228),.56)
    boots=material("Gnome • dark leather",(.050,.034,.030),.67)
    pine=[material(f"Wind-bent spruce {i+1}",c,.77,texture=37) for i,c in enumerate(((.023,.093,.110),(.03,.125,.119),(.056,.156,.146)))]
    flake=material("Air • blowing snow",(.80,.90,1),.48,glow=.17)

    def obj(name,data,group,mat=None,parent=None):
        ob=bpy.data.objects.new(name,data)
        groups[group].objects.link(ob)
        ob.parent=parent
        if mat is not None:
            data.materials.append(mat)
        return ob

    def mesh(name,verts,faces,mat,group,parent=None):
        data=bpy.data.meshes.new(name)
        data.from_pydata(verts,[],faces)
        data.update()
        return obj(name,data,group,mat,parent)

    def soften(ob,r,segments=3):
        if r:
            mod=ob.modifiers.new("Softened edges","BEVEL")
            mod.width,mod.segments=r,segments
            ob.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
        return ob

    def box(name,loc,size,mat,group,r=.012,parent=None,rot=(0,0,0)):
        x,y,z=(d/2 for d in size)
        ob=mesh(name,[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)],
                [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat,group,parent)
        ob.location,ob.rotation_euler=loc,rot
        return soften(ob,r)

    def balls(name,parts,mat,group,parent=None,sides=16):
        bm=bmesh.new()
        for p,s in parts:
            transform=Matrix.Translation(Vector(p)) @ Matrix.Diagonal((*s,1))
            bmesh.ops.create_uvsphere(bm,u_segments=sides,v_segments=max(5,sides//2),radius=1,matrix=transform)
        data=bpy.data.meshes.new(name)
        bm.to_mesh(data)
        bm.free()
        for p in data.polygons:
            p.use_smooth=True
        return obj(name,data,group,mat,parent)

    def oval(name,loc,scale,mat,group,parent=None,rot=(0,0,0)):
        ob=balls(name,[((0,0,0),scale)],mat,group,parent,22)
        ob.location,ob.rotation_euler=loc,rot
        return ob

    def cord(name,points,r,mat,group,parent=None):
        c=bpy.data.curves.new(name,"CURVE")
        c.dimensions,c.bevel_depth,c.bevel_resolution="3D",r,3
        c.use_fill_caps=True
        line=c.splines.new("POLY")
        line.points.add(len(points)-1)
        line.points.foreach_set("co",[v for p in points for v in (*p,1)])
        return obj(name,c,group,mat,parent)

    def lathe(name,pos,profile,mat,group,sides=36,wobble=0,parent=None,scale=(1,1)):
        verts=[]
        for j,(r,z) in enumerate(profile):
            for i in range(sides):
                a=math.tau*i/sides
                rr=r*(1+wobble*(.62*math.sin(5*a+j*.33)+.25*math.cos(9*a-j*.39)))
                verts.append((rr*math.cos(a)*scale[0],rr*math.sin(a)*scale[1],z))
        faces=[(j*sides+i,j*sides+(i+1)%sides,(j+1)*sides+(i+1)%sides,(j+1)*sides+i)
               for j in range(len(profile)-1) for i in range(sides)]
        n=len(faces)
        faces.extend([tuple(reversed(range(sides))),tuple(range(len(verts)-sides,len(verts)))])
        ob=mesh(name,verts,faces,mat,group,parent)
        ob.location=pos
        for poly in ob.data.polygons:
            poly.use_smooth=poly.index<n
        return ob

    def key(ob,field,frame,value):
        setattr(ob,field,value)
        ob.keyframe_insert(data_path=field,frame=frame)

    def hill(x,y):
        swell=.13*math.exp(-((x-1.27)**2/1.7+(y-1.15)**2/.76))
        return .321+.027*math.sin(1.6*x+.23)*math.cos(1.9*y)+swell

    # The actual snow mesh contains shallow ski cuts that fill in from the rear.
    lathe("Diorama • enamel base",(0,0,0),[(.966,.051),(1,.069),(1.005,.119),(1,.156)],base,snow_group,96,scale=(3.57,2.43))
    lathe("Diorama • exposed ice edge",(0,0,0),[(.994,.145),(1.002,.177),(1,.207),(.988,.244)],ice,snow_group,96,scale=(3.57,2.43))
    nx,ny=160,116
    verts=[]
    pressures=[]
    for j in range(ny+1):
        u=-1+2*j/ny
        y=2.40*u
        span=3.54*math.sqrt(max(.00001,1-u*u))
        for i in range(nx+1):
            x=span*(-1+2*i/nx)
            center=-.55-.071*(x+.64)+.073*math.sin(2.4*x)
            near=min(abs(y-center-.146),abs(y-center+.143))
            taper=max(0,min(1,(x+3.38)*6,(-.39-x)*7.5))
            cut=taper*math.exp(-(near/.054)**2)
            verts.append((x,y,hill(x,y)-.039*cut))
            pressures.append(cut)
    faces=[]
    for j in range(ny):
        for i in range(nx):
            p=j*(nx+1)+i
            faces.append((p,p+1,p+nx+2,p+nx+1))
    terrain=mesh("Terrain • two ski tracks through snow",verts,faces,snow,snow_group)
    for p in terrain.data.polygons:
        p.use_smooth=True
    terrain.modifiers.new("Packed snow edge","SOLIDIFY").thickness=.14
    terrain.shape_key_add(name="Open ski tracks")
    drift=terrain.shape_key_add(name="Wind fills the ski grooves")
    for v,pressure in zip(drift.data,pressures):
        v.co.z+=.039*pressure*max(.56,min(1,(-v.co.x-.30)*.52))
    for f,a in ((1,0),(24,.02),(51,.39),(83,.88),(END,1)):
        key(drift,"value",f,a)
    attr=terrain.data.attributes.new("ski_pressure","FLOAT","POINT")
    attr.data.foreach_set("value",pressures)
    nodes=snow.node_tree.nodes
    attr_node=nodes.new("ShaderNodeAttribute")
    attr_node.attribute_name=attr.name
    mul=nodes.new("ShaderNodeMath")
    mul.operation="MULTIPLY"
    ramp=nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation="EASE"
    ramp.color_ramp.elements[0].color=(.76,.855,.96,1)
    ramp.color_ramp.elements[1].color=(.40,.59,.75,1)
    shader=next(n for n in nodes if n.type=="BSDF_PRINCIPLED")
    for a,b in ((attr_node.outputs["Fac"],mul.inputs[0]),(mul.outputs[0],ramp.inputs[0]),(ramp.outputs["Color"],shader.inputs["Base Color"])):
        snow.node_tree.links.new(a,b)
    for f,visible in ((1,1),(24,.98),(51,.66),(83,.28),(END,.09)):
        key(mul.inputs[1],"default_value",f,visible)

    # Scandinavian-style arched post box, with a dark slot under the flap.
    px,py=MAILBOX_X,.37
    z=hill(px,py)
    box("Mailbox • ash post",(px,py,z+.43),(.18,.192,.90),wood,post,.029,rot=(.012,-.021,-.015))
    box("Mailbox • iron post shoe",(px,py,z+.079),(.236,.242,.157),dark,post,.028)
    box("Mailbox • brass mounting plate",(px,py,1.191),(.44,.322,.079),brass,post,.025)
    outline=[(-.365,1.216),(.365,1.216),(.365,1.585)]
    outline.extend((.365*math.cos(a),1.585+.208*math.sin(a)) for a in (math.pi*i/13 for i in range(1,14)))
    n=len(outline)
    verts=[(px+x,y,z0) for y in (SLOT_FACE,.665) for x,z0 in outline]
    faces=[tuple(range(n)),tuple(reversed(range(n,2*n)))]
    faces.extend(((i+1)%n,i,i+n,(i+1)%n+n) for i in range(n))
    soften(mesh("Mailbox • arched red case",verts,faces,red,post),.028)
    box("Mailbox • shadowed slot",(px,SLOT_FACE-.017,SLOT_Z),(.486,.035,.067),dark,post,.014)
    box("Mailbox • enamel flap",(px,SLOT_FACE-.041,SLOT_Z+.054),(.504,.059,.057),lip,post,.015)
    box("Mailbox • delivery door",(px,SLOT_FACE-.021,1.358),(.539,.044,.239),lip,post,.023)
    box("Mailbox • golden keyhole",(px,SLOT_FACE-.048,1.292),(.068,.019,.046),brass,post,.013)
    label=bpy.data.curves.new("Mailbox lettering","FONT")
    label.body,label.size,label.align_x,label.align_y="MAIL",.104,"CENTER","CENTER"
    text=obj("Mailbox • lettering",label,post,paper)
    text.location,text.rotation_euler=(px,SLOT_FACE-.047,1.394),(math.pi/2,0,0)
    for s in (-1,1):
        oval("Mailbox • brass screw",(px+s*.296,SLOT_FACE-.015,1.417),(.024,.013,.024),brass,post)
    oval("Mailbox • snow on crown",(px,.391,1.795),(.331,.279,.065),white,post)
    cord("Mailbox • lantern mounting angle",[(px,py,1.112),(px+.20,py,1.116),(px+.284,py-.01,1.185)],.026,dark,post)
    lx,ly=px+.342,py-.029
    box("Post lantern • lower cap",(lx,ly,.943),(.218,.202,.067),dark,post,.018)
    box("Post lantern • honey glass",(lx,ly,1.065),(.145,.129,.198),amber,post,.015)
    for dx in (-.083,.083):
        for dy in (-.070,.070):
            box("Post lantern • cage",(lx+dx,ly+dy,1.063),(.021,.019,.212),dark,post,.004)
    box("Post lantern • snowy roof",(lx,ly,1.197),(.225,.199,.063),dark,post,.021)
    oval("Lantern • snow caught on roof",(lx,ly,1.233),(.106,.093,.025),white,post)

    # Both skis and the body share a movable root, while the mittens reach independently.
    skier=obj("Gnome • ski root",None,gnome)
    skier.empty_display_size=.08
    sy=-.40
    for s in (-1,1):
        y=s*.143
        profile=[(-.62,-.005),(-.50,-.017),(.30,-.016),(.47,.013),(.566,.062),(.615,.131),(.614,.159)]
        for dy in (-.045,.045):
            cord("Ski • curved ash edge",[(x,y+dy,z0) for x,z0 in profile],.022,wood,gnome,skier)
        box("Ski • runner top",(-.061,y,.006),(1.056,.091,.038),wood,gnome,.017,skier)
        box("Ski • strap",(-.088,y,.057),(.18,.122,.052),brass,gnome,.015,skier)
        box("Gnome • dark ski boot",(-.109,y,.106),(.224,.171,.141),boots,gnome,.041,skier)
        oval("Gnome • thick trouser leg",(-.081,y,.226),(.099,.102,.158),coat,gnome,skier)
    oval("Gnome • heavy wool coat",(0,-.02,.458),(.237,.210,.317),coat,gnome,skier)
    lathe("Gnome • leather belt",(0,-.02,0),[(.209,.359),(.229,.380),(.230,.424),(.221,.452)],boots,gnome,30,
          parent=skier,scale=(1,.82))
    box("Gnome • brass belt buckle",(0,-.214,.409),(.136,.052,.082),brass,gnome,.016,skier)
    oval("Gnome • red scarf collar",(0,-.027,.717),(.194,.159,.079),scarf,gnome,skier)
    oval("Gnome • peach cheeks",(0,-.06,.841),(.157,.136,.159),nose,gnome,skier)
    oval("Gnome • snowy beard",(0,-.166,.729),(.173,.118,.165),fur,gnome,skier)
    for i in range(5):
        a=math.pi*i/4
        oval("Gnome • beard tuft",(.112*math.cos(a),-.211,.721-.075*math.sin(a)),(.058,.068,.078),fur,gnome,skier)
    oval("Gnome • round nose",(0,-.247,.845),(.067,.058,.051),nose,gnome,skier)
    cap=lathe("Gnome • wind-bent yellow hat",(0,-.024,0),[(.165,.868),(.177,.901),(.164,.960),(.130,1.048),
          (.088,1.136),(.043,1.211),(.012,1.238)],hat,gnome,33,parent=skier,scale=(1,.92))
    for v in cap.data.vertices:
        t=max(0,(v.co.z-.900)/.338)
        v.co.x-=.173*t*t
        v.co.y+=.015*t
    oval("Gnome • wool pompom",(-.168,-.008,1.234),(.060,.056,.060),fur,gnome,skier)
    lathe("Gnome • rolled hat hem",(0,-.023,0),[(.166,.866),(.181,.879),(.180,.902),(.164,.912)],hat,gnome,33,
          parent=skier,scale=(1,.93))
    scarf_tail=obj("Gnome • scarf blown sideways",None,gnome,parent=skier)
    scarf_tail.location=(-.172,.017,.721)
    strip=box("Scarf • knitted loose end",(-.240,.007,.021),(.541,.054,.126),scarf,gnome,.024,scarf_tail)
    strip.rotation_euler.y=.138
    for i in range(7):
        y=.007+(i-3)*.006
        cord("Scarf • wind-blown fringe",[(-.499,y,.057),(-.554,y-.004,.072)],.0038,scarf,gnome,scarf_tail)
    for frame,angle in ((1,.08),(25,.16),(41,-.23),(59,-.34),(81,-.155),(109,.12),(END,.04)):
        key(scarf_tail,"rotation_euler",frame,(.036,-angle,.22*angle))

    letter=obj("Envelope • wind and delivery",None,letter_group)
    letter.empty_display_size=.044
    box("Letter • cream envelope",(0,0,0),(.254,.025,.163),paper,letter_group,.012,letter)
    lines=[
        [(-.121,-.015,.075),(0,-.017,-.029),(.121,-.015,.075)],
        [(-.122,-.016,-.072),(-.037,-.016,-.005)],
        [(.122,-.016,-.072),(.037,-.016,-.005)],
    ]
    for path in lines:
        cord("Letter • fold seam",path,.0035,fold,letter_group,letter)
    oval("Letter • red wax seal",(0,-.020,-.024),(.036,.011,.030),wax,letter_group,letter)
    oval("Letter • wax emboss",(0,-.027,-.021),(.013,.005,.013),brass,letter_group,letter)

    # Match the right mitten to the envelope at each grip and release.
    right_arm=oval("Gnome • right wool sleeve",(0,0,0),(.082,.082,.5),coat,gnome)
    right_hand=oval("Gnome • reaching mitten",(0,0,0),(.070,.062,.072),hat,gnome)
    left_arm=oval("Gnome • left wool sleeve",(0,0,0),(.081,.081,.5),coat,gnome)
    left_hand=oval("Gnome • balancing mitten",(0,0,0),(.066,.060,.068),hat,gnome)

    def arm(frame,shoulder,wrist,sleeve,glove):
        start,end=Vector(shoulder),Vector(wrist)
        direction=end-start
        key(sleeve,"location",frame,(start+end)/2)
        key(sleeve,"rotation_euler",frame,direction.to_track_quat("Z","Y").to_euler())
        key(sleeve,"scale",frame,(1,1,direction.length+.09))
        key(glove,"location",frame,end)

    # Frame, ski position, envelope position, envelope rotation, and reaching hand.
    poses=(
        (1,-.62,(-.23,-.63,1.218),(.05,.10,-.12),(-.34,-.61,1.175)),
        (25,-.59,(.014,-.60,1.376),(-.05,-.14,.12),(-.101,-.575,1.323)),
        (33,-.59,(-.29,-.61,1.591),(.23,.43,-.31),(-.13,-.58,1.43)),
        (42,-.63,(-.90,-.57,1.684),(-.55,1.03,.30),(-.60,-.59,1.56)),
        (52,-.64,(-.92,-.59,1.42),(-.20,.41,-.32),(-.82,-.61,1.375)),
        (65,-.51,(-.092,-.64,1.335),(.12,-.18,-.03),(-.212,-.62,1.30)),
        (82,-.20,(.478,-.44,1.465),(.40,-.20,.075),(.363,-.40,1.407)),
        (96,.065,(.881,-.115,SLOT_Z),(.50*math.pi,.035,.065),(.752,-.235,1.515)),
        (105,.08,(MAILBOX_X,SLOT_FACE+.17,SLOT_Z),(.50*math.pi,0,0),(.845,SLOT_FACE-.067,1.547)),
        (113,.08,(MAILBOX_X,SLOT_FACE+.22,SLOT_Z-.09),(.50*math.pi,0,0),(.702,SLOT_FACE-.11,1.423)),
        (END,.08,(MAILBOX_X,SLOT_FACE+.23,SLOT_Z-.12),(.50*math.pi,0,0),(.333,-.38,1.11)),
    )
    for f,x,e,r,wrist in poses:
        z=hill(x,sy)-.012
        key(skier,"location",f,(x,sy,z))
        key(letter,"location",f,e)
        key(letter,"rotation_euler",f,r)
        arm(f,(x+.177,sy-.055,z+.629),wrist,right_arm,right_hand)
        lift=.17 if 33<=f<=65 else 0
        arm(f,(x-.174,sy-.056,z+.631),(x-.245,sy-.234,z+.395+lift),left_arm,left_hand)

    # Sparse, wind-bent spruce trees frame the clearing.
    for j,(x,y,h,r) in enumerate(((-2.53,.97,2.58,.59),(-1.63,1.61,2.86,.54),(-2.97,.59,1.67,.38),
                                  (1.94,1.44,2.59,.57),(2.73,.93,1.96,.45),(2.91,.34,1.27,.32))):
        z=hill(x,y)-.026
        lathe("Spruce • dark trunk",(x,y,z),[(.079,0),(.073,.092),(.033,h*.68)],wood,trees,11)
        for tier,(a,b,w) in enumerate(((.12,.56,1),(.33,.72,.81),(.52,.88,.65),(.67,1,.46))):
            low,top=z+h*a,z+h*b
            span=top-low
            radius=r*w
            branch=lathe("Spruce • wind-bent branches",(x,y,0),
                [(.54*radius,low-.02),(radius,low),(.91*radius,low+.16*span),(.67*radius,low+.46*span),(.019,top)],
                pine[tier%3],trees,22,.19)
            blanket=lathe("Spruce • lee-side snow",(x,y,0),
                [(.86*radius,low+.105*span),(1.04*radius,low+.224*span),(.936*radius,low+.39*span),(.61*radius,low+.64*span),(.017,top+.05)],
                white,trees,22,.22)
            for ob in (branch,blanket):
                for v in ob.data.vertices:
                    v.co.x-=.208*((v.co.z-z)/h)**1.7
            branch.rotation_euler.z=blanket.rotation_euler.z=rng.uniform(0,math.tau)

    # Longer foreground streaks and finer distant flakes move sideways at different speeds.
    for band,(count,height,radius,stretch,pace) in enumerate(((102,2.92,.022,2.9,1.12),(105,2.40,.012,2.15,.68),(87,1.11,.012,3.4,.86))):
        specks=[]
        for _ in range(count):
            x,y=rng.uniform(-3.32,4.23),rng.uniform(-1.87,2.23)
            z=rng.uniform(.43,height)
            if abs(x)<.97 and y<-.6 and z<1.77:
                continue
            r=rng.uniform(radius*.45,radius*1.07)
            specks.append(((x,y,z),(r*stretch,r,r*.74)))
        air=balls(f"Wind • snow band {band+1}",specks,flake,snow_group,sides=8)
        for f,position in ((1,(.15*pace,0,0)),(24,(0,0,-.04)),(51,(-.48*pace,.07,-.11)),
                           (80,(-.91*pace,.12,-.19)),(END,(-1.39*pace,.19,-.31))):
            key(air,"location",f,position)

    spray=[]
    for i in range(40):
        x,y=rng.uniform(-3.16,3.10),rng.uniform(-1.89,1.9)
        if (x/3.45)**2+(y/2.25)**2<1 and (abs(x)>1.55 or y>.45):
            radius=rng.uniform(.054,.147)
            spray.append(((x,y,hill(x,y)+.010),(radius*1.55,radius,.40*radius)))
    balls("Snowbanks • sculpted by the wind",spray,white,snow_group,sides=11)

    box("Studio floor",(0,0,-.027),(160,160,.07),ground,studio,0)
    def light(name,pos,target,energy,color,size,kind="AREA"):
        data=bpy.data.lights.new(name,kind)
        data.energy,data.color=energy,color
        if kind=="AREA":
            data.shape,data.size="DISK",size
        else:
            data.shadow_soft_size=size
        ob=obj(name,data,studio)
        ob.location=pos
        ob.rotation_euler=(Vector(target)-ob.location).to_track_quat("-Z","Y").to_euler()

    light("Storm • cool dusk key",(-4.4,-4.7,6.1),(0,0,.91),790,(.51,.70,1),5.4)
    light("Storm • cold rear outline",(1.92,4.57,5.4),(0,0,1.0),1390,(.40,.63,1),4.8)
    light("Storm • low blue bounce",(3.48,-4.39,2.6),(0,0,.67),211,(.68,.83,1),3.7)
    light("Post lantern • amber pool",(lx-.081,ly-.19,1.088),(.36,-.51,.41),28,(1,.50,.15),.23,"POINT")
    light("Post lantern • light through snow",(lx-.18,ly-.06,1.26),(-.32,-.48,.83),34,(1,.57,.24),.27)
    world=bpy.data.worlds.new("Storm at blue hour")
    world.use_nodes=True
    bg=next(n for n in world.node_tree.nodes if n.type=="BACKGROUND")
    bg.inputs["Color"].default_value=(.16,.26,.45,1)
    bg.inputs["Strength"].default_value=.235
    scene.world=world

    camera_data=bpy.data.cameras.new("Postal route camera")
    camera_data.type="ORTHO"
    camera=obj("Postal route camera",camera_data,studio)
    camera.location=(3.08,-9.46,4.66)
    camera.rotation_euler=(Vector((0,.04,1.12))-camera.location).to_track_quat("-Z","Y").to_euler()
    for f,zoom in ((1,8.04),(23,7.91),(76,7.71),(END,7.63)):
        key(camera_data,"ortho_scale",f,zoom)
    scene.camera=camera
    configure_cycles(scene)
    scene.cycles.samples=48
    scene.render.resolution_x,scene.render.resolution_y=1200,900
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format="PNG"
    scene.render.fps,scene.render.fps_base=24,1
    scene.frame_start,scene.frame_end=1,END
    scene.view_settings.view_transform="AgX"
    for title,f in (("Stop at the mailbox",1),("The gust catches the letter",33),("Catch the letter",52),("Letter in the slot",105)):
        scene.timeline_markers.new(title,frame=f)
    scene.frame_set(HERO)
    return scene


if __name__=="__main__":
    output=Path(os.environ.get("CHRISTMAS_MAIL_OUTPUT",DEFAULT)).expanduser().resolve()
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
