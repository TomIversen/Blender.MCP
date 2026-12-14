"""Cut two kitchen lights through the existing wall, tile and timber layers."""
home=scene.collection.children["Compact Home 70"]
assert "25   Kitchen windows" not in home.children
bpy.context.view_layer.update()
hood_x=home.all_objects["Range hood"].location.x
assert abs(hood_x-8.449)<.001
centres=[hood_x-.66,hood_x+.66]
bottom,top=1.44,2.12
half=.18
layers=("Wall","Kitchen infill","Infill cladding","Infill batten","Vertical larch","Batten","Grout","Glazed tile")
# Preserve object identities, materials, bevels and selection in the open project.
cuts=[]
for ob in list(home.all_objects):
    if ob.type!="MESH" or ob.name.split(".")[0] not in layers or ob.hide_render:
        continue
    x,y,z=ob.location
    if not -.31<y<.04 or ob.parent:
        continue
    w,d,h=ob.dimensions
    a,b,c,e=x-w/2,x+w/2,z-h/2,z+h/2
    if c>=top or e<=bottom or b<=centres[0]-half or a>=centres[1]+half:
        continue
    boxes=[(a,b,c,e)]
    for mid in centres:
        left,right=mid-half,mid+half
        remaining=[]
        for x0,x1,z0,z1 in boxes:
            if x0>=right or x1<=left or z0>=top or z1<=bottom:
                remaining.append((x0,x1,z0,z1))
                continue
            for u,v,p,q in [(x0,min(x1,left),z0,z1),(max(x0,right),x1,z0,z1),
                            (max(x0,left),min(x1,right),z0,bottom),
                            (max(x0,left),min(x1,right),top,z1)]:
                if v-u>.0005 and q-p>.0005:
                    remaining.append((u,v,p,q))
        boxes=remaining
    if boxes!=[(a,b,c,e)]:
        assert len(ob.data.vertices)==8 and ob.rotation_euler.to_matrix().is_identity
        cuts.append((ob,boxes,d))
assert any(ob.name.startswith("Wall") for ob,boxes,d in cuts)
assert any(ob.name.startswith("Kitchen infill") for ob,boxes,d in cuts)
for ob,boxes,d in cuts:
    x,y,z=ob.location
    verts=[]
    faces=[]
    for a,b,c,e in boxes:
        start=len(verts)
        for height in [c,e]:
            for u,v in [(a,-d/2),(b,-d/2),(b,d/2),(a,d/2)]:
                verts.append((u-x,v,height-z))
        for face in [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:
            faces.append(tuple(start+n for n in face))
    mesh=bpy.data.meshes.new("Trimmed "+ob.name)
    mesh.from_pydata(verts,[],faces)
    mesh.materials.append(ob.data.materials[0])
    mesh.update()
    ob.data=mesh
home.all_objects["House number"].location.x=hood_x
t.group("25   Kitchen windows")
bronze=bpy.data.materials["Deep bronze"]
timber=bpy.data.materials["Oiled oak"]
glazing=bpy.data.materials["Glazing"]
linen=bpy.data.materials["Natural linen"]
for mid in centres:
    z=(bottom+top)/2
    for k in [-1,1]:
        t.box("Window jamb",(mid+k*.164,-.137,z),(.032,.334,.68),bronze,.003)
        t.box("Exterior casing",(mid+k*.179,-.313,z),(.045,.034,.72),bronze,.004)
        t.box("Exterior trim",(mid,-.313,z+k*.34),(.38,.036,.041),bronze,.003)
    t.box("Window header",(mid,-.137,top-.016),(.296,.334,.032),bronze,.003)
    t.box("Window sill",(mid,-.124,bottom+.017),(.296,.36,.034),timber,.004)
    t.box("Hood side glass",(mid,-.16,z),(.296,.012,.616),glazing,.002)
    # Compact raised linen shades leave the lower glass and worktop clear.
    for i in range(3):
        t.box("Folded shade",(mid,.043,top-.019-i*.02),(.349,.033,.029),linen,.009)
    t.box("Blind rail",(mid,.043,top+.009),(.381,.041,.028),timber,.004)
bpy.context.view_layer.update()

