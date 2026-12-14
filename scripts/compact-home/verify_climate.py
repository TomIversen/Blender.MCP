import bpy
house=bpy.context.scene.collection.children["Compact Home 70"]
units=house.children["15   Air conditioning"]
assert len([o for o in units.objects if o.type=="EMPTY"])==3
parts=[o for o in house.all_objects if o.name.split(".")[0]=="Window"]
assert not any(abs(o.location.x-8.85)<.01 and abs(o.location.y-7.12)<.01 for o in parts)
wc=house.all_objects["Toilet"]
above=[o for o in parts if abs(o.location.y-wc.location.y)<.001 and abs(o.location.x-10.12)<.001]
assert len(above)==1
print("Bathroom window",above[0].location,"Toilet",wc.location)
for ob in house.children["12   Larch cladding"].objects:
    if ob.name.startswith(("Vertical larch","Batten")) and ob.location.x>10.25 and 4.98<ob.location.y<5.96:
        assert abs(ob.location.z-1.775) > .395+ob.dimensions.z/2-.003
for ob in units.objects:
    if ob.type=="EMPTY":
        print(ob.name,len(ob.children),ob.location)
        assert len(ob.children)==10
