"""Build and animate Santa's Emergency Landing."""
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
DEFAULT_OUTPUT = ROOT / "scenes/santas-emergency-landing/santas-emergency-landing-generated.blend"
HERO, RELEASE, SETTLED, END = 46, 68, 109, 144


def build_scene():
    rng = random.Random(110)
    scene = bpy.data.scenes.new("Santa's Emergency Landing")
    groups = {}
    titles = ("Snowbound hillside", "Spruce trees", "Sleigh and cargo", "Santa and shovel", "Reindeer", "Flurries", "Studio")
    for code, name in zip(("hill", "tree", "sled", "santa", "deer", "fx", "studio"), titles):
        groups[code] = bpy.data.collections.new(name)
        scene.collection.children.link(groups[code])

    def material(name, color, rough=.48, metal=0, texture=0, glow=0):
        mat = bpy.data.materials.new(name)
        mat.diffuse_color = (*color, 1)
        mat.use_nodes = True
        nodes, links = mat.node_tree.nodes, mat.node_tree.links
        shader = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
        for key, value in (("Base Color", (*color, 1)), ("Roughness", rough), ("Metallic", metal)):
            shader.inputs[key].default_value = value
        if texture:
            coord = nodes.new("ShaderNodeTexCoord")
            noise = nodes.new("ShaderNodeTexNoise")
            noise.inputs["Scale"].default_value = texture
            bump = nodes.new("ShaderNodeBump")
            bump.inputs["Strength"].default_value = .20
            bump.inputs["Distance"].default_value = .017
            links.new(coord.outputs["Object"], noise.inputs["Vector"])
            links.new(noise.outputs["Fac"], bump.inputs["Height"])
            links.new(bump.outputs["Normal"], shader.inputs["Normal"])
        if glow:
            shader.inputs["Emission Color"].default_value = (*color, 1)
            shader.inputs["Emission Strength"].default_value = glow
        return mat

    snow = material("Snow • icy powder", (.84,.915,.98), .72, texture=46)
    fresh = material("Snow • fresh white", (.94,.97,1), .61, texture=59)
    ice = material("Base • exposed ice", (.12,.30,.41), .39, .14, 18)
    navy = material("Base • midnight enamel", (.025,.073,.112), .33, .34)
    ground = material("Studio • dusk", (.025,.071,.095), .78)
    tracks = material("Tracks • compacted snow", (.60,.76,.86), .75, texture=42)
    pine = [material(f"Spruce {i+1}", c, .65, texture=26) for i,c in enumerate(((.032,.139,.133),(.044,.183,.155),(.065,.226,.188)))]
    bark = material("Spruce • bark", (.119,.073,.044), .79, texture=29)
    lacquer = material("Sleigh • red lacquer", (.56,.049,.037), .27, .18, 42)
    inset = material("Sleigh • oxblood inset", (.27,.024,.025), .38)
    gold = material("Sleigh • brass", (.67,.361,.085), .30, .74)
    green = material("Sleigh • green leather", (.052,.156,.112), .63, texture=64)
    wood = material("Sleigh • walnut", (.198,.079,.034), .49, texture=27)
    red = material("Santa • scarlet wool", (.67,.041,.027), .71, texture=93)
    dark_red = material("Santa • dark red wool", (.38,.035,.033), .69, texture=84)
    fur = material("Santa • ivory fur", (.93,.858,.695), .74, texture=97)
    skin = material("Santa • peach", (.73,.324,.199), .56)
    blush = material("Santa • rosy cheeks", (.64,.160,.101), .63)
    soot = material("Boots and hardware • charcoal", (.022,.027,.031), .53)
    eyes = material("Eyes • espresso", (.031,.017,.013), .24)
    velvet = material("Sack • red velvet", (.30,.027,.042), .77, texture=78)
    deer = material("Reindeer • caramel coat", (.474,.226,.095), .68, texture=87)
    deer_light = material("Reindeer • cream coat", (.762,.536,.310), .69, texture=68)
    deer_dark = material("Reindeer • dark hooves", (.153,.071,.040), .58)
    antler = material("Reindeer • ochre antlers", (.486,.297,.149), .62, texture=37)
    paper = [material("Gift • "+n,c,.61,texture=88) for n,c in (("ruby",(.50,.061,.081)),("jade",(.066,.29,.226)),("ochre",(.77,.38,.079)),("ivory",(.75,.671,.51)),("indigo",(.081,.176,.307)))]
    ribbon = [gold, red, fur, green]
    steel = material("Shovel • frosted steel", (.354,.47,.54), .36, .69)
    lamp_glow = material("Lantern • amber light", (1,.51,.137), .34, glow=5)
    flake = material("Snowflakes • icy white", (.83,.925,1), .46, glow=.13)

    def obj(name,data,group,mat=None,parent=None):
        item=bpy.data.objects.new(name,data)
        groups[group].objects.link(item)
        item.parent=parent
        if mat is not None:
            data.materials.append(mat)
        return item

    def mesh(name,v,f,group,mat,parent=None):
        data=bpy.data.meshes.new(name)
        data.from_pydata(v,[],f)
        data.update()
        return obj(name,data,group,mat,parent)

    def soften(item,amount):
        if amount:
            mod=item.modifiers.new("Rounded edges","BEVEL")
            mod.width=amount
            mod.segments=4
            item.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
        return item

    def box(name,pos,size,mat,group,edge=.015,rot=(0,0,0),parent=None):
        x,y,z=(k/2 for k in size)
        v=[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
        f=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
        item=mesh(name,v,f,group,mat,parent)
        item.location,item.rotation_euler=pos,rot
        return soften(item,edge)

    def ellipsoids(name,entries,mat,group,parent=None,detail=16):
        bm=bmesh.new()
        for pos,scale in entries:
            matrix=Matrix.Translation(Vector(pos)) @ Matrix.Diagonal((*scale,1))
            bmesh.ops.create_uvsphere(bm,u_segments=detail,v_segments=max(5,detail//2),radius=1,matrix=matrix)
        data=bpy.data.meshes.new(name)
        bm.to_mesh(data)
        bm.free()
        for poly in data.polygons:
            poly.use_smooth=True
        return obj(name,data,group,mat,parent)

    def oval(name,pos,scale,mat,group,parent=None,rot=(0,0,0)):
        item=ellipsoids(name,[((0,0,0),scale)],mat,group,parent,22)
        item.location,item.rotation_euler=pos,rot
        return item

    def capsule(name,a,b,r,mat,group,parent=None):
        a,b=Vector(a),Vector(b)
        item=oval(name,(a+b)/2,(r,r,(b-a).length/2+r*.42),mat,group,parent)
        item.rotation_euler=(b-a).to_track_quat("Z","Y").to_euler()
        return item

    def rounded(points,amount):
        pts=[Vector(p) for p in points]
        result=[pts[0]]
        for a,b,c in zip(pts,pts[1:],pts[2:]):
            first,last=a-b,c-b
            d=min(amount,first.length*.4,last.length*.4)
            p,q=b+first.normalized()*d,b+last.normalized()*d
            result.extend(p*(1-t)**2+2*b*t*(1-t)+q*t*t for t in (i/6 for i in range(7)))
        return result+[pts[-1]]

    def tube(name,points,radius,mat,group,parent=None):
        data=bpy.data.curves.new(name,"CURVE")
        data.dimensions,data.bevel_depth,data.bevel_resolution="3D",radius,3
        data.use_fill_caps=True
        spline=data.splines.new("POLY")
        spline.points.add(len(points)-1)
        spline.points.foreach_set("co",[item for x,y,z in points for item in (x,y,z,1)])
        return obj(name,data,group,mat,parent)

    def pivot(name,pos,group,parent=None,rot=(0,0,0)):
        item=obj(name,None,group,parent=parent)
        item.empty_display_size=.10
        item.location,item.rotation_euler=pos,rot
        return item

    def lathe(name,pos,profile,mat,group,sides=42,wobble=0,scale=(1,1),parent=None):
        verts=[]
        for k,(r,z) in enumerate(profile):
            for i in range(sides):
                a=math.tau*i/sides
                rr=r*(1+wobble*(.58*math.sin(5*a+k*.47)+.28*math.cos(9*a-k*.79)))
                verts.append((scale[0]*rr*math.cos(a),scale[1]*rr*math.sin(a),z))
        faces=[]
        for row in range(len(profile)-1):
            for i in range(sides):
                j=(i+1)%sides
                faces.append((row*sides+i,row*sides+j,(row+1)*sides+j,(row+1)*sides+i))
        count=len(faces)
        faces.extend([tuple(reversed(range(sides))),tuple(range((len(profile)-1)*sides,len(profile)*sides))])
        item=mesh(name,verts,faces,group,mat,parent)
        item.location=pos
        for poly in item.data.polygons:
            poly.use_smooth=poly.index<count
        return item

    def key(item,field,frame,value):
        setattr(item,field,value)
        item.keyframe_insert(data_path=field,frame=frame)

    def hill(x,y):
        swell=.37*math.exp(-((x+.68)**2/2.45+(y-.90)**2/.76))
        bank=.22*math.exp(-((x+2.65)**2/1.32+(y-1.43)**2/1.28))
        far=.17*math.exp(-((x-2.69)**2/1.1+(y-1.44)**2/.66))
        waves=.044*math.cos(2.2*x+.44)*math.sin(1.62*y+.3)
        height = .345-.033*x+swell+bank+far+waves-.028*((x/4.40)**2+(y/2.87)**2)**3
        return .236 + .5*(height-.236+math.sqrt((height-.236)**2+.001))

    lathe("Diorama • navy base",(0,0,0),[(.93,.045),(.975,.048),(1.009,.092),(1.01,.143),(1,.187)],navy,"hill",96,scale=(4.42,2.92))
    lathe("Diorama • blue ice edge",(0,0,0),[(1,.166),(1.006,.186),(1.003,.205),(.985,.219)],ice,"hill",96,scale=(4.42,2.92))
    samples,rows=96,25
    verts=[(0,0,hill(0,0))]
    for row in range(1,rows+1):
        for i in range(samples):
            a=math.tau*i/samples
            x,y=4.41*row/rows*math.cos(a),2.90*row/rows*math.sin(a)
            verts.append((x,y,hill(x,y)))
    faces=[(0,1+i,1+(i+1)%samples) for i in range(samples)]
    for row in range(rows-1):
        a,b=1+row*samples,1+(row+1)*samples
        for i in range(samples):
            j=(i+1)%samples
            faces.append((a+i,b+i,b+j,a+j))
    terrain=mesh("Terrain • shaped snowdrift",verts,faces,"hill",snow)
    for poly in terrain.data.polygons:
        poly.use_smooth=True
    terrain.modifiers.new("Snow lip","SOLIDIFY").thickness=.16
    soften(terrain,.023)

    for side in (-1,1):
        line=[]
        for i in range(46):
            t=i/45
            x,y=-3.93+3.34*t,.64-.32*t+side*.425+.055*math.sin(t*4)
            line.append((x,y,hill(x,y)+.009))
        tube("Runner • compressed drag mark",line,.034,tracks,"hill")
        tube("Runner • banked powder",[(x,y+side*.071,z+.010) for x,y,z in line],.035,fresh,"hill")
    feet=[]
    for i in range(7):
        x,y=-2.62+.223*i,-1.67+.128*i+(.072 if i%2 else -.066)
        feet.append(((x,y,hill(x,y)+.004),(.096,.057,.009)))
    ellipsoids("Santa • footprints",feet,tracks,"hill",detail=9)

    for index,(x,y,h,r) in enumerate(((-2.93,1.16,2.34,.58),(-2.18,1.88,2.72,.61),(-3.47,.61,1.53,.37),
                                     (-.91,2.15,1.48,.36),(2.63,1.61,2.05,.51),(3.34,1.02,1.43,.36))):
        z=hill(x,y)-.013
        lathe("Spruce • trunk",(x,y,z),[(.083,0),(.074,.12),(.035,h*.65)],bark,"tree",10)
        for tier,(low,high,width) in enumerate(((.13,.55,1),(.33,.70,.82),(.51,.86,.67),(.67,1,.46))):
            a,b=z+low*h,z+high*h
            f=b-a
            r0=r*width
            needles=lathe("Spruce • drooping branches",(x,y,0),[(.52*r0,a-.015),(r0,a),(.91*r0,a+.19*f),(.66*r0,a+.50*f),(.021,b)],pine[(index+tier)%3],"tree",20,.22)
            cover=lathe("Spruce • snow cap",(x,y,0),[(.89*r0,a+.106*f),(1.055*r0,a+.220*f),(.952*r0,a+.383*f),(.652*r0,a+.664*f),(.021,b+.059)],fresh,"tree",20,.22)
            needles.rotation_euler.z=cover.rotation_euler.z=rng.uniform(0,math.tau)


    def gift(name,pos,size,turn,wrap,tie,parent=None):
        base=pivot(name,pos,"sled",parent,(0,0,turn))
        w,d,h=size
        box(name+" • wrapping",(0,0,h/2),(w,d,h),wrap,"sled",.030,parent=base)
        box(name+" • lid",(0,0,h-.016),(w+.025,d+.025,.064),wrap,"sled",.019,parent=base)
        strip=min(w,d)*.14
        box(name+" • ribbon X",(0,0,h+.020),(w+.019,strip,.019),tie,"sled",.005,parent=base)
        box(name+" • ribbon Y",(0,0,h+.024),(strip,d+.019,.022),tie,"sled",.006,parent=base)
        for sign in (-1,1):
            pts=[(0,0,h+.039),(sign*w*.21,d*.085,h+.142),(sign*w*.27,-d*.08,h+.094),(0,0,h+.038)]
            tube(name+" • bowed ribbon",rounded(pts,.055),.021,tie,"sled",base)
            tube(name+" • ribbon end",rounded([(0,0,h+.043),(sign*w*.1,-d*.1,h+.070),(sign*w*.23,-d*.19,h+.030)],.043),.012,tie,"sled",base)
            box(name+" • side ribbon",(sign*(w/2+.005),0,h*.51),(.012,strip,h*.97),tie,"sled",.003,parent=base)
            box(name+" • end ribbon",(0,sign*(d/2+.005),h*.51),(strip,.012,h*.97),tie,"sled",.003,parent=base)
        return base

    for i,(x,y,w,d,h,turn) in enumerate(((-3.18,-.40,.43,.43,.305,-.46),(-2.38,-1.20,.48,.39,.325,.25),
                                         (-2.29,1.08,.47,.38,.28,-.1),(-1.38,.78,.50,.39,.31,.54),
                                         (-.21,-1.96,.42,.37,.25,-.34),(1.86,1.10,.39,.48,.28,.42))):
        parcel=gift(f"Scattered gift {i+1}",(x,y,hill(x,y)-.019),(w,d,h),turn,paper[i%5],ribbon[i%4])
        parcel.rotation_euler.x=rng.uniform(-.18,.17)
        parcel.rotation_euler.y=rng.uniform(-.17,.20)

    parked,final=Vector((.15,.37,.496)),Vector((1.17,.25,.374))
    sled=pivot("Sleigh • slide root",parked,"sled",rot=(.099,.073,-.118))
    profile=[(-1.45,.28),(-1.49,.81),(-1.36,1.075),(-1.09,.970),(-.86,.735),(-.45,.607),
             (.14,.572),(.57,.62),(1.00,.83),(1.45,.92),(1.52,.76),(1.31,.466),(.86,.283),
             (.20,.244),(-.71,.247),(-1.23,.257)]

    def cheek(name,y,depth,outline,mat):
        half=depth/2
        verts=[(x,y+d,z) for d in (-half,half) for x,z in outline]
        n=len(outline)
        faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]
        faces.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
        return soften(mesh(name,verts,faces,"sled",mat,sled),.039)

    for side in (-1,1):
        y=side*.514
        cheek("Sleigh • shaped side",y,.093,profile,lacquer)
        outline=[(x*.936,.598+(z-.598)*.861) for x,z in profile]
        cheek("Sleigh • inset panel",y+side*.052,.019,outline,inset)
        tube("Sleigh • brass edging",rounded([(x,y+side*.069,z) for x,z in outline+[outline[0]]],.112),.024,gold,"sled",sled)
        runner=[(-1.46,.159),(-1.66,.111),(-1.22,.103),(-.44,.097),(.43,.101),(1.12,.127),(1.50,.207),
                (1.74,.407),(1.82,.589),(1.76,.757),(1.60,.807),(1.48,.732),(1.53,.651)]
        tube("Sleigh • curved brass runner",rounded([(x,y+side*.027,z) for x,z in runner],.171),.044,gold,"sled",sled)
        for x in (-1.10,-.42,.61):
            tube("Sleigh • runner stanchion",[(x-.067,y,.134),(x+.013,y,.316)],.041,gold,"sled",sled)
        trim=[(-.59,.454),(-.41,.500),(-.20,.507),(.07,.456),(.38,.465),(.68,.552),(.85,.662)]
        tube("Sleigh • ornamental scroll",rounded([(x,y+side*.079,z) for x,z in trim],.053),.016,gold,"sled",sled)
    box("Sleigh • wooden floor",(0,0,.295),(2.55,.955,.095),wood,"sled",.042,parent=sled)
    box("Sleigh • rounded front",(1.162,0,.601),(.188,.99,.516),lacquer,"sled",.095,rot=(0,-.247,0),parent=sled)
    box("Sleigh • seat cushion",(.33,0,.607),(.419,.917,.194),green,"sled",.074,parent=sled)
    box("Sleigh • seat back",(.106,0,.787),(.163,.896,.391),green,"sled",.074,rot=(0,.128,0),parent=sled)
    box("Sleigh • rear panel",(-1.291,0,.622),(.129,.935,.650),lacquer,"sled",.075,rot=(0,-.158,0),parent=sled)
    oval("Sleigh • velvet sack",(-.726,.075,.719),(.450,.386,.421),velvet,"sled",sled,rot=(.24,-.29,.16))
    oval("Sleigh • sack neck",(-.593,.056,1.080),(.161,.153,.128),velvet,"sled",sled)
    tube("Sleigh • sack cord",[(-.593+.161*math.cos(i*math.tau/32),.056+.149*math.sin(i*math.tau/32),1.080) for i in range(33)],.017,gold,"sled",sled)
    gift("Sleigh cargo • jade gift",(-.97,-.262,.684),(.35,.33,.303),.43,paper[1],ribbon[0],sled)
    gift("Sleigh cargo • ochre gift",(-.386,-.35,.372),(.34,.30,.27),-.17,paper[2],ribbon[1],sled)
    for f,position,rotation in ((1,parked,(.099,.073,-.118)),(61,parked,(.099,.073,-.118)),
                                (RELEASE,parked,(.072,.068,-.118)),(78,parked.lerp(final,.22),(.052,.055,-.113)),
                                (96,parked.lerp(final,.85),(.018,.039,-.104)),(SETTLED,final,(.082,.049,-.136)),
                                (118,final,(.046,.049,-.12)),(END,final,(.046,.049,-.12))):
        key(sled,"location",f,position)
        key(sled,"rotation_euler",f,rotation)

    sx,sy=-.83,-.83
    santa=pivot("Santa • planted feet",(sx,sy,hill(sx,sy)-.019),"santa",rot=(0,0,.82))
    body=pivot("Santa • hip lean",(0,0,.462),"santa",santa)
    for side in (-1,1):
        oval("Santa • trousers",(side*.159,.035,.298),(.151,.151,.226),dark_red,"santa",santa)
        box("Santa • winter boot",(side*.161,-.061,.124),(.266,.362,.235),soot,"santa",.080,parent=santa)
        box("Santa • boot sole",(side*.161,-.072,.041),(.282,.379,.073),soot,"santa",.026,parent=santa)
        oval("Santa • boot cuff",(side*.161,.004,.247),(.152,.146,.063),fur,"santa",santa)
    oval("Santa • padded wool coat",(0,0,.365),(.358,.289,.451),red,"santa",body)
    oval("Santa • coat hem",(0,.006,.104),(.360,.288,.102),fur,"santa",body)
    lathe("Santa • belt",(0,0,0),[(.344,.285),(.360,.309),(.360,.389),(.344,.405)],soot,"santa",40,scale=(1,.807),parent=body)
    box("Santa • brass buckle",(0,-.294,.348),(.214,.055,.135),gold,"santa",.023,parent=body)
    box("Santa • buckle inset",(0,-.327,.348),(.127,.019,.067),soot,"santa",.011,parent=body)
    box("Santa • buckle pin",(0,-.339,.348),(.074,.011,.019),gold,"santa",.005,parent=body)
    oval("Santa • fur collar",(0,-.007,.733),(.277,.231,.104),fur,"santa",body)
    head=pivot("Santa • head turn",(0,-.019,.858),"santa",body)
    oval("Santa • face",(0,-.001,.096),(.230,.213,.253),skin,"santa",head)
    oval("Santa • snowy beard",(0,-.144,-.036),(.266,.179,.227),fur,"santa",head)
    for i in range(5):
        a=math.pi*i/4
        oval("Santa • beard curl",(.167*math.cos(a),-.244,-.049-.098*math.sin(a)),(.092,.077,.103),fur,"santa",head)
    for side in (-1,1):
        oval("Santa • cheeks",(side*.145,-.158,.090),(.066,.053,.059),blush,"santa",head)
        oval("Santa • eye",(side*.088,-.183,.149),(.026,.018,.029),eyes,"santa",head)
        oval("Santa • eye glint",(side*.083,-.201,.161),(.008,.006,.008),fresh,"santa",head)
        capsule("Santa • eyebrow",(side*.053,-.177,.194),(side*.115,-.167,.202),.019,fur,"santa",head)
        oval("Santa • curled moustache",(side*.081,-.261,.036),(.104,.047,.041),fur,"santa",head,rot=(0,side*.27,0))
    oval("Santa • round nose",(0,-.221,.090),(.077,.073,.058),blush,"santa",head)
    oval("Santa • hat brim",(0,-.009,.237),(.245,.224,.081),fur,"santa",head)
    hat=lathe("Santa • folded pointed hat",(0,0,0),[(.218,.237),(.227,.282),(.195,.385),(.143,.480),(.093,.542),(.046,.579),(.016,.584)],
              red,"santa",32,scale=(1,.93),parent=head)
    for vertex in hat.data.vertices:
        t=max(0,(vertex.co.z-.247)/.34)
        vertex.co.x+=.180*t**1.5
        vertex.co.y+=.034*t
    oval("Santa • pompom",(.185,.029,.578),(.079,.079,.083),fur,"santa",head)

    for side,elbow,wrist in ((-1,(-.363,-.242,.404),(-.067,-.467,.248)),(1,(.348,-.279,.565),(.055,-.414,.459))):
        capsule("Santa • sleeve",(side*.266,-.016,.579),elbow,.119,red,"santa",body)
        capsule("Santa • forearm",elbow,wrist,.098,red,"santa",body)
        oval("Santa • fur glove cuff",wrist,(.107,.095,.087),fur,"santa",body)
        oval("Santa • mitten",(wrist[0]+.036,wrist[1]-.053,wrist[2]-.013),(.107,.078,.083),soot,"santa",body)
    shovel=pivot("Shovel • held by Santa",(.078,-.449,.461),"santa",body,rot=(.084,-.28,.04))
    tube("Shovel • ash shaft",[(0,0,-.921),(0,0,.265)],.031,wood,"santa",shovel)
    tube("Shovel • D grip",rounded([(-.056,0,.209),(-.086,0,.287),(-.064,0,.343),(.065,0,.343),(.088,0,.279),(.050,0,.210)],.035),
         .025,soot,"santa",shovel)
    box("Shovel • steel blade",(0,.021,-.865),(.309,.074,.250),steel,"santa",.049,rot=(.248,0,0),parent=shovel)
    box("Shovel • reinforced edge",(0,.045,-.965),(.275,.040,.039),gold,"santa",.013,parent=shovel)
    for f,angle in ((1,-.010),(20,.089),(35,.159),(46,.057),(55,.101),(66,.220),(75,.248),(83,.128),(105,-.031),(END,.019)):
        key(body,"rotation_euler",f,(angle,.044*math.sin(angle*9),.076*math.sin(angle*5)))
    for f,yaw in ((1,-.02),(55,.06),(78,-.12),(104,.153),(END,.120)):
        key(head,"rotation_euler",f,(.043,yaw*.20,yaw))


    rx,ry=2.48,-1.31
    rz=hill(rx,ry)-.019
    gift("Reindeer's cushion gift",(rx,ry,rz),(.86,.751,.359),-.19,paper[1],ribbon[0])
    animal=pivot("Reindeer • perched on the gift",(rx,ry,rz+.377),"deer",rot=(0,0,-.33))
    oval("Reindeer • seated body",(0,.085,.301),(.288,.383,.339),deer,"deer",animal)
    oval("Reindeer • cream chest",(0,-.175,.344),(.239,.190,.254),deer_light,"deer",animal)
    oval("Reindeer • haunch",(0,.242,.194),(.259,.245,.205),deer,"deer",animal)
    for side in (-1,1):
        oval("Reindeer • tucked hindleg",(side*.231,.154,.143),(.154,.247,.139),deer,"deer",animal)
        oval("Reindeer • rear hoof",(side*.202,-.032,.101),(.102,.129,.076),deer_dark,"deer",animal)
        capsule("Reindeer • folded foreleg",(side*.152,-.166,.309),(side*.157,-.306,.144),.068,deer,"deer",animal)
        oval("Reindeer • front hoof",(side*.156,-.323,.101),(.076,.094,.065),deer_dark,"deer",animal)
    capsule("Reindeer • tufted tail",(0,.399,.289),(0,.512,.369),.060,deer_light,"deer",animal)
    oval("Reindeer • neck",(0,-.168,.500),(.176,.195,.236),deer,"deer",animal)
    lathe("Reindeer • red collar",(0,-.151,.404),[(.179,.014),(.192,.026),(.190,.072),(.176,.079)],dark_red,
          "deer",36,scale=(1,.96),parent=animal)
    oval("Reindeer • brass bell",(0,-.345,.461),(.066,.057,.060),gold,"deer",animal)
    deer_head=pivot("Reindeer • curious head",(0,-.254,.612),"deer",animal)
    oval("Reindeer • head",(0,-.021,.107),(.195,.196,.210),deer,"deer",deer_head)
    oval("Reindeer • pale muzzle",(0,-.201,.039),(.154,.143,.100),deer_light,"deer",deer_head)
    oval("Reindeer • wet black nose",(0,-.298,.088),(.084,.043,.058),deer_dark,"deer",deer_head)
    oval("Reindeer • nose highlight",(-.023,-.337,.109),(.025,.010,.012),fresh,"deer",deer_head)
    for side in (-1,1):
        ex,ey,ez=side*.137,-.146,.151
        oval("Reindeer • eye",(ex,ey,ez),(.035,.025,.039),eyes,"deer",deer_head)
        oval("Reindeer • eye glint",(ex+.006,ey-.022,ez+.014),(.010,.006,.009),fresh,"deer",deer_head)
        ear=pivot("Reindeer • ear",(side*.159,.020,.215),"deer",deer_head,rot=(.17,side*.58,0))
        oval("Reindeer • ear exterior",(side*.047,.011,.104),(.081,.044,.142),deer,"deer",ear)
        oval("Reindeer • inner ear",(side*.047,-.024,.112),(.055,.016,.098),deer_light,"deer",ear)
        branch=[(side*.103,.052,.250),(side*.136,.085,.354),(side*.202,.105,.471),
                (side*.236,.149,.574),(side*.215,.201,.655)]
        tube("Reindeer • main antler",rounded(branch,.067),.025,antler,"deer",deer_head)
        for pts in ([branch[2],(side*.259,.052,.529),(side*.275,.048,.595)],
                    [branch[3],(side*.304,.158,.613),(side*.332,.178,.644)],
                    [branch[1],(side*.106,.038,.438),(side*.088,.023,.485)]):
            tube("Reindeer • antler tine",rounded(pts,.046),.017,antler,"deer",deer_head)
    for f,rotation in ((1,(0,0,-.02)),(59,(.039,0,.04)),(85,(-.073,.050,-.19)),
                       (114,(.062,-.044,-.24)),(END,(.016,-.012,-.09))):
        key(deer_head,"rotation_euler",f,rotation)

    aerial=[]
    for i in range(136):
        x,y,z=rng.uniform(-4,4),rng.uniform(-2.7,2.7),rng.uniform(.67,3.8)
        if (x/4.3)**2+(y/3)**2<1 and not (abs(x)<2.75 and y<.3 and z<1.75):
            s=rng.uniform(.010,.026)
            aerial.append(((x,y,z),(s,s,s*rng.uniform(.86,1.45))))
    falling=ellipsoids("Flurries • floating snow",aerial,flake,"fx",detail=8)
    key(falling,"location",1,(0,0,.107))
    key(falling,"location",END,(.28,-.058,-.27))
    drifts=[]
    for i in range(68):
        x,y=rng.uniform(-3.85,3.85),rng.uniform(-2.48,2.48)
        if (x/4.23)**2+(y/2.71)**2<1 and not (-2.5<x<2.85 and -1.95<y<.93):
            s=rng.uniform(.072,.200)
            drifts.append(((x,y,hill(x,y)+.018),(s*1.5,s,s*.43)))
    ellipsoids("Wind-packed snow clumps",drifts,fresh,"hill",detail=12)
    for i in range(23):
        x,y=rng.uniform(-1.08,.97),rng.choice((-.245,.815))+rng.uniform(-.16,.16)
        z=hill(x,y)
        s=rng.uniform(.025,.061)
        crystal=oval("Slide • kicked powder",(x,y,z),(s*1.31,s,s*.81),fresh,"fx")
        f=RELEASE+rng.randint(0,16)
        key(crystal,"scale",1,(0,0,0))
        key(crystal,"scale",f-1,(0,0,0))
        key(crystal,"scale",f+2,(1,1,1))
        key(crystal,"scale",f+24,(0,0,0))
        key(crystal,"location",f,(x,y,z+.03))
        key(crystal,"location",f+9,(x+rng.uniform(.19,.43),y+rng.uniform(-.18,.18),z+rng.uniform(.24,.46)))
        key(crystal,"location",f+24,(x+.49,y,z+.052))

    box("Studio floor",(0,0,-.030),(200,200,.083),ground,"studio",0)
    def light(name,position,target,energy,color,size,shape="DISK",height=None):
        data=bpy.data.lights.new(name,"AREA")
        data.energy,data.color,data.shape,data.size=energy,color,shape,size
        if height is not None:
            data.size_y=height
        lamp=obj(name,data,"studio")
        lamp.location=position
        lamp.rotation_euler=(Vector(target)-lamp.location).to_track_quat("-Z","Y").to_euler()

    light("Warm side light",(-4.7,-5.8,7.4),(0,0,.9),1170,(1,.78,.58),5.7)
    light("Cold snow fill",(5.3,-3.2,5.3),(0,0,.7),970,(.58,.76,1),5.4)
    light("Winter night rim",(-1.7,4.2,6.1),(0,0,1),1640,(.43,.66,1),5.0,"RECTANGLE",2.8)
    x,y=-2.80,-1.50
    z=hill(x,y)
    box("Trail lantern • dark base",(x,y,z+.037),(.233,.197,.091),wood,"hill",.025)
    box("Trail lantern • glowing diffuser",(x,y,z+.205),(.154,.126,.235),lamp_glow,"hill",.024)
    for u in (-.091,.091):
        for v in (-.073,.073):
            box("Trail lantern • brass cage",(x+u,y+v,z+.208),(.021,.021,.261),gold,"hill",.004)
    box("Trail lantern • roof",(x,y,z+.344),(.245,.209,.067),gold,"hill",.021)
    tube("Trail lantern • carry handle",rounded([(x-.073,y,z+.371),(x-.059,y,z+.455),(x+.057,y,z+.455),(x+.073,y,z+.371)],.032),
         .011,soot,"hill")
    warm=bpy.data.lights.new("Trail lantern • amber practical","POINT")
    warm.energy=13
    warm.color=(1,.43,.13)
    warm.shadow_soft_size=.19
    obj("Trail lantern • amber practical",warm,"studio").location=(x,y-.16,z+.262)

    world=bpy.data.worlds.new("Winter blue hour")
    world.use_nodes=True
    bg=next(node for node in world.node_tree.nodes if node.type=="BACKGROUND")
    bg.inputs["Color"].default_value=(.17,.27,.42,1)
    bg.inputs["Strength"].default_value=.30
    scene.world=world
    camera_data=bpy.data.cameras.new("Hero camera")
    camera_data.type="ORTHO"
    camera_data.ortho_scale=10.14
    camera=obj("Hero camera",camera_data,"studio")
    camera.location=(4.54,-11.5,6.24)
    camera.rotation_euler=(Vector((0,.06,1.20))-camera.location).to_track_quat("-Z","Y").to_euler()
    scene.camera=camera

    configure_cycles(scene)
    scene.cycles.samples=48
    scene.cycles.max_bounces=7
    scene.render.resolution_x=1200
    scene.render.resolution_y=900
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format="PNG"
    scene.render.fps=24
    scene.render.fps_base=1.0
    scene.frame_start=1
    scene.frame_end=END
    scene.unit_settings.system="METRIC"
    scene.view_settings.view_transform="AgX"
    for name,f in (("Stranded",1),("Santa digs",HERO),("Sleigh breaks loose",RELEASE),("Settled downhill",SETTLED)):
        scene.timeline_markers.new(name,frame=f)
    scene.frame_set(HERO)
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
            space.region_3d.view_camera_zoom=1
    scene.render.filepath="//"+output.with_suffix(".png").name
    bpy.ops.wm.save_as_mainfile(filepath=str(output),compress=True)
    print(f"Saved {scene.name} with {len(scene.objects)} objects to {output}")


if __name__=="__main__":
    save_scene(os.environ.get("SANTA_LANDING_OUTPUT",DEFAULT_OUTPUT))
