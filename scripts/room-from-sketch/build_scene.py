"""Build a furnished cutaway room from the shared floor-plan dimensions."""

import json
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


HERE = Path(__file__).resolve().parent
DEFAULT_OUTPUT = HERE.parents[1] / "scenes" / "room-from-sketch" / "reading-room-generated.blend"


def build_scene(plan):
    rng = random.Random(71)
    scene = bpy.data.scenes.new("Room from a Sketch")
    groups = {}
    for name in ("Architecture", "Living area", "Workspace", "Shelving and decor", "Lighting and cameras"):
        collection = bpy.data.collections.new(name)
        scene.collection.children.link(collection)
        groups[name] = collection

    def material(name, color, roughness=.48, metal=0, grain=None, emission=0):
        mat = bpy.data.materials.new(name)
        mat.diffuse_color = (*color, 1)
        mat.use_nodes = True
        nodes = mat.node_tree.nodes
        links = mat.node_tree.links
        shader = next(node for node in nodes if node.type == "BSDF_PRINCIPLED")
        shader.inputs["Base Color"].default_value = (*color,1)
        shader.inputs["Roughness"].default_value = roughness
        shader.inputs["Metallic"].default_value = metal
        if emission:
            shader.inputs["Emission Color"].default_value = (*color,1)
            shader.inputs["Emission Strength"].default_value = emission
        if grain:
            scale, stretch, strength, distance = grain
            coords = nodes.new("ShaderNodeTexCoord")
            direction = nodes.new("ShaderNodeVectorMath")
            direction.operation = "MULTIPLY"
            direction.inputs[1].default_value = stretch
            noise = nodes.new("ShaderNodeTexNoise")
            noise.inputs["Scale"].default_value = scale
            noise.inputs["Detail"].default_value = 2.6
            bump = nodes.new("ShaderNodeBump")
            bump.inputs["Strength"].default_value = strength
            bump.inputs["Distance"].default_value = distance
            links.new(coords.outputs["Object"],direction.inputs[0])
            links.new(direction.outputs["Vector"],noise.inputs["Vector"])
            links.new(noise.outputs["Fac"],bump.inputs["Height"])
            links.new(bump.outputs["Normal"],shader.inputs["Normal"])
        return mat

    plaster = material("Wall • warm ivory",(.77,.69,.57),.83,grain=(43,(1,1,1),.19,.013))
    sage = material("Wall • muted sage",(.29,.401,.339),.82,grain=(47,(1,1,1),.18,.014))
    edge = material("Cutaway • pale painted trim",(.85,.795,.68),.61)
    foundation = material("Cutaway • ink blue plinth",(.048,.091,.104),.48)
    exterior = material("Backdrop • deep slate",(.055,.127,.146),.78)
    walnut = material("Furniture • oiled walnut",(.257,.112,.052),.39,grain=(28,(.14,5,3),.22,.014))
    oak = material("Furniture • natural oak",(.53,.318,.150),.47,grain=(35,(.16,5,2),.26,.012))
    floor_materials = [material(f"Floor • smoked oak {i:02d}",(.43+.019*i,.255+.012*i,.119+.007*i),.55,
                        grain=(38,(5,.19,2.5),.25,.012)) for i in range(8)]
    rust = material("Sofa • cinnamon velvet",(.455,.112,.048),.69,grain=(140,(1,1,1),.20,.006))
    rust_lighter = material("Sofa • cinnamon seat fabric",(.53,.143,.064),.68,grain=(144,(1,1,1),.19,.005))
    olive = material("Chair • warm olive upholstery",(.212,.27,.126),.72,grain=(125,(1,1,1),.21,.007))
    cream = material("Textile • warm linen",(.81,.688,.476),.71,grain=(130,(1,1,1),.23,.006))
    indigo = material("Textile • smoked teal",(.061,.203,.203),.71,grain=(126,(1,1,1),.22,.006))
    mustard = material("Textile • ochre weave",(.67,.376,.073),.73,grain=(125,(1,1,1),.20,.007))
    curtain = material("Curtains • natural linen",(.76,.674,.505),.77,grain=(95,(1,1,1),.17,.007))
    carpet = material("Rug • flax weave",(.62,.526,.387),.86,grain=(92,(4,6,1),.39,.014))
    rug_line = material("Rug • indigo yarn",(.099,.232,.236),.84,grain=(110,(4,6,1),.25,.009))
    rug_ochre = material("Rug • caramel yarn",(.56,.273,.077),.87,grain=(100,(4,6,1),.25,.009))
    black = material("Hardware • satin charcoal",(.032,.044,.044),.34,.45)
    brass = material("Hardware • brushed brass",(.59,.342,.107),.32,.68)
    ceramics = material("Ceramics • milk glaze",(.87,.792,.616),.32)
    pot_mat = material("Ceramics • terracotta",(.47,.158,.072),.56,grain=(62,(1,1,1),.24,.010))
    soil = material("Plant • potting soil",(.092,.054,.031),.90)
    leaf_mats = [material("Plant • leaf "+name,c,.48) for name,c in (("moss",(.126,.244,.092)),("fern",(.174,.316,.113)),("jade",(.080,.219,.111)))]
    paper = material("Paper • warm white",(.86,.797,.655),.77)
    ink = material("Print • charcoal ink",(.071,.100,.096),.74)
    book_mats = [rust,indigo,mustard,olive,cream,foundation]
    fixture_glow = material("Lamp • soft warm diffuser",(1,.69,.38),.35,emission=1.8)
    screen = material("Laptop • screen",(.067,.191,.213),.27,emission=.22)
    glass = bpy.data.materials.new("Window • transparent glazing")
    glass.diffuse_color=(.57,.77,.81,.22)
    glass.use_nodes=True
    nodes=glass.node_tree.nodes
    nodes.clear()
    transparent=nodes.new("ShaderNodeBsdfTransparent")
    transparent.inputs["Color"].default_value=(.955,.985,1,1)
    output=nodes.new("ShaderNodeOutputMaterial")
    glass.node_tree.links.new(transparent.outputs[0],output.inputs["Surface"])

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

    def box(name,pos,size,mat,group,edge_width=.012,rot=(0,0,0),segments=4):
        x,y,z=(v/2 for v in size)
        item=mesh(name,[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)],
                  [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat,group)
        item.location=pos
        item.rotation_euler=rot
        if edge_width:
            bevel=item.modifiers.new("Softened edges","BEVEL")
            bevel.width=edge_width
            bevel.segments=segments
            item.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
        return item

    def lathe(name,pos,profile,mat,group,sides=48,cap=True):
        verts=[]
        for r,z in profile:
            for i in range(sides):
                a=math.tau*i/sides
                verts.append((r*math.cos(a),r*math.sin(a),z))
        faces=[]
        for row in range(len(profile)-1):
            for i in range(sides):
                j=(i+1)%sides
                faces.append((row*sides+i,row*sides+j,(row+1)*sides+j,(row+1)*sides+i))
        smooth_count=len(faces)
        if cap:
            faces.extend([tuple(reversed(range(sides))),tuple((len(profile)-1)*sides+i for i in range(sides))])
        item=mesh(name,verts,faces,mat,group)
        item.location=pos
        for poly in item.data.polygons:
            poly.use_smooth=poly.index<smooth_count
        return item

    def oval(name,pos,scale,mat,group,rotation=(0,0,0)):
        bm=bmesh.new()
        bmesh.ops.create_uvsphere(bm,u_segments=20,v_segments=12,radius=1,
                    matrix=Matrix.Diagonal((*scale,1)))
        data=bpy.data.meshes.new(name)
        bm.to_mesh(data)
        bm.free()
        for poly in data.polygons:
            poly.use_smooth=True
        item=obj(name,data,group,mat)
        item.location=pos
        item.rotation_euler=rotation
        return item

    def rod(name,points,radius,mat,group):
        data=bpy.data.curves.new(name,"CURVE")
        data.dimensions="3D"
        data.bevel_depth=radius
        data.bevel_resolution=3
        data.use_fill_caps=True
        spline=data.splines.new("POLY")
        spline.points.add(len(points)-1)
        spline.points.foreach_set("co",[value for x,y,z in points for value in (x,y,z,1)])
        return obj(name,data,group,mat)

    furniture=plan["furniture"]
    def place(key,x,y,z):
        fixture=furniture[key]
        cx,cy=fixture["center"]
        a=math.radians(fixture["rotation"])
        return cx+x*math.cos(a)-y*math.sin(a), cy+x*math.sin(a)+y*math.cos(a), z

    def fixture_box(key,name,position,size,mat,group,rounding=.012,tilt_x=0,tilt_y=0,turn=0):
        a=math.radians(furniture[key]["rotation"])
        return box(name,place(key,*position),size,mat,group,rounding,(tilt_x,tilt_y,a+turn))

    room=plan["room"]
    w,d,H,t=(room[k] for k in ("width","depth","wall_height","wall_thickness"))
    half_w,half_d=w/2,d/2
    win=plan["window"]
    door=plan["door"]
    wx0,wx1=win["start"],win["end"]
    wz0,wz1=win["sill"],win["head"]
    dy0,dy1,dz=door["start"],door["end"],door["height"]
    y_back=half_d+t/2
    x_right=half_w+t/2

    box("Floor slab • dark cutaway edge",(t/2,t/2,-.19),(w+t+.09,d+t+.09,.31),foundation,"Architecture",.040)
    box("Floor slab • oak subfloor",(t/2,t/2,-.031),(w+t+.03,d+t+.03,.071),oak,"Architecture",.018)
    # Alternating long floorboards, clipped to the exact room footprint.
    plank_width=.203
    x=-half_w+.008
    col=0
    while x<half_w-.011:
        board_w=min(plank_width,half_w-.008-x)
        y=-half_d+.012
        first=.34+(col%5)*.277
        while y<half_d-.012:
            board_d=min(first,half_d-.012-y)
            if board_d>.012:
                box("Smoked oak floorboard",(x+board_w/2,y+board_d/2,.009),(board_w-.003,board_d-.004,.025),
                    rng.choice(floor_materials),"Architecture",.003,segments=2)
            y+=board_d+.004
            first=1.46
        x+=board_w+.003
        col+=1

    def back(name,x0,x1,z0,z1):
        item=box(name,((x0+x1)/2,y_back,(z0+z1)/2),(x1-x0,t,z1-z0),sage,"Architecture",.010)
        return item

    def right(name,y0,y1,z0,z1):
        return box(name,(x_right,(y0+y1)/2,(z0+z1)/2),(t,y1-y0,z1-z0),plaster,"Architecture",.010)

    back("Back wall • left of window",-half_w,wx0,.022,H)
    back("Back wall • right of window",wx1,half_w+t,.022,H)
    back("Back wall • below window",wx0,wx1,.022,wz0)
    back("Back wall • window header",wx0,wx1,wz1,H)
    right("Right wall • entrance return",-half_d,dy0,.022,H)
    right("Right wall • shelving side",dy1,half_d,.022,H)
    right("Right wall • door header",dy0,dy1,dz,H)
    for x in (-half_w,half_w+t-.01):
        box("Visible cutaway end",(x,y_back,H/2),(.039,t+.018,H),edge,"Architecture",.009)
    box("Back cutaway wall cap",(t/2,y_back,H+.018),(w+t+.04,t+.044,.046),edge,"Architecture",.010)
    box("Right cutaway wall cap",(x_right,0,H+.018),(t+.043,d+.036,.046),edge,"Architecture",.010)
    box("Front cutaway wall edge",(x_right,-half_d+.011,H/2),(t+.023,.038,H),edge,"Architecture",.009)
    box("Back wall • skirting",(0,half_d-.036,.094),(w,.058,.142),edge,"Architecture",.012)
    for a,b in ((-half_d,dy0),(dy1,half_d)):
        box("Side wall • skirting",(half_w-.038,(a+b)/2,.094),(.059,b-a,.142),edge,"Architecture",.012)

    # Deep oak window reveal, slim mullions, clear glass, and linen curtain panels.
    cx=(wx0+wx1)/2
    for z in (wz0+.035,wz1-.035):
        box("Window • horizontal frame",(cx,y_back,z),(wx1-wx0,.198,.072),oak,"Architecture",.010)
    for x in (wx0+.035,cx,wx1-.035):
        box("Window • vertical mullion",(x,y_back,(wz0+wz1)/2),(.074,.183,wz1-wz0-.04),oak,"Architecture",.009)
    box("Window • cross rail",(cx,y_back,wz0+.50),(wx1-wx0-.093,.143,.048),oak,"Architecture",.008)
    for x0,x1 in ((wx0+.073,cx-.037),(cx+.037,wx1-.073)):
        box("Window • clear pane",((x0+x1)/2,y_back+.020,(wz0+wz1)/2),(x1-x0,.012,wz1-wz0-.14),glass,"Architecture",0)
    box("Window • oak sill",(cx,half_d-.01,wz0+.014),(wx1-wx0+.20,.343,.066),oak,"Architecture",.016)

    for low,high in ((wx0-.265,wx0+.16),(wx1-.148,wx1+.283)):
        verts=[]
        columns,rows=36,16
        for r in range(rows+1):
            f=r/rows
            for i in range(columns+1):
                u=i/columns
                x=low+(high-low)*u+.035*f*math.sin(u*math.pi)
                y=half_d-.184+.053*(.82+.18*f)*math.sin(u*math.tau*4.65+.14*f)
                z=2.55-f*2.29+.021*f**5*math.sin(u*math.tau*4.65)
                verts.append((x,y,z))
        faces=[]
        for j in range(rows):
            for i in range(columns):
                p=j*(columns+1)+i
                q=p+columns+1
                faces.append((p,p+1,q+1,q))
        panel=mesh("Curtain • pleated linen",verts,faces,curtain,"Architecture")
        for poly in panel.data.polygons:
            poly.use_smooth=True
        shell=panel.modifiers.new("Hem thickness","SOLIDIFY")
        shell.thickness=.006
    rod("Curtain • brass rail",[(wx0-.35,half_d-.176,2.585),(wx1+.35,half_d-.176,2.585)],.017,brass,"Architecture")
    for x in (wx0-.354,wx1+.354):
        oval("Curtain rail • finial",(x,half_d-.176,2.585),(.037,.031,.031),brass,"Architecture")

    for y in (dy0,dy1):
        box("Door • oak jamb",(x_right,y,dz/2),(.214,.052,dz),oak,"Architecture",.008)
        box("Door • interior casing",(half_w-.022,y-.007,dz/2),(.058,.076,dz+.063),edge,"Architecture",.009)
    box("Door • oak lintel",(x_right,(dy0+dy1)/2,dz),(.216,dy1-dy0+.063,.057),oak,"Architecture",.009)
    box("Door • threshold",(half_w-.031,(dy0+dy1)/2,.032),(.259,dy1-dy0,.026),walnut,"Architecture",.006)
    hinge=obj("Door • open leaf pivot",None,"Architecture")
    hinge.empty_display_size=.13
    hinge.location=(half_w-.022,dy1-.033,0)
    hinge.rotation_euler.z=math.radians(door["open_degrees"])
    leaf_width=dy1-dy0-.075
    leaf=box("Door • oak slab",(0,-leaf_width/2,dz/2),(.050,leaf_width,dz-.091),oak,"Architecture",.019)
    leaf.parent=hinge
    inset=box("Door • recessed panel",(-.026,-leaf_width/2,1.12),(.008,leaf_width-.18,1.48),walnut,"Architecture",.014)
    inset.parent=hinge
    for direction in (-1,1):
        plate=box("Door • brass lock plate",(direction*.031,-leaf_width+.131,1.025),(.019,.058,.161),brass,"Architecture",.017)
        plate.parent=hinge
        handle=rod("Door • brass lever",[(direction*.038,-leaf_width+.119,1.054),(direction*.075,-leaf_width+.119,1.054),
                 (direction*.077,-leaf_width+.025,1.054)],.018,brass,"Architecture")
        handle.parent=hinge

    # Living area. All furniture anchors and footprints come from layout.json.
    rw,rd=furniture["rug"]["size"]
    fixture_box("rug","Living rug • flax ground",(0,0,.043),(rw,rd,.039),carpet,"Living area",.024)
    for s in (-1,1):
        for delta,width,mat in ((.093,.026,rug_line),(.133,.013,rug_line),(.180,.019,rug_ochre)):
            fixture_box("rug","Living rug • woven border",(s*(rw/2-delta),0,.063),(width,rd-2*delta,.004),mat,"Living area",.001)
            fixture_box("rug","Living rug • woven border",(0,s*(rd/2-delta),.063),(rw-2*delta,width,.004),mat,"Living area",.001)
        for i in range(47):
            x=-rw/2+.048+i*(rw-.096)/46
            y=s*rd/2
            rod("Rug • fringe",[place("rug",x,y,.040),place("rug",x+rng.uniform(-.014,.014),y+s*rng.uniform(.033,.067),.030)],.0025,cream,"Living area")

    sw,sd=furniture["sofa"]["size"]
    fixture_box("sofa","Sofa • walnut platform",(0,0,.200),(sw-.105,sd-.072,.136),walnut,"Living area",.026)
    for x in (-sw/2+.166,sw/2-.166):
        for y in (-sd/2+.119,sd/2-.118):
            fixture_box("sofa","Sofa • tapered leg",(x,y,.112),(.060,.064,.174),walnut,"Living area",.013,tilt_x=.09,tilt_y=-.08 if x<0 else .08)
    fixture_box("sofa","Sofa • upholstered frame",(0,0,.345),(sw,sd,.267),rust,"Living area",.090)
    fixture_box("sofa","Sofa • padded back",(0,sd/2-.101,.650),(sw-.12,.227,.584),rust,"Living area",.105,tilt_x=.105)
    for sign in (-1,1):
        fixture_box("sofa","Sofa • rolled arm",(sign*(sw/2-.095),-.021,.554),(.203,sd-.027,.256),rust,"Living area",.091)
    seat_width=(sw-.40)/3
    for i in (-1,0,1):
        fixture_box("sofa","Sofa • loose seat cushion",(i*seat_width,-.113,.492),(seat_width-.013,.602,.168),rust_lighter,"Living area",.073)
        fixture_box("sofa","Sofa • loose back cushion",(i*seat_width,.229,.707),(seat_width-.018,.194,.434),rust_lighter,"Living area",.082,tilt_x=.164)
    for x,y,z,mat,angle in ((-.672,.105,.717,cream,-.29),(-.365,.132,.703,mustard,.09),(.655,.114,.722,indigo,.23)):
        fixture_box("sofa","Sofa • linen pillow",(x,y,z),(.331,.166,.340),mat,"Living area",.081,tilt_x=.31,tilt_y=angle,turn=angle*.43)

    tw,td=furniture["coffee_table"]["size"]
    fixture_box("coffee_table","Coffee table • rounded walnut top",(0,0,.449),(tw,td,.093),walnut,"Living area",.045)
    for x in (-.213,.213):
        for y in (-.363,.363):
            fixture_box("coffee_table","Coffee table • angled leg",(x,y,.252),(.064,.060,.371),walnut,"Living area",.012,tilt_x=.12*(1 if y>0 else -1),tilt_y=.16*(1 if x<0 else -1))
    for name,pos,size,mat,angle in (
        ("Large design book",(-.111,-.177,.515),(.282,.225,.035),indigo,-.17),
        ("Book • page block",(-.111,-.177,.515),(.272,.207,.023),paper,-.17),
        ("Pocket paperback",(-.143,-.148,.545),(.166,.132,.025),mustard,.19),
    ):
        fixture_box("coffee_table",name,pos,size,mat,"Living area",.004,turn=angle)

    def mug(key,x,y,z,mat,group):
        at=place(key,x,y,z)
        profile=[(.037,0),(.047,.006),(.052,.067),(.050,.073),(.044,.071),(.042,.027),(.032,.021)]
        lathe("Ceramic mug",at,profile,mat,group,sides=32)
        lathe("Tea in mug",at,[(.041,.057),(.041,.059)],walnut,group,sides=32)
        rod("Mug • loop handle",[place(key,x+.046+.034*math.sin(math.pi*i/16),y,z+.038+.023*math.cos(math.pi*i/16))
               for i in range(17)],.009,mat,group)

    mug("coffee_table",.151,.232,.495,ceramics,"Living area")
    bowl_pos=place("coffee_table",-.092,.268,.496)
    lathe("Shallow terracotta catchall",bowl_pos,[(.052,0),(.083,.009),(.107,.034),(.103,.040),(.082,.022),(.047,.012)],
          pot_mat,"Living area",sides=36)

    def chair(key,mat,group,scale=1):
        size=furniture[key]["size"]
        width,depth=size
        seat_z=.45
        for x in (-width*.37,width*.37):
            for y in (-depth*.33,depth*.31):
                fixture_box(key,"Chair • splayed oak leg",(x,y,.245),(.050*scale,.050*scale,.403),oak,group,.010,tilt_x=.13,tilt_y=.10)
        fixture_box(key,"Chair • oak seat frame",(0,-.040,.444),(width-.044,depth*.83,.094),oak,group,.029)
        fixture_box(key,"Chair • seat cushion",(0,-.090,seat_z+.092),(width-.15,depth*.73,.128),mat,group,.052,tilt_x=.08)
        for x in (-width*.41,width*.41):
            fixture_box(key,"Chair • rear upright",(x,depth*.34,.652),(.047,.058,.531),oak,group,.015,tilt_x=.14)
        fixture_box(key,"Chair • padded back",(0,depth*.32,.770),(width-.099,.148,.427*scale),mat,group,.055,tilt_x=.22)
        if key=="lounge_chair":
            for side in (-1,1):
                fixture_box(key,"Lounge chair • oak arm",(side*(width/2-.043),-.022,.661),(.076,depth*.79,.056),oak,group,.019,tilt_x=.09)
                fixture_box(key,"Lounge chair • arm support",(side*(width/2-.046),-depth*.31,.546),(.050,.052,.232),oak,group,.012)

    chair("lounge_chair",olive,"Living area")
    st=furniture["side_table"]["size"][0]
    lathe("Side table • round oak top",place("side_table",0,0,.494),[(st/2-.012,-.035),(st/2,-.022),(st/2,.016),(st/2-.013,.033)],oak,"Living area")
    lathe("Side table • black pedestal",place("side_table",0,0,.04),[(.146,0),(.154,.025),(.051,.061),(.039,.405),(.087,.425)],black,"Living area")
    mug("side_table",-.054,0,.525,mustard,"Living area")

    # Desk below the window with books, a laptop, and a task lamp.
    desk_w,desk_d=furniture["desk"]["size"]
    fixture_box("desk","Writing desk • oak top",(0,0,.777),(desk_w,desk_d,.073),oak,"Workspace",.033)
    for x in (-desk_w/2+.101,desk_w/2-.101):
        for y in (-desk_d/2+.074,desk_d/2-.074):
            fixture_box("desk","Writing desk • tapered leg",(x,y,.395),(.056,.063,.727),walnut,"Workspace",.016,tilt_x=.056,tilt_y=.044)
    fixture_box("desk","Desk • shallow drawer",(-.376,-.035,.701),(.541,.439,.101),walnut,"Workspace",.018)
    fixture_box("desk","Desk • brass drawer pull",(-.376,-.262,.705),(.165,.022,.034),brass,"Workspace",.010)
    chair("desk_chair",indigo,"Workspace",.86)
    fixture_box("desk","Laptop • keyboard deck",(.093,-.012,.823),(.377,.268,.023),black,"Workspace",.013,turn=.12)
    fixture_box("desk","Laptop • keyboard plate",(.093,-.043,.838),(.291,.120,.008),foundation,"Workspace",.006,turn=.12)
    fixture_box("desk","Laptop • open lid",(.076,.134,.950),(.374,.017,.242),black,"Workspace",.012,tilt_x=-.224,turn=.12)
    fixture_box("desk","Laptop • display",(.077,.119,.951),(.339,.007,.213),screen,"Workspace",.009,tilt_x=-.224,turn=.12)
    for row in range(3):
        for column in range(10):
            fixture_box("desk","Laptop • key",(-.024+column*.024,-.006-row*.031,.844),(.018,.018,.004),
                        ink if column%3 else black,"Workspace",.001,turn=.12)
    fixture_box("desk","Desk • open notebook",(-.451,-.047,.832),(.285,.221,.019),indigo,"Workspace",.008,turn=-.20)
    for side in (-1,1):
        fixture_box("desk","Desk • notebook pages",(-.453+side*.065,-.047,.844),(.126,.190,.013),paper,"Workspace",.004,turn=-.20)
    rod("Desk • pencil",[place("desk",-.55,-.13,.860),place("desk",-.38,-.105,.860)],.008,mustard,"Workspace")
    mug("desk",.453,.099,.817,ceramics,"Workspace")

    dx,dy,_=place("desk",-.560,.125,0)
    lathe("Task lamp • weighted base",(dx,dy,.815),[(.091,0),(.100,.014),(.094,.036)],brass,"Workspace")
    rod("Task lamp • angled arm",[(dx,dy,.846),(dx-.041,dy,.98),(dx-.025,dy,1.197),(dx+.120,dy-.07,1.19)],.016,brass,"Workspace")
    shade=lathe("Task lamp • enamel shade",(dx+.131,dy-.092,1.167),[(.116,-.056),(.111,-.046),(.067,.045),(.043,.057)],olive,"Workspace",cap=False)
    shade.rotation_euler.x=-.34
    oval("Task lamp • diffuser",(dx+.138,dy-.11,1.133),(.071,.065,.018),fixture_glow,"Workspace")

    # Tall shelving and small objects from the same plan.
    bw,bd=furniture["shelves"]["size"]
    shelf_height=1.88
    fixture_box("shelves","Bookcase • back",(0,bd/2,.989),(bw,.034,shelf_height),walnut,"Shelving and decor",.008)
    for s in (-1,1):
        fixture_box("shelves","Bookcase • outer side",(s*(bw/2-.018),0,.988),(.043,bd,shelf_height),oak,"Shelving and decor",.009)
    levels=(.093,.478,.858,1.248,1.628,1.922)
    for height in levels:
        fixture_box("shelves","Bookcase • oak shelf",(0,0,height),(bw,bd,.046),oak,"Shelving and decor",.013)
    for row,level in enumerate(levels[:-1]):
        left=-.504
        for i in range(8 if row!=3 else 5):
            bookw=rng.uniform(.050,.091)
            bookh=rng.uniform(.165,.298)
            if left+bookw>.455:
                break
            x=left+bookw/2
            depth=rng.uniform(.132,.219)
            fixture_box("shelves","Book • cloth cover",(x,-.064,level+.026+bookh/2),(bookw,depth,bookh),
                        rng.choice(book_mats),"Shelving and decor",.006,tilt_y=rng.uniform(-.035,.035))
            fixture_box("shelves","Book • exposed pages",(x,-.064,level+.026+bookh),(.75*bookw,depth-.019,.006),
                        paper,"Shelving and decor",.002)
            left+=bookw+.015
    for x,level,height,mat in ((.354,1.248,.211,pot_mat),(.277,1.628,.179,ceramics)):
        a=place("shelves",x,-.061,level+.027)
        lathe("Shelf • hand-thrown vase",a,[(.055,0),(.061,.023),(.077,height*.46),(.059,height*.72),(.031,height),(.021,height),(.027,height*.81)],mat,"Shelving and decor",sides=28)

    # Floor lamp, plant and artwork soften the architectural lines.
    lx,ly,_=place("lamp",0,0,0)
    lathe("Floor lamp • circular base",(lx,ly,.026),[(.18,0),(.191,.016),(.183,.048),(.154,.056)],black,"Shelving and decor")
    rod("Floor lamp • vertical stem",[(lx,ly,.068),(lx,ly,1.505),(lx+.064,ly,1.697)],.016,brass,"Shelving and decor")
    lathe("Floor lamp • linen shade",(lx+.064,ly,1.649),[(.236,0),(.232,.014),(.151,.299),(.148,.306),(.142,.300),(.224,.012),(.228,0)],
          cream,"Shelving and decor",cap=False)
    lathe("Floor lamp • warm diffuser",(lx+.064,ly,1.662),[(.206,-.008),(.210,.006),(.202,.011)],fixture_glow,"Shelving and decor")

    px,py,_=place("plant",0,0,0)
    lathe("Plant • ribbed terracotta pot",(px,py,.025),[(.142,0),(.151,.022),(.186,.265),(.190,.291),(.172,.296),(.169,.267)],
          pot_mat,"Shelving and decor")
    lathe("Plant • soil",(px,py,.289),[(.168,0),(.172,.015)],soil,"Shelving and decor")
    for i in range(14):
        angle=2.399*i
        rise=rng.uniform(.55,1.22)
        span=rng.uniform(.20,.38)
        stem_top=Vector((px+math.cos(angle)*span,py+math.sin(angle)*span,rise))
        rod("Plant • stem",[(px,py,.301),(px+math.cos(angle)*span*.46,py+math.sin(angle)*span*.46,.43+(rise-.43)*.58),
            stem_top],.006,leaf_mats[0],"Shelving and decor")
        size=rng.uniform(.105,.167)
        oval("Plant • carved leaf",stem_top,(size,size*.50,.014),leaf_mats[i%3],"Shelving and decor",
             (rng.uniform(-.36,.40),rng.uniform(-.36,.40),angle))

    def art(name, y, z, width, height, variant):
        face_x=half_w-.060
        box(name+" • walnut frame",(face_x,y,z),(.087,width,height),walnut,"Shelving and decor",.014)
        box(name+" • matte paper",(face_x-.048,y,z),(.012,width-.084,height-.084),paper,"Shelving and decor",.007)
        for dy,dz,wy,wz,mat in variant:
            if mat==ink:
                box(name+" • printed line",(face_x-.057,y+dy,z+dz),(.007,wy,wz),mat,"Shelving and decor",.002)
            else:
                oval(name+" • ink shape",(face_x-.061,y+dy,z+dz),(.006,wy/2,wz/2),mat,"Shelving and decor")

    art("Abstract landscape print",.125,1.708,.505,.658,
        ((.03,.068,.225,.187,mustard),(-.014,-.055,.337,.176,indigo),(.005,-.165,.251,.019,ink)))
    art("Botanical study print",.760,2.198,.344,.439,
        ((.063,.038,.116,.114,olive),(-.041,.018,.123,.118,indigo),(.004,-.036,.017,.222,ink)))

    box("Seamless studio floor",(0,0,-.387),(200,200,.10),exterior,"Lighting and cameras",0)
    def light(name,position,target,energy,color,size,shape="DISK",height=None):
        data=bpy.data.lights.new(name,"AREA")
        data.energy,data.color,data.shape,data.size=energy,color,shape,size
        if height is not None:
            data.size_y=height
        lamp=obj(name,data,"Lighting and cameras")
        lamp.location=position
        lamp.rotation_euler=(Vector(target)-lamp.location).to_track_quat("-Z","Y").to_euler()

    light("Window • broad daylight",(cx,4.27,2.72),(-.22,.35,.75),900,(.82,.91,1),3.05,"RECTANGLE",1.9)
    light("Studio • high softbox",(-3.1,-3.8,6.95),(0,0,.8),1230,(1,.83,.65),5.9)
    light("Studio • soft cool return",(1.3,-5.7,4.1),(0,.5,1.15),420,(.70,.85,1),4.9)
    light("Window • evening warmth",(-1.8,5.15,5.6),(.42,.72,.12),1720,(1,.77,.49),2.1,"RECTANGLE",1.0)
    practical=bpy.data.lights.new("Floor lamp • warm practical","POINT")
    practical.energy=16
    practical.color=(1,.63,.32)
    practical.shadow_soft_size=.16
    obj("Floor lamp • warm practical",practical,"Lighting and cameras").location=(lx+.064,ly,1.60)
    world=bpy.data.worlds.new("Late afternoon")
    world.use_nodes=True
    bg=next(node for node in world.node_tree.nodes if node.type=="BACKGROUND")
    bg.inputs["Color"].default_value=(.25,.34,.43,1)
    bg.inputs["Strength"].default_value=.35
    scene.world=world

    def camera(name,pos,target,lens=None,ortho=None):
        data=bpy.data.cameras.new(name)
        if ortho:
            data.type="ORTHO"
            data.ortho_scale=ortho
        else:
            data.lens=lens
        data.clip_start=.045
        camera=obj(name,data,"Lighting and cameras")
        camera.location=pos
        camera.rotation_euler=(Vector(target)-camera.location).to_track_quat("-Z","Y").to_euler()
        return camera

    scene.camera=camera("Cutaway camera",(-7.84,-9.30,7.55),(0,.08,1.08),ortho=8.07)
    camera("Interior camera",(-2.38,-1.72,1.62),(.67,.84,1.25),lens=25)
    camera("Desk camera",(1.26,-1.03,1.55),(.43,1.60,1.21),lens=35)
    configure_cycles(scene)
    scene.cycles.samples=56
    scene.cycles.max_bounces=7
    scene.render.resolution_x=1200
    scene.render.resolution_y=1040
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format="PNG"
    scene.unit_settings.system="METRIC"
    scene.view_settings.view_transform="AgX"
    return scene


def save_scene(output):
    output=Path(output).expanduser().resolve()
    if output.suffix.lower()!=".blend":
        raise ValueError("Choose an output filename ending in .blend.")
    if output.exists():
        raise FileExistsError(output)
    output.parent.mkdir(parents=True,exist_ok=True)
    plan=json.loads((HERE/"layout.json").read_text(encoding="utf-8-sig"))
    scene=build_scene(plan)
    window=bpy.context.window
    window.scene=scene
    for area in window.screen.areas:
        if area.type=="VIEW_3D":
            space=area.spaces.active
            space.shading.color_type="MATERIAL"
            space.overlay.show_overlays=False
            space.region_3d.view_perspective="CAMERA"
            space.region_3d.view_camera_zoom=1
    scene.render.filepath="//"+output.with_suffix(".png").name
    bpy.ops.wm.save_as_mainfile(filepath=str(output),compress=True)
    print(f"Saved {scene.name} with {len(scene.objects)} objects to {output}")


if __name__=="__main__":
    save_scene(os.environ.get("ROOM_SKETCH_OUTPUT",DEFAULT_OUTPUT))
