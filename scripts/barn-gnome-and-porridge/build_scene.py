"""Build the barn-door diorama and animate the cat approaching the porridge."""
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
DEFAULT=ROOT/"scenes/barn-gnome-and-porridge/barn-gnome-and-porridge-generated.blend"
HERO=42
END=144


def build_scene():
    rng=random.Random(93)
    scene=bpy.data.scenes.new("The Barn Gnome and the Bowl of Porridge")
    groups={}
    for name in ("Barn and steps","Snow and paw prints","Barn gnome","Porridge","Cat","Lights and camera"):
        groups[name]=bpy.data.collections.new(name)
        scene.collection.children.link(groups[name])
    barn,snow_group,gnome,porridge,cat_group,studio=groups

    def mat(name,color,rough=.56,metal=0,glow=0,texture=0):
        m=bpy.data.materials.new(name)
        m.diffuse_color=(*color,1)
        m.use_nodes=True
        n=m.node_tree.nodes
        p=next(node for node in n if node.type=="BSDF_PRINCIPLED")
        for k,v in (("Base Color",(*color,1)),("Roughness",rough),("Metallic",metal),
                    ("Emission Color",(*color,1)),("Emission Strength",glow)):
            p.inputs[k].default_value=v
        if texture:
            coords=n.new("ShaderNodeTexCoord")
            noise=n.new("ShaderNodeTexNoise")
            noise.inputs["Scale"].default_value=texture
            noise.inputs["Detail"].default_value=2.7
            bump=n.new("ShaderNodeBump")
            bump.inputs["Strength"].default_value=.24
            bump.inputs["Distance"].default_value=.020
            m.node_tree.links.new(coords.outputs["Object"],noise.inputs["Vector"])
            m.node_tree.links.new(noise.outputs["Fac"],bump.inputs["Height"])
            m.node_tree.links.new(bump.outputs["Normal"],p.inputs["Normal"])
        return m

    powder=mat("Snow • blue powder",(.77,.87,.97),.75,texture=55)
    white=mat("Snow • dusted top",(.92,.96,1),.69,texture=66)
    wood=[mat("Barn • weathered red plank "+str(i),(.191+i*.034,.050+i*.006,.036+i*.005),.66,texture=35) for i in range(5)]
    walnut=mat("Wood • dark oiled pine",(.118,.055,.030),.62,texture=35)
    warm_wood=mat("Wood • warm pine",(.356,.161,.070),.60,texture=39)
    hay=mat("Barn • straw",(.51,.305,.087),.84,texture=92)
    iron=mat("Hinges and lamp • dark iron",(.039,.043,.048),.57,.38)
    brass=mat("Buckles • brushed brass",(.61,.354,.110),.34,.64)
    on=mat("Barn lantern • amber glass",(1,.51,.13),.35,glow=5.7)
    wool=mat("Gnome • red wool hat",(.583,.048,.043),.78,texture=107)
    gnome_coat=mat("Gnome • forest-green wool",(.079,.197,.159),.77,texture=95)
    cuffs=mat("Gnome • brown knit",(.243,.115,.067),.82,texture=96)
    fur=mat("Gnome • warm white beard",(.875,.785,.628),.81,texture=102)
    skin=mat("Gnome • rosy cheeks",(.655,.289,.182),.63)
    boot=mat("Leather • dark umber",(.060,.035,.028),.64)
    stoneware=mat("Bowl • green glazed stoneware",(.053,.279,.252),.31)
    oat=mat("Porridge • oat cream",(.74,.554,.332),.57,texture=117)
    cinnamon=mat("Porridge • cinnamon",(.348,.138,.052),.55)
    orange=mat("Cat • ginger coat",(.602,.234,.079),.73,texture=111)
    stripe=mat("Cat • red-brown stripes",(.234,.082,.031),.77,texture=98)
    cream=mat("Cat • cream muzzle",(.853,.651,.420),.76)
    pink=mat("Cat • rose inner ear",(.605,.218,.177),.69)
    iris=mat("Cat • green eye",(.33,.49,.128),.28)
    pupil=mat("Cat • eye and nose detail",(.035,.023,.016),.25)
    berries=mat("Wreath • winter berries",(.58,.064,.055),.55)
    pine=mat("Wreath • fir green",(.048,.143,.111),.76)
    ice=mat("Icicles • winter blue",(.45,.68,.84),.29,.16)

    def obj(name,data,group,mat=None,parent=None):
        item=bpy.data.objects.new(name,data)
        groups[group].objects.link(item)
        item.parent=parent
        if mat is not None:
            data.materials.append(mat)
        return item

    def mesh(name,v,f,mat,group,parent=None):
        d=bpy.data.meshes.new(name)
        d.from_pydata(v,[],f)
        d.update()
        return obj(name,d,group,mat,parent)

    def soft(item,amount):
        if amount:
            mod=item.modifiers.new("Rounded edges","BEVEL")
            mod.width,mod.segments=amount,3
            item.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
        return item

    def box(name,pos,size,mat,group,r=.012,parent=None,rotation=(0,0,0)):
        x,y,z=(n/2 for n in size)
        item=mesh(name,[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)],
                  [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat,group,parent)
        item.location,item.rotation_euler=pos,rotation
        return soft(item,r)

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

    def oval(name,pos,size,mat,group,parent=None,rotation=(0,0,0)):
        item=spheres(name,[((0,0,0),size)],mat,group,parent,22)
        item.location,item.rotation_euler=pos,rotation
        return item

    def tube(name,points,r,mat,group,parent=None):
        c=bpy.data.curves.new(name,"CURVE")
        c.dimensions,c.bevel_depth,c.bevel_resolution="3D",r,3
        c.use_fill_caps=True
        path=c.splines.new("POLY")
        path.points.add(len(points)-1)
        path.points.foreach_set("co",[v for p in points for v in (*p,1)])
        return obj(name,c,group,mat,parent)

    def lathe(name,center,profile,mat,group,sides=40,parent=None,scale=(1,1)):
        v=[(scale[0]*r*math.cos(a),scale[1]*r*math.sin(a),z) for r,z in profile
           for a in (math.tau*i/sides for i in range(sides))]
        f=[(j*sides+i,j*sides+(i+1)%sides,(j+1)*sides+(i+1)%sides,(j+1)*sides+i)
           for j in range(len(profile)-1) for i in range(sides)]
        first=len(f)
        f.extend([tuple(reversed(range(sides))),tuple(range(len(v)-sides,len(v)))])
        item=mesh(name,v,f,mat,group,parent)
        item.location=center
        for poly in item.data.polygons:
            poly.use_smooth=poly.index<first
        return item

    def key(item,path,frame,value):
        setattr(item,path,value)
        item.keyframe_insert(data_path=path,frame=frame)

    # Wide old red barn, with an open door and three snow-dusted pine steps.
    door_left,door_right=-.50,1.59
    for left,right in ((-4.36,door_left),(door_right,4.39)):
        x=left
        while x<right-.018:
            width=min(rng.uniform(.191,.262),right-x)
            box("Barn • vertical red siding",(x+width/2,.157,1.97),(width-.008,.157,4.0),rng.choice(wood),barn,.008)
            x+=width
    for i in range(9):
        x=door_left+(door_right-door_left)*(i+.5)/9
        box("Barn • upper door header cladding",(x,.157,3.264),(.225,.149,1.390),wood[i%5],barn,.006)
    for x in (door_left-.036,door_right+.037):
        box("Doorway • thick timber jamb",(x,.102,1.466),(.152,.244,2.447),warm_wood,barn,.022)
    box("Doorway • wooden lintel",(.545,.102,2.669),(2.274,.263,.178),warm_wood,barn,.024)
    box("Doorway • top drip ledge",(.545,-.044,2.749),(2.387,.323,.065),walnut,barn,.018)
    box("Doorway • snow on lintel",(.545,-.071,2.800),(2.422,.351,.066),white,barn,.030)
    for i in range(11):
        x=-.43+i*.192
        length=rng.uniform(.047,.155)
        lathe("Doorway • small icicle",(x,-.208,2.748),[(.001,-length),(.010,-.02),(.015,.021)],ice,barn,8)
    box("Barn • inner oak plank floor",(.547,1.732,.588),(2.53,3.17,.105),walnut,barn,.011)
    box("Barn • dark ceiling inside doorway",(.546,1.565,2.711),(2.76,3.04,.143),walnut,barn,.017)
    box("Barn • shadowed rear wall",(.58,2.909,1.79),(2.79,.171,2.54),walnut,barn,.013)
    for s in (-1,1):
        box("Barn • inner side wall",(.545+s*1.27,1.52,1.77),(.139,2.8,2.52),walnut,barn)
    for i in range(8):
        box("Barn • rear inner boards",(-.45+i*.278,2.811,1.682),(.249,.041,2.20),rng.choice(wood),barn,.006)
    box("Barn • center loft beam",(.53,2.25,2.24),(2.46,.19,.19),warm_wood,barn,.019)
    for i in range(3):
        b=box("Barn • straw bale",(.028+.605*i,1.62+.2*(i%2),.859),(.538,.477,.464),hay,barn,.077)
        b.rotation_euler.z=rng.uniform(-.14,.16)
        x,y,z=b.location
        for s in (-1,1):
            tube("Hay bale • binding",[(x-.267,y+s*.111,z+.09),(x-.253,y+s*.113,z+.221),
                  (x+.246,y+s*.11,z+.22),(x+.274,y+s*.107,z+.04)],.010,walnut,barn)

    door=obj("Door leaf • open toward the barn",None,barn)
    door.location,door.rotation_euler.z=(1.545,.138,0),-math.radians(71)
    door.empty_display_size=.084
    for i in range(9):
        box("Door • red planks",(-.102-i*.203,0,1.63),(.201,.091,1.934),wood[i%5],barn,.010,door)
    for z in (.80,2.37):
        box("Door • horizontal brace",(-.932,-.053,z),(1.842,.084,.149),walnut,barn,.014,door)
    brace=box("Door • diagonal brace",(-.934,-.055,1.62),(2.47,.092,.149),warm_wood,barn,.013,door)
    brace.rotation_euler.y=-.73
    tube("Door • forged handle",[(-1.63,-.071,1.51),(-1.63,-.116,1.55),(-1.63,-.116,1.69),(-1.63,-.071,1.74)],
         .022,iron,barn,door)

    for i,(y,height,width,depth) in enumerate(((-1.255,.202,2.39,.65),(-.944,.412,2.29,.65),(-.589,.622,2.15,.625))):
        box("Stair • solid wooden riser",(.546,y,height/2),(width,depth,height),walnut,barn,.023)
        box("Stair • rounded tread",(.546,y-.021,height+.015),(width+.064,depth+.057,.071),warm_wood,barn,.025)
        for s in (-1,1):
            oval("Stair • tucked snow at outside edge",(.546+s*(width*.47),y-.21,height+.064),(.123,.122,.040),white,barn)

    # A simple amber lantern and a fir wreath to one side of the entry.
    lx,ly=-.88,-.182
    box("Wall lantern • iron foot",(lx,ly,1.407),(.225,.184,.063),iron,barn,.026)
    box("Wall lantern • warm glass",(lx,ly,1.559),(.147,.122,.243),on,barn,.026)
    for dx in (-.086,.086):
        for dy in (-.064,.064):
            box("Wall lantern • steel cage",(lx+dx,ly+dy,1.558),(.019,.019,.249),iron,barn,.005)
    box("Wall lantern • snow cap",(lx,ly,1.703),(.226,.194,.064),iron,barn,.022)
    tube("Wall lantern • curved bracket",[(lx,.055,1.833),(lx,-.135,1.840),(lx,-.184,1.767)],.022,iron,barn)
    wx,wz=-1.62,1.899
    ring=[(wx+.232*math.cos(a),.019,wz+.232*math.sin(a)) for a in (math.tau*i/48 for i in range(49))]
    tube("Wreath • evergreen base",ring,.052,pine,barn)
    parts=[]
    for i in range(36):
        a=math.tau*i/36
        r=.232+rng.uniform(-.038,.040)
        parts.append(((wx+r*math.cos(a),rng.uniform(-.074,.006),wz+r*math.sin(a)),(.038,.030,.052)))
    spheres("Wreath • fir sprigs",parts,pine,barn,sides=9)
    spheres("Wreath • red berries",[(ring[i],(.019,.025,.021)) for i in (0,5,7,14,21,24,31,37,41)],berries,barn,sides=9)

    # Sitting gnome, oversized red hat, and bowl balanced in both mittens.
    sitter=obj("Gnome • seated at the threshold",None,gnome)
    sitter.location=(.952,-.451,.644)
    sitter.rotation_euler.z=.062
    sitter.empty_display_size=.083
    for side in (-1,1):
        oval("Gnome • bent knee",(side*.111,-.20,.151),(.116,.173,.131),gnome_coat,gnome,sitter)
        box("Gnome • boot on lower tread",(side*.127,-.395,-.131),(.190,.262,.163),boot,gnome,.056,sitter)
        oval("Gnome • boot cuff",(side*.124,-.343,-.014),(.108,.109,.058),cuffs,gnome,sitter)
    oval("Gnome • thick forest coat",(0,-.022,.284),(.271,.224,.306),gnome_coat,gnome,sitter)
    lathe("Gnome • dark leather belt",(0,-.031,0),[(.242,.175),(.256,.198),(.260,.243),(.239,.266)],boot,gnome,34,
          parent=sitter,scale=(1,.79))
    box("Gnome • oval brass buckle",(0,-.239,.234),(.138,.037,.088),brass,gnome,.021,sitter)
    oval("Gnome • knitted collar",(0,-.013,.512),(.217,.186,.083),cuffs,gnome,sitter)
    head=obj("Gnome • looks into the barn",None,gnome,parent=sitter)
    head.location=(0,-.030,.633)
    head.empty_display_size=.056
    oval("Gnome • rosy head",(0,0,.028),(.186,.150,.179),skin,gnome,head)
    oval("Gnome • full white beard",(0,-.117,-.083),(.224,.167,.201),fur,gnome,head)
    for i in range(6):
        a=math.pi*i/5
        oval("Gnome • beard curl",(.159*math.cos(a),-.163,-.083-.106*math.sin(a)),(.078,.081,.095),fur,gnome,head)
    oval("Gnome • bright nose",(0,-.242,.052),(.074,.057,.054),skin,gnome,head)
    hat=lathe("Gnome • oversized red wool hat",(0,-.011,0),[(.188,.088),(.236,.133),(.235,.186),(.218,.273),
        (.166,.390),(.108,.490),(.065,.566),(.024,.601),(.010,.591)],wool,gnome,40,parent=head,scale=(1,.905))
    for v in hat.data.vertices:
        t=max(0,(v.co.z-.172)/.43)
        v.co.x+=.180*t*t
        v.co.y+=.042*t
    for f,yaw in ((1,-.104),(40,-.079),(60,.59),(80,.74),(116,.79),(131,.63),(END,.29)):
        key(head,"rotation_euler",f,(.052+.13*yaw,0,yaw))
    for s in (-1,1):
        points=[(s*.203,-.039,.440),(s*.229,-.218,.320),(s*.174,-.417,.366)]
        tube("Gnome • bent sleeve",points,.082,gnome_coat,gnome,sitter)
        oval("Gnome • wool mitten",points[-1],(.076,.073,.070),cuffs,gnome,sitter)

    bx,by,bz=.971,-.854,1.009
    bowl=lathe("Porridge • glazed green bowl",(bx,by,bz),[(.102,0),(.135,.015),(.183,.068),(.202,.121),(.205,.148),
               (.197,.154),(.183,.145),(.179,.126),(.153,.074),(.111,.033)],stoneware,porridge,58)
    lathe("Porridge • creamy oat surface",(bx,by,bz),[(.172,.111),(.181,.128),(.172,.134)],oat,porridge,58)
    oat_bits=[]
    for i in range(19):
        angle=rng.uniform(0,math.tau)
        r=rng.uniform(.018,.149)
        oat_bits.append(((bx+r*math.cos(angle),by+r*math.sin(angle),bz+.135),(.013,.009,.0038)))
    spheres("Porridge • cinnamon and oats",oat_bits,cinnamon,porridge,sides=8)
    spoon=box("Porridge • ash spoon handle",(bx+.154,by+.033,bz+.155),(.247,.033,.018),warm_wood,porridge,.009)
    spoon.rotation_euler.z=.23
    spoon.rotation_euler.y=-.19
    oval("Porridge • wooden spoon bowl",(bx+.042,by+.009,bz+.135),(.059,.035,.017),warm_wood,porridge)

    steam_mat=bpy.data.materials.new("Porridge • soft steam")
    steam_mat.use_nodes=True
    n=steam_mat.node_tree.nodes
    n.clear()
    transparent=n.new("ShaderNodeBsdfTransparent")
    emission=n.new("ShaderNodeEmission")
    emission.inputs["Color"].default_value=(.86,.83,.74,1)
    emission.inputs["Strength"].default_value=.77
    mix=n.new("ShaderNodeMixShader")
    mix.inputs[0].default_value=.19
    out=n.new("ShaderNodeOutputMaterial")
    for a,b in ((transparent.outputs[0],mix.inputs[1]),(emission.outputs[0],mix.inputs[2]),(mix.outputs[0],out.inputs[0])):
        steam_mat.node_tree.links.new(a,b)
    for i in range(4):
        points=[]
        for k in range(35):
            t=k/34
            points.append((bx+.030*(i-1.5)+.069*t*math.sin(t*6+i),by+.027*math.cos(t*6.8+i),bz+.139+t*(.301+.061*i)))
        wisp=tube("Porridge • rising steam wisp",points,.008+i*.0011,steam_mat,porridge)
        for k,p in enumerate(wisp.data.splines[0].points):
            p.radius=.07+.93*math.sin(math.pi*k/34)**.64
        for f,x,z in ((1,-.019,.001),(48,.041,.046),(96,-.038,.063),(END,.036,.078)):
            key(wisp,"location",f,(x*(1+.13*i),0,z))

    # Smooth paw pads and toe impressions pressed into the blue snow.
    prints=[]
    for i in range(12):
        x=-2.22+.165*i+(.057 if i%2 else -.046)
        y=-3.34+.168*i
        prints.append((x,y,.056,.067))
        for j in range(3):
            prints.append((x+(j-1)*.032,y+.056+.015*(j==1),.019,.022))
    def ground_z(x,y):
        return .021+.020*math.cos(1.39*x)*math.sin(1.92*y)+.092*math.exp(-((x+1.56)**2+(y+.50)**2)/.72)

    nx,ny=224,194
    v=[]
    pressure=[]
    for j in range(ny+1):
        y=-6.9+9.4*j/ny
        for i in range(nx+1):
            x=-5.4+10.8*i/nx
            value=0
            for px,py,rx,ry in prints:
                if abs(x-px)<rx and abs(y-py)<ry:
                    value=max(value,max(0,1-((x-px)/rx)**2-((y-py)/ry)**2)**.55)
            v.append((x,y,ground_z(x,y)-.024*value))
            pressure.append(value)
    f=[]
    for j in range(ny):
        for i in range(nx):
            n=j*(nx+1)+i
            f.append((n,n+1,n+nx+2,n+nx+1))
    terrain=mesh("Cat trail • pressed paw prints",v,f,powder,snow_group)
    terrain.data.attributes.new("paw_pressure","FLOAT","POINT").data.foreach_set("value",pressure)
    for p in terrain.data.polygons:
        p.use_smooth=True
    n=powder.node_tree.nodes
    attr=n.new("ShaderNodeAttribute")
    attr.attribute_name="paw_pressure"
    ramp=n.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation="EASE"
    ramp.color_ramp.elements[0].color=(.77,.87,.97,1)
    ramp.color_ramp.elements[1].color=(.49,.65,.81,1)
    shader=next(node for node in n if node.type=="BSDF_PRINCIPLED")
    powder.node_tree.links.new(attr.outputs["Fac"],ramp.inputs[0])
    powder.node_tree.links.new(ramp.outputs[0],shader.inputs["Base Color"])
    banks=[]
    for i in range(45):
        x,y=rng.uniform(-3.5,3.5),rng.uniform(-1.47,.24)
        if abs(x-.547)<1.32:
            continue
        r=rng.uniform(.061,.25)
        banks.append(((x,y,ground_z(x,y)+.014),(r*1.45,r,r*.44)))
    spheres("Snow • banks against the barn wall",banks,white,snow_group,sides=12)

    # An original stylized ginger tabby, heading down -Y in its local space.
    cat=obj("Cat • root follows the steps",None,cat_group)
    cat.empty_display_size=.065
    oval("Cat • crouched body",(0,.057,.261),(.154,.315,.173),orange,cat_group,cat)
    oval("Cat • lower belly",(0,.023,.205),(.138,.250,.128),cream,cat_group,cat)
    oval("Cat • softly rounded chest",(0,-.179,.285),(.144,.142,.156),orange,cat_group,cat)
    cat_head=obj("Cat • looks toward the bowl",None,cat_group,parent=cat)
    cat_head.location=(0,-.236,.351)
    oval("Cat • head",(0,-.024,.005),(.153,.137,.128),orange,cat_group,cat_head)
    oval("Cat • light muzzle",(0,-.139,-.035),(.109,.074,.066),cream,cat_group,cat_head)
    oval("Cat • pink nose",(0,-.190,-.011),(.035,.026,.023),pink,cat_group,cat_head)
    for s in (-1,1):
        oval("Cat • green eye",(s*.073,-.137,.037),(.043,.026,.034),iris,cat_group,cat_head)
        oval("Cat • pupil",(s*.070,-.159,.037),(.013,.008,.025),pupil,cat_group,cat_head)
        oval("Cat • eye highlight",(s*.078,-.166,.051),(.009,.005,.009),white,cat_group,cat_head)
        ear=[(s*.047,-.051,.081),(s*.151,-.042,.092),(s*.114,-.021,.226),
             (s*.047,.030,.083),(s*.151,.039,.094),(s*.114,.019,.224)]
        soft(mesh("Cat • pointed ear",ear,[(0,1,2),(5,4,3),(0,3,4,1),(0,2,5,3),(2,1,4,5)],orange,cat_group,cat_head),.018)
        mesh("Cat • pink inner ear",[(s*.066,-.056,.103),(s*.132,-.044,.106),(s*.112,-.031,.187)],[(0,1,2)],pink,cat_group,cat_head)
        for i in range(3):
            tube("Cat • pale whisker",[(s*.066,-.179,-.039+i*.014),(s*.118,-.182,-.055+i*.029),
                 (s*.191,-.147,-.069+i*.038)],.0027,cream,cat_group,cat_head)
        for i in range(2):
            tube("Cat • cheek stripe",[(s*.126,-.041,-.005+i*.047),(s*.137,-.098,-.006+i*.051),
                 (s*.111,-.127,-.015+i*.052)],.008,stripe,cat_group,cat_head)
    for i in range(4):
        y=.006+i*.079
        tube("Cat • mackerel back stripes",[(.143*math.sin(a),y+.025*math.cos(a),.263+.166*math.cos(a)) for a in
             (-1.19+2.38*j/21 for j in range(22))],.011,stripe,cat_group,cat)
    tail=obj("Cat • upright tail pivot",None,cat_group,parent=cat)
    tail.location=(0,.302,.313)
    tail_path=[(0,0,0),(.011,.123,.061),(.035,.216,.183),(.064,.237,.330),(.116,.220,.414),
               (.153,.175,.438)]
    tube("Cat • curled striped tail",tail_path,.049,orange,cat_group,tail)
    for i in (1,2,3,4):
        x,y,z=tail_path[i]
        oval("Cat • tail stripe",(x,y,z),(.050,.051,.035),stripe,cat_group,tail)
    paws=[]
    for s in (-1,1):
        for index,y in enumerate((-.213,.198)):
            leg=obj("Cat • walking paw pivot",None,cat_group,parent=cat)
            oval("Cat • woolly leg",(0,0,.129),(.062,.064,.128),orange,cat_group,leg)
            oval("Cat • pale paw",(0,-.038,.041),(.067,.092,.046),cream,cat_group,leg)
            paws.append((s,index,y,leg))

    def cat_pose(frame,x,y,z,yaw):
        key(cat,"location",frame,(x,y,z))
        key(cat,"rotation_euler",frame,(0,0,yaw))
    for pose in ((1,-1.83,-2.69,.022,2.27),(30,-1.05,-1.94,.038,2.42),(42,-.74,-1.70,.042,2.48),
                 (63,-.27,-1.59,.038,2.74),(70,-.17,-1.48,.169,2.78),(77,-.15,-1.32,.259,2.88),
                 (87,-.12,-1.23,.262,2.86),(93,-.071,-1.095,.397,2.81),(99,-.045,-.97,.472,2.75),
                 (105,-.022,-.882,.473,2.54),(111,.010,-.766,.622,2.25),(118,.044,-.662,.682,1.83),
                 (126,.141,-.662,.683,1.49),(END,.141,-.662,.683,1.49)):
        cat_pose(*pose)
    for frame in range(1,END+1,3):
        stride=(frame-1)*math.tau/14
        strength=0 if frame>126 else (.68 if 63<=frame<=118 else 1)
        for s,index,y,leg in paws:
            phase=stride+math.pi*((s==1)^bool(index))
            key(leg,"location",frame,(s*.095,y+.046*math.sin(phase)*strength,.057*max(0,math.cos(phase))*strength))
        key(tail,"rotation_euler",frame,(0,.17*math.sin(frame*.116),.16*math.sin(frame*.123)))
    for f,yaw,tilt in ((1,.12,.05),(38,-.53,-.092),(56,-.02,.006),(82,.28,.071),(116,.09,.034),(END,.34,.13)):
        key(cat_head,"rotation_euler",f,(tilt,0,yaw))

    flakes=[]
    for i in range(91):
        x,y,z=rng.uniform(-3.36,3.6),rng.uniform(-3.99,-.23),rng.uniform(.19,3.1)
        if -1.05<x<1.48 and y<-1.35 and z<1.55:
            continue
        r=rng.uniform(.007,.022)
        flakes.append(((x,y,z),(r,r,r*1.32)))
    flurry=spheres("Soft flakes outside the doorway",flakes,white,snow_group,sides=8)
    key(flurry,"location",1,(-.075,0,.210))
    key(flurry,"location",END,(.211,.034,-.298))

    def light(name,position,target,energy,color,size,kind="AREA"):
        data=bpy.data.lights.new(name,kind)
        data.energy,data.color=energy,color
        if kind=="AREA":
            data.shape,data.size="DISK",size
        else:
            data.shadow_soft_size=size
        item=obj(name,data,studio)
        item.location=position
        item.rotation_euler=(Vector(target)-item.location).to_track_quat("-Z","Y").to_euler()

    light("Blue winter key",(-4.13,-4.5,5.4),(0,-.41,.52),572,(.52,.72,1),5.1)
    light("Cold soft snow bounce",(3.79,-3.4,3.85),(.52,-.65,.48),249,(.63,.81,1),4.35)
    light("Doorway • broad amber spill",(.55,.167,2.09),(.36,-1.01,.61),188,(1,.65,.30),1.46)
    light("Barn interior • warm rear wall",(.46,1.44,2.08),(.39,2.43,.86),104,(1,.55,.22),1.12)
    light("Wall lantern • warm glow",(lx,ly-.132,1.565),(0,0,0),18,(1,.45,.12),.20,"POINT")
    world=bpy.data.worlds.new("Quiet blue evening")
    world.use_nodes=True
    bg=next(n for n in world.node_tree.nodes if n.type=="BACKGROUND")
    bg.inputs["Color"].default_value=(.14,.23,.40,1)
    bg.inputs["Strength"].default_value=.251
    scene.world=world
    camera_data=bpy.data.cameras.new("Paw-track camera")
    camera_data.lens=36
    camera_data.dof.use_dof=True
    camera_data.dof.aperture_fstop=6.5
    camera=obj("Paw-track camera",camera_data,studio)
    scene.camera=camera
    for frame,position,target in ((1,(-1.56,-5.55,.715),(.39,-.19,1.13)),
                                  (42,(-1.30,-5.30,.745),(.43,-.22,1.10)),
                                  (96,(-1.05,-4.93,.792),(.47,-.22,1.105)),
                                  (END,(-.95,-4.76,.846),(.49,-.24,1.10))):
        key(camera,"location",frame,position)
        direction=Vector(target)-Vector(position)
        key(camera,"rotation_euler",frame,direction.to_track_quat("-Z","Y").to_euler())
        focus=(Vector((.50,-.832,.973))-Vector(position)).dot(direction.normalized())
        key(camera_data.dof,"focus_distance",frame,focus)
    for title,f in (("Paw prints in the snow",1),("The gnome looks away",60),("One step at a time",77),("The cat reaches the top step",118)):
        scene.timeline_markers.new(title,frame=f)
    configure_cycles(scene)
    scene.cycles.samples=50
    scene.render.resolution_x,scene.render.resolution_y=1200,900
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format="PNG"
    scene.render.fps,scene.render.fps_base=24,1
    scene.frame_start,scene.frame_end=1,END
    scene.view_settings.view_transform="AgX"
    scene.frame_set(HERO)
    return scene


if __name__=="__main__":
    output=Path(os.environ.get("BARN_GNOME_OUTPUT",DEFAULT)).expanduser().resolve()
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
