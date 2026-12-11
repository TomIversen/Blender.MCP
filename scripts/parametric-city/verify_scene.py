"""Exercise all three controls on the generated city without saving changes."""

from collections import Counter

import bpy


def verify():
    scene = bpy.context.scene
    city = scene.objects["Parametric City"]
    modifier = city.modifiers["City controls"]
    sockets = {item.name: item.identifier for item in modifier.node_group.interface.items_tree
               if item.item_type == "SOCKET" and item.in_out == "INPUT"}
    controls = {name: getattr(modifier.properties.inputs, socket) for name,socket in sockets.items()}
    original = {name: socket.value for name,socket in controls.items()}

    def sample(blocks, height, green):
        controls["Blocks per side"].value = blocks
        controls["Building height"].value = height
        controls["Green space"].value = green
        city.update_tag()
        bpy.context.view_layer.update()
        depsgraph = bpy.context.evaluated_depsgraph_get()
        evaluated = city.evaluated_get(depsgraph)
        mesh = evaluated.to_mesh()
        try:
            names = [material.name if material is not None else "" for material in mesh.materials]
            faces = Counter(names[polygon.material_index] for polygon in mesh.polygons)
            block_faces = sum(count for name,count in faces.items() if name.startswith("Block • limestone sidewalk"))
            park_faces = sum(count for name,count in faces.items() if name.startswith("Park • meadow"))
            tower_faces = sum(count for name,count in faces.items() if name.startswith("Building • foundation stone"))
            assert block_faces == blocks*blocks*6, (blocks,block_faces,len(mesh.vertices),faces)
            assert park_faces % 6 == 0, park_faces
            highest = max(v.co.z for v in mesh.vertices)
            camera_scale = scene.camera.evaluated_get(depsgraph).data.ortho_scale
            return park_faces//6,tower_faces,highest,camera_scale
        finally:
            evaluated.to_mesh_clear()

    try:
        blocks = original["Blocks per side"]
        parks, buildings, height, camera = sample(blocks,original["Building height"],original["Green space"])
        assert parks == round(blocks*blocks*original["Green space"]) and buildings > 0, (parks, buildings)
        more_blocks = blocks+1 if blocks < 8 else blocks-1
        _,_,_,new_camera = sample(more_blocks,original["Building height"],original["Green space"])
        assert (new_camera-camera)*(more_blocks-blocks) > 0, (camera,new_camera)
        no_green,towers,low,_ = sample(blocks,.50,0)
        no_green_again,high_towers,high,_ = sample(blocks,1.50,0)
        assert no_green == no_green_again == 0 and towers == high_towers > 0, (no_green,no_green_again,towers,high_towers)
        assert high > low*1.6, (low,high)
        all_green,no_towers,_,_ = sample(blocks,1,1)
        assert all_green == blocks*blocks and no_towers == 0, (all_green,no_towers)
        print(f"Verified {blocks*blocks} blocks, {parks} parks at the default setting, live tower height, and adaptive camera framing.")
    finally:
        for name,value in original.items():
            controls[name].value = value
        city.update_tag()
        bpy.context.view_layer.update()


if __name__=="__main__":
    verify()

