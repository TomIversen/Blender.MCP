"""Build and animate The Gnomes Decorate the Forest in Blender 5.2."""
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
DEFAULT=ROOT/"scenes/gnomes-decorate-the-forest/gnomes-decorate-the-forest-generated.blend"
HERO=89
END=120
STAR_IN_PLACE=62


def build_scene():
    rng=random.Random(83)
    scene=bpy.data.scenes.new("The Gnomes Decorate the Forest")
    groups={}
    for key,title in (("snow","Snowy clearing"),("forest","Forest trees"),("hero","Christmas spruce"),("gnomes","Gnomes"),
                      ("sled","Sled and cable"),("light","Lighting and camera")):
        groups[key]=bpy.data.collections.new(title)
        scene.collection.children.link(groups[key])

    def m(name,color,rough=.48,metal=0,energy=0,texture=0):
        mat=bpy.data.materials.new(name)
        mat.diffuse_color=(*color,1)
        mat.use_nodes=True
        nodes=mat.node_tree.nodes
        p=next(n for n in nodes if n.type=="BSDF_PRINCIPLED")
        for k,v in (("Base Color",(*color,1)),("Roughness",rough),("Metallic",metal),
                    ("Emission Color",(*color,1)),("Emission Strength",energy)):
            p.inputs[k].default_value=v
        if texture:
            noise=nodes.new("ShaderNodeTexNoise")
            noise.inputs["Scale"].default_value=texture
            bump=nodes.new("ShaderNodeBump")
            bump.inputs["Strength"].default_value=.18
            bump.inputs["Distance"].default_value=.016
            mat.node_tree.links.new(noise.outputs["Fac"],bump.inputs["Height"])
            mat.node_tree.links.new(bump.outputs["Normal"],p.inputs["Normal"])
        return mat

    snow=m("Snow • blue powder",(.80,.883,.967),.71,texture=49)
    white=m("Snow • fresh white",(.94,.973,1),.67,texture=68)
    ice=m("Base • exposed ice",(.11,.241,.33),.38,.16,texture=21)
    black=m("Base • midnight blue",(.028,.061,.096),.35,.36)
    ground=m("Studio • winter night",(.023,.054,.078),.77)
    bark=m("Bark • deep walnut",(.117,.058,.034),.81,texture=37)
    cedar=m("Ladder and sled • oiled cedar",(.48,.223,.083),.55,texture=41)
    brass=m("Fittings • warm brass",(.64,.355,.098),.33,.73)
    dark=m("Cable • evergreen rubber",(.033,.086,.074),.68)
    pine=[m(f"Needles • spruce {i+1}",c,.71,texture=48) for i,c in enumerate(((.029,.117,.104),(.041,.168,.132),(.051,.219,.166)))]
    fur=m("Gnome • ivory beard",(.895,.827,.657),.82,texture=95)
    gray=m("Gnome • oatmeal beard",(.62,.55,.442),.80,texture=91)
    ginger=m("Gnome • russet beard",(.543,.252,.105),.79,texture=89)
    nose=m("Gnome • warm nose",(.71,.367,.241),.57)
    boot=m("Gnome • dark leather",(.044,.032,.029),.64)
    hats=[m(name,c,.77,texture=95) for name,c in (("Wool • holly red",(.58,.056,.050)),("Wool • muted turquoise",(.056,.253,.247)),
          ("Wool • saffron",(.64,.291,.066)))]
    coats=[m(name,c,.75,texture=88) for name,c in (("Coat • deep spruce",(.057,.206,.14)),("Coat • rust red",(.38,.085,.053)),
           ("Coat • midnight blue",(.059,.111,.169)))]
    work=m("Work light • amber glass",(1,.58,.18),.42,energy=4.5)
    ornaments=[m(name,c,.27,.26) for name,c in (("Bauble • cherry",(.55,.063,.085)),("Bauble • gold",(.72,.395,.087)),
               ("Bauble • turquoise",(.077,.43,.48)))]
    bulbs=[m(name,c,.30) for name,c in (("Light • amber",(1,.50,.107)),("Light • peach",(1,.217,.152)),
           ("Light • mint",(.26,.86,.66)),("Light • warm ivory",(1,.78,.41)))]
    star_light=m("Star • amber center",(1,.56,.092),.30,.07)

    def item(name,data,group,mat=None,parent=None):
        ob=bpy.data.objects.new(name,data)
        groups[group].objects.link(ob)
        ob.parent=parent
        if mat is not None:
            data.materials.append(mat)
        return ob

    def mesh(name,v,f,mat,group,parent=None):
        data=bpy.data.meshes.new(name)
        data.from_pydata(v,[],f)
        data.update()
        return item(name,data,group,mat,parent)

    def bevel(ob,r):
        if r:
            mod=ob.modifiers.new("Soft edges","BEVEL")
            mod.width,mod.segments=r,3
            ob.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
        return ob

    def box(name,pos,size,mat,group,r=.012,parent=None):
        x,y,z=(s/2 for s in size)
        ob=mesh(name,[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)],
                  [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat,group,parent)
        ob.location=pos
        return bevel(ob,r)

    def balls(name,points,mat,group,parent=None,sides=16):
        bm=bmesh.new()
        for p,s in points:
            transform=Matrix.Translation(Vector(p)) @ Matrix.Diagonal((*s,1))
            bmesh.ops.create_uvsphere(bm,u_segments=sides,v_segments=max(5,sides//2),radius=1,matrix=transform)
        data=bpy.data.meshes.new(name)
        bm.to_mesh(data)
        bm.free()
        for poly in data.polygons:
            poly.use_smooth=True
        return item(name,data,group,mat,parent)

    def oval(name,p,s,m,g,parent=None):
        ob=balls(name,[((0,0,0),s)],m,g,parent)
        ob.location=p
        return ob

    def cord(name,points,r,mat,group,parent=None):
        data=bpy.data.curves.new(name,"CURVE")
        data.dimensions,data.bevel_depth,data.bevel_resolution="3D",r,3
        data.use_fill_caps=True
        poly=data.splines.new("POLY")
        poly.points.add(len(points)-1)
        poly.points.foreach_set("co",[item for p in points for item in (*p,1)])
        return item(name,data,group,mat,parent)

    def beam(name,a,b,w,d,mat,group,parent=None):
        a,b=Vector(a),Vector(b)
        ob=box(name,(a+b)/2,(w,d,(b-a).length),mat,group,.015,parent)
        ob.rotation_euler=(b-a).to_track_quat("Z","Y").to_euler()
        return ob

    def lathe(name,position,profile,mat,group,sides=40,rough=0,parent=None,scale=(1,1)):
        verts=[]
        for j,(r,z) in enumerate(profile):
            for i in range(sides):
                angle=math.tau*i/sides
                rad=r*(1+rough*(.53*math.sin(5*angle+j*.22)+.28*math.cos(9*angle-j*.37)))
                verts.append((rad*math.cos(angle)*scale[0],rad*math.sin(angle)*scale[1],z))
        faces=[(j*sides+i,j*sides+(i+1)%sides,(j+1)*sides+(i+1)%sides,(j+1)*sides+i)
               for j in range(len(profile)-1) for i in range(sides)]
        count=len(faces)
        faces.extend([tuple(reversed(range(sides))),tuple(range(len(verts)-sides,len(verts)))])
        ob=mesh(name,verts,faces,mat,group,parent)
        ob.location=position
        for p in ob.data.polygons:
            p.use_smooth=p.index<count
        return ob

    def keyed(ob,attr,frame,value):
        setattr(ob,attr,value)
        ob.keyframe_insert(data_path=attr,frame=frame)

    def snow_height(x,y):
        return .303+.077*math.sin(.74*x+.75)*math.cos(1.35*y)+.081*math.exp(-((x+.65)**2+(y-1.42)**2)/1.8)

    lathe("Diorama • enamel foot",(0,0,0),[(.965,.04),(1,.072),(1.005,.128),(.996,.16)],black,"snow",96,scale=(3.91,2.67))
    lathe("Diorama • blue ice edge",(0,0,0),[(.996,.149),(1.003,.170),(1,.207),(.988,.223)],ice,"snow",96,scale=(3.91,2.67))
    sides,steps=96,23
    verts=[(0,0,snow_height(0,0))]
    for k in range(1,steps+1):
        for i in range(sides):
            a=math.tau*i/sides
            x,y=3.90*k/steps*math.cos(a),2.653*k/steps*math.sin(a)
            verts.append((x,y,snow_height(x,y)))
    faces=[(0,1+i,1+(i+1)%sides) for i in range(sides)]
    for j in range(steps-1):
        lo,hi=1+j*sides,1+(j+1)*sides
        for i in range(sides):
            k=(i+1)%sides
            faces.append((lo+i,hi+i,hi+k,lo+k))
    terrain=mesh("Snow • sculpted woodland clearing",verts,faces,snow,"snow")
    for p in terrain.data.polygons:
        p.use_smooth=True
    terrain.modifiers.new("Snow layer","SOLIDIFY").thickness=.13

    def spruce(x,y,h,r,group):
        base=snow_height(x,y)-.025
        lathe("Spruce • trunk",(x,y,base),[(.064,0),(.052,.11),(.031,h*.6)],bark,group,14)
        for i,(a,b,wide) in enumerate(((.11,.54,1),(.30,.69,.83),(.49,.81,.66),(.62,.94,.50),(.76,1,.32))):
            low,high=base+h*a,base+h*b
            span=high-low
            radius=r*wide
            needles=lathe("Spruce • drooping boughs",(x,y,0),
                [(.52*radius,low-.018),(radius,low),(.93*radius,low+.135*span),(.70*radius,low+.40*span),(.020,high)],
                 pine[i%3],group,25,.20)
            cap=lathe("Spruce • irregular snow cap",(x,y,0),
                [(.83*radius,low+.17*span),(.88*radius,low+.27*span),(.72*radius,low+.49*span),(.46*radius,low+.71*span),(.013,high+.049)],
                white,group,25,.22)
            needles.rotation_euler.z=cap.rotation_euler.z=rng.uniform(0,math.tau)
        return base

    for x,y,h,r in ((-2.70,1.15,2.22,.51),(-1.96,1.75,2.63,.53),(-3.16,.58,1.54,.36),(2.39,1.51,2.22,.46),
                     (3.09,.95,1.67,.36),(1.49,1.86,1.48,.30)):
        spruce(x,y,h,r,"forest")
    tx,ty=.00,.42
    base=spruce(tx,ty,3.08,1.02,"hero")

    def string_point(t):
        z=base+.47+2.53*t
        a=math.tau*(3.35*t-.18)
        radius=1.015*(1-t)**.82+.072+.037*math.sin(5*math.pi*t)
        return Vector((tx+radius*math.cos(a),ty+radius*math.sin(a),z))

    cord("Tree • spiral string of lights",[string_point(i/225) for i in range(226)],.012,dark,"hero")
    for i in range(66):
        t=(i+.55)/66
        p=string_point(t)
        a=math.tau*(3.35*t-.18)
        shift=Vector((.034*math.cos(a),.034*math.sin(a),-.018))
        oval("Tree light • socket",p,(.029,.027,.034),dark,"hero")
        oval("Tree light • colored bulb",p+shift,(.037,.035,.042),bulbs[i%len(bulbs)],"hero")
    for i in range(19):
        t=.09+i*.041
        a=math.tau*(3.35*t-.18)+.24
        radius=1.02*(1-t)**.82+.075
        p=(tx+radius*math.cos(a),ty+radius*math.sin(a),base+.43+2.53*t-.018)
        oval("Tree • glass bauble",p,(.067,.063,.074),ornaments[i%3],"hero")
        oval("Tree • brass bauble cap",(p[0],p[1],p[2]+.067),(.026,.024,.023),brass,"hero")

    star=item("Star • placement pivot",None,"hero")
    star.empty_display_size=.09
    def star_shape(name,r,y,depth,mat):
        points=[((r if i%2==0 else r*.46)*math.cos(math.pi/2-i*math.pi/5),
                 (r if i%2==0 else r*.46)*math.sin(math.pi/2-i*math.pi/5)) for i in range(10)]
        v=[(x,y+side*depth/2,z) for side in (-1,1) for x,z in points]
        faces=[tuple(reversed(range(10))),tuple(range(10,20))]
        faces.extend((i,(i+1)%10,(i+1)%10+10,i+10) for i in range(10))
        return bevel(mesh(name,v,faces,mat,"hero",star),.014)
    star_shape("Star • solid brass frame",.272,0,.082,brass)
    star_shape("Star • luminous enamel inset",.219,-.044,.026,star_light)
    on_top=(tx,ty-.056,base+3.19)
    for frame,pos,roll in ((1,(.62,.04,base+2.87),-.37),(30,(.62,.04,base+2.87),-.37),
                           (52,(.28,.13,base+3.29),-.17),(STAR_IN_PLACE,on_top,.02),(END,on_top,.02)):
        keyed(star,"location",frame,pos)
        keyed(star,"rotation_euler",frame,(.017,roll,.23))

    # Ladder rails and rungs lean into the upper branches.
    foot=Vector((1.54,-.31,snow_height(1.54,-.31)))
    top=Vector((.44,.31,3.18))
    for sign in (-1,1):
        off=Vector((0,sign*.175,0))
        beam("Ladder • cedar rail",foot+off,top+off,.064,.064,cedar,"sled")
        beam("Ladder • brass shoe",foot+off,foot+off+(top-foot)*.045,.077,.078,brass,"sled")
    for i in range(11):
        p=foot.lerp(top,(i+1)/12)
        beam("Ladder • worn cedar rung",p-Vector((0,.169,0)),p+Vector((0,.169,0)),.048,.051,cedar,"sled")


    def gnome(name,pos,hat,coat,beard,arms,scale=1,tilt=0):
        root=item(name,None,"gnomes")
        root.location,root.scale=pos,(scale,)*3
        root.rotation_euler.z=tilt
        root.empty_display_size=.083
        for s in (-1,1):
            box(name+" • boot",(s*.114,-.042,.079),(.20,.265,.157),boot,"gnomes",.051,root)
            oval(name+" • trouser leg",(s*.107,.026,.212),(.112,.112,.151),coat,"gnomes",root)
        oval(name+" • winter coat",(0,.018,.375),(.228,.182,.271),coat,"gnomes",root)
        lathe(name+" • belt",(0,.013,0),[(.218,.285),(.224,.311),(.225,.354),(.215,.376)],boot,"gnomes",32,
              parent=root,scale=(1,.80))
        box(name+" • buckle",(0,-.169,.328),(.123,.032,.078),brass,"gnomes",.011,root)
        oval(name+" • head",(0,-.010,.616),(.148,.139,.143),nose,"gnomes",root)
        oval(name+" • beard",(0,-.120,.521),(.175,.127,.189),beard,"gnomes",root)
        for i in range(5):
            a=math.pi*i/4
            oval(name+" • beard tuft",(.119*math.cos(a),-.151,.503-.081*math.sin(a)),(.058,.094,.083),beard,"gnomes",root)
        oval(name+" • nose",(0,-.214,.638),(.061,.055,.051),nose,"gnomes",root)
        cover=lathe(name+" • bent wool hat",(0,.004,0),[(.168,.654),(.177,.689),(.172,.737),(.145,.812),
                     (.103,.919),(.065,1.00),(.032,1.053),(.009,1.050)],
                     hat,"gnomes",32,parent=root,scale=(1,.91))
        for v in cover.data.vertices:
            t=max(0,(v.co.z-.71)/.34)
            v.co.x+=.129*t*t
            v.co.y+=.021*t
        lathe(name+" • rolled hat hem",(0,.004,0),[(.167,.660),(.181,.668),(.181,.695),(.169,.704)],hat,"gnomes",32,
              parent=root,scale=(1,.91))
        oval(name+" • pompom",(.133,.028,1.05),(.046,.046,.049),beard,"gnomes",root)
        for s,hand in zip((-1,1),arms):
            shoulder=Vector((s*.16,-.009,.515))
            target=Vector(hand)
            elbow=shoulder.lerp(target,.49)+Vector((s*.065,-.025,-.041))
            cord(name+" • bent wool sleeve",[shoulder,elbow,target],.067,coat,"gnomes",root)
            oval(name+" • mitten",target,(.062,.062,.071),hat,"gnomes",root)
        return root

    ax,ay=1.84,-.39
    gnome("Gnome 1 • steadies ladder",(ax,ay,snow_height(ax,ay)-.01),hats[0],coats[0],fur,
          [(-.470,.052,.593),(-.283,.109,.389)],1.02,-.24)
    bx,by=-1.29,-.94
    tangled=gnome("Gnome 2 • caught in a light string",(bx,by,snow_height(bx,by)-.014),hats[1],coats[1],ginger,
          [(-.309,-.14,.421),(.248,-.147,.606)],1.09,.04)
    gnome("Gnome 3 • sets the star",(.69,.065,2.691),hats[2],coats[2],gray,
          [(-.168,-.023,.832),(.126,.132,.555)],.81,-.14)
    for f,a in ((1,.045),(25,.15),(40,-.16),(61,.09),(82,-.04),(END,.02)):
        keyed(tangled,"rotation_euler",f,(0,0,a))

    # Sled, spool and the strand that has wound around the second gnome.
    sx,sy=-2.34,-.91
    sled_z=snow_height(sx,sy)+.063
    runner=[(-.65,-.006),(-.48,-.013),(.40,-.013),(.68,.050),(.76,.141),(.733,.204)]
    for side in (-1,1):
        y=sy+side*.258
        cord("Sled • curved metal runner",[(sx+x,y,sled_z+z) for x,z in runner],.026,brass,"sled")
        for x in (-.36,.36):
            beam("Sled • cedar brace",(sx+x,y,sled_z+.009),(sx+x,y,sled_z+.178),.045,.065,cedar,"sled")
    for dy in (-.198,-.065,.068,.201):
        box("Sled • cedar platform slat",(sx,sy+dy,sled_z+.187),(1.21,.112,.055),cedar,"sled",.019)
    roll=lathe("Sled • cable wound on spool",(sx-.12,sy-.008,sled_z+.315),[(.156,-.12),(.165,-.099),(.165,.119),(.153,.135)],dark,"sled")
    roll.rotation_euler.x=math.pi/2
    for s in (-1,1):
        disk=lathe("Sled • spool side",(sx-.12,sy+s*.138,sled_z+.315),[(.205,-.023),(.205,.012)],cedar,"sled",32)
        disk.rotation_euler.x=math.pi/2
    for i in range(9):
        y=sy-.102+i*.025
        cord("Sled • individual cable turn",[(sx-.12+.166*math.cos(a),y,sled_z+.315+.166*math.sin(a))
             for a in (math.tau*k/32 for k in range(33))],.006,dark,"sled")
    cord("Sled • pull rope",[(sx+.62,sy,sled_z+.19),(sx+.79,sy-.06,sled_z+.14),
         (bx-.35,by-.19,snow_height(bx-.35,by-.19)+.022),(bx-.11,by-.12,snow_height(bx,by)+.24)],.014,brass,"sled")
    coils=[]
    for i in range(124):
        t=i/123
        a=math.tau*(2.54*t+.18)
        r=.274+.038*math.cos(t*math.pi)
        coils.append((r*math.cos(a),r*.77*math.sin(a),.22+.476*t))
    cord("Tangled string • three loose coils",coils,.013,dark,"gnomes",tangled)
    for i in range(14):
        p=Vector(coils[7+i*8])+Vector((0,-.019,-.009))
        oval("Tangled string • waiting bulb",p,(.030,.025,.033),bulbs[i%4],"gnomes",tangled)
    path=[(sx+.00,sy-.17,sled_z+.32),(sx+.19,sy-.39,sled_z+.117),
          (-1.70,-1.29,snow_height(-1.7,-1.29)+.024),(bx-.28,by-.06,snow_height(bx,by)+.2)]
    cord("Power cable • off the spool",path,.013,dark,"sled")
    path=[(bx+.23,by+.09,snow_height(bx,by)+.38),(-.89,-.57,snow_height(-.89,-.57)+.035),
          (-.69,-.46,snow_height(-.69,-.46)+.022),(-.15,-.59,snow_height(-.15,-.59)+.017),string_point(0)]
    cord("Power cable • up to the tree",path,.014,dark,"sled")

    # A small work lantern is the only warm practical before the tree lights.
    lx,ly=-.76,-1.44
    z=snow_height(lx,ly)
    box("Work lantern • timber base",(lx,ly,z+.033),(.235,.196,.088),bark,"sled",.024)
    box("Work lantern • glow",(lx,ly,z+.195),(.155,.123,.226),work,"sled",.019)
    for dx in (-.089,.089):
        for dy in (-.073,.073):
            box("Work lantern • brass cage",(lx+dx,ly+dy,z+.2),(.020,.019,.257),brass,"sled",.003)
    box("Work lantern • lid",(lx,ly,z+.332),(.243,.204,.062),brass,"sled",.021)
    cord("Work lantern • handle",[(lx-.065,ly,z+.35),(lx-.05,ly,z+.437),(lx+.05,ly,z+.437),(lx+.066,ly,z+.35)],.011,dark,"sled")

    flakes=[]
    for i in range(113):
        x,y,z=rng.uniform(-3.72,3.64),rng.uniform(-1.95,2.43),rng.uniform(.54,4.15)
        if (x/3.9)**2+(y/2.7)**2<1:
            r=rng.uniform(.009,.024)
            flakes.append(((x,y,z),(r,r,r*1.17)))
    flurry=balls("Frozen flurries",flakes,white,"snow",sides=8)
    keyed(flurry,"location",1,(-.08,0,.20))
    keyed(flurry,"location",END,(.16,-.025,-.35))
    bumps=[]
    for i in range(36):
        x,y=rng.uniform(-3.62,3.62),rng.uniform(-2.32,2.32)
        if (x/3.75)**2+(y/2.5)**2<1 and (abs(x)>2.03 or y>1.0 or y<-1.75):
            r=rng.uniform(.074,.17)
            bumps.append(((x,y,snow_height(x,y)+.016),(r*1.33,r,r*.37)))
    balls("Snow • wind-packed clumps",bumps,white,"snow",sides=12)
    box("Studio floor",(0,0,-.028),(160,160,.080),ground,"light",0)

    def light(name,pos,target,energy,color,size,kind="AREA"):
        d=bpy.data.lights.new(name,kind)
        d.energy,d.color=energy,color
        if kind=="AREA":
            d.shape,d.size="DISK",size
        else:
            d.shadow_soft_size=size
        ob=item(name,d,"light")
        ob.location=pos
        ob.rotation_euler=(Vector(target)-ob.location).to_track_quat("-Z","Y").to_euler()
        return d

    light("Moonlit side key",(-4.4,-4.7,7.4),(0,0,1.25),850,(.61,.78,1),5.1)
    light("Cold rim",(2.7,4.3,5.4),(0,0,1.40),1240,(.45,.67,1),4.7)
    light("Quiet front fill",(3.7,-6.1,3.9),(0,0,.8),245,(.76,.83,1),4.8)
    light("Work lantern • snow pool",(lx,ly-.12,z+.20),(0,0,0),17,(1,.48,.14),.23,"POINT")
    for index,(positions,energies) in enumerate((
        (((-.72,-.19,1.17),(.71,-.14,1.44),(-.12,.02,2.35)),(20,16,13)),
        (((-.21,-.045,3.50),), (9,)),
    )):
        for j,(pos,energy) in enumerate(zip(positions,energies)):
            lamp=light("Tree lights • reflected pool",pos,(0,0,0),0,(1,.53+.08*j,.21+.07*j),.27,"POINT")
            for f,level in ((1,0),(STAR_IN_PLACE+index,0),(69+index,.45),(75+index,1),(END,1)):
                keyed(lamp,"energy",f,energy*level)
    for i,mat in enumerate(bulbs+[star_light]):
        shader=next(node for node in mat.node_tree.nodes if node.type=="BSDF_PRINCIPLED")
        power=shader.inputs["Emission Strength"]
        switch=STAR_IN_PLACE+(i%3)*2
        for f,value in ((1,0),(switch,0),(switch+4,2.9),(switch+10,6.4),(END,6.4)):
            keyed(power,"default_value",f,value)

    world=bpy.data.worlds.new("Forest blue hour")
    world.use_nodes=True
    bg=next(n for n in world.node_tree.nodes if n.type=="BACKGROUND")
    bg.inputs["Color"].default_value=(.14,.24,.40,1)
    bg.inputs["Strength"].default_value=.24
    scene.world=world
    camera_data=bpy.data.cameras.new("Clearing camera")
    camera_data.type,camera_data.ortho_scale="ORTHO",8.95
    camera=item("Clearing camera",camera_data,"light")
    camera.location=(3.83,-10.9,5.40)
    camera.rotation_euler=(Vector((0,.14,1.78))-camera.location).to_track_quat("-Z","Y").to_euler()
    scene.camera=camera
    configure_cycles(scene)
    scene.cycles.samples=48
    scene.render.resolution_x,scene.render.resolution_y=1200,1000
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format="PNG"
    scene.render.fps,scene.render.fps_base=24,1
    scene.frame_start,scene.frame_end=1,END
    scene.view_settings.view_transform="AgX"
    for title,f in (("Work lantern only",1),("Lift the star",30),("Star in place",STAR_IN_PLACE),("Tree lights up",75)):
        scene.timeline_markers.new(title,frame=f)
    scene.frame_set(HERO)
    return scene


if __name__=="__main__":
    output=Path(os.environ.get("GNOME_FOREST_OUTPUT",DEFAULT)).expanduser().resolve()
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
