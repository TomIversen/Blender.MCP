"""Verify the seven stairs, kitchen, trellis, raised deck and room views."""
import bpy
scene=bpy.context.scene
home=scene.collection.children["Compact Home 70"]
bpy.context.view_layer.update()
parts=home.all_objects
steps=[ob for ob in parts if ob.name.startswith("Stair tread") and not ob.hide_render]
assert len(steps)==7
levels=sorted(round(ob.location.z+ob.dimensions.z/2,3) for ob in steps)
assert levels==[-1.084,-.934,-.784,-.634,-.484,-.334,-.184]
lawn=parts["Lawn"]
deck=parts["Deck plank"]
assert abs(deck.location.z+deck.dimensions.z/2-lawn.location.z-lawn.dimensions.z/2-1.2)<.001
assert (parts["Range hood"].location.xy-parts["Cooktop"].location.xy).length<.001
assert parts["Range hood"].location.z>parts["Cooktop"].location.z
assert parts["Curtains | Kitchen front"].hide_render
assert not parts["Curtains | Kitchen sink"].hide_render
pair="25   Kitchen windows" in home.children
assert len([o for o in parts if o.name.startswith("Window sill") and not o.hide_render])==(9 if pair else 7)
if pair:
    panes=sorted(o.location.x for o in parts if o.name.startswith("Hood side glass"))
    assert len(panes)==2
    counter=parts["Quartz.001"]
    worktop=counter.location.z+counter.dimensions.z/2
    sills=[o for o in home.children["25   Kitchen windows"].objects if o.name.startswith("Window sill")]
    assert len(sills)==2
    for sill in sills:
        assert abs(sill.location.z-sill.dimensions.z/2-worktop-.05)<.001
    print("COUNTER_GAP_OK",len(sills))
    for mid,side in zip(panes,[-1,1]):
        assert abs(mid-parts["Range hood"].location.x-side*.66)<.001
        if bpy.app.background:
            graph=bpy.context.evaluated_depsgraph_get()
            for dx in (-.12,0,.12):
                for height in (1.06,1.328,1.58):
                    for start,direction in ((.09,-1),(-.4,1)):
                        hit=scene.ray_cast(graph,(mid+dx,start,height),(0,direction,0),distance=.55)
                        assert hit[0] and hit[4].name.startswith("Hood side glass"), (mid,dx,height,hit[4])
                for height in (1.76,1.94,2.08):
                    hit=scene.ray_cast(graph,(mid+dx,.09,height),(0,-1,0),distance=.15)
                    assert hit[0] and hit[4].name.startswith(("Glazed tile","Grout"))
    print("WINDOWS_OK",panes)
assert len([o for o in parts if o.name.startswith("Trellis vertical")])==15
tour=home.children["24   Room cameras"]
if bpy.app.background or "Tour | sofa" in tour.objects:
    assert len(tour.objects)==18
    seat=tour.objects["Tour | sofa"]
    assert abs(seat.location.z-1.15)<.001 and abs(seat.location.y+1.91)<.001
else:
    # Earlier live sessions can receive the window update before the camera.
    assert len(tour.objects)==17
for camera in tour.objects:
    assert camera.type=="CAMERA" and camera.name.startswith("Tour | ")
print("VILLAGE_OK",levels,len(tour.objects))
