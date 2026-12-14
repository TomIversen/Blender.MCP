"""Cut two kitchen lights through the existing wall, tile and timber layers."""
home=scene.collection.children["Compact Home 70"]
lowering="25   Kitchen windows" in home.children
bpy.context.view_layer.update()
hood_x=home.all_objects["Range hood"].location.x
assert abs(hood_x-8.449)<.001
centres=[hood_x-.66,hood_x+.66]
counter=home.all_objects["Quartz.001"]
bottom=counter.location.z+counter.dimensions.z/2+.05
top=bottom+.68
if lowering:
    pair=home.children["25   Kitchen windows"]
    assert len(pair.objects)==26
    assert abs(pair.objects["Hood side glass"].location.z-1.78)<.001
half=.18
layers=("Wall","Apron","Kitchen infill","Infill cladding","Infill batten","Vertical larch","Batten","Grout","Glazed tile")
# Preserve object identities, materials, bevels and selection in the open project.
cuts=[]
for ob in list(home.all_objects):
    if ob.type!="MESH" or ob.name.split(".")[0] not in layers or ob.hide_render:
        continue
    x,y,z=ob.location
    if not -.31<y<.04 or ob.parent:
        continue
    w,d,h=ob.dimensions
    # The old cut crossed entire tiles. Rebuild their original rectangles
    # even above the new heads. Other layers retained their outer bounds.
    restore=lowering and ob.data.name.startswith("Trimmed Glazed tile")
    if restore:
        w,d,h=.11,.014,.2
    a,b,c,e=x-w/2,x+w/2,z-h/2,z+h/2
    if not restore and (c>=top or e<=bottom or b<=centres[0]-half or a>=centres[1]+half):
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
    if restore or boxes!=[(a,b,c,e)]:
        assert (len(ob.data.vertices)==8 or (lowering and ob.data.name.startswith("Trimmed "))) and ob.rotation_euler.to_matrix().is_identity
        cuts.append((ob,boxes,d))
assert any(ob.name.startswith("Wall") for ob,boxes,d in cuts)
assert any(ob.name.startswith("Kitchen infill") for ob,boxes,d in cuts)
assert any(ob.name.startswith("Apron") for ob,boxes,d in cuts)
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
if lowering:
    for component in pair.objects:
        component.location.z+=bottom-1.44
    bpy.context.view_layer.update()
else:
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
