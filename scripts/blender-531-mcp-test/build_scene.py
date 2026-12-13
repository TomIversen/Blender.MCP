"""Build the scene used to verify live Blender MCP access in Blender 5.3.1."""

import math

import bpy
from mathutils import Vector


SCENE_NAME = "Blender 5.3.1 MCP Test"
CUBE_NAME = "MCP Test Cube"
FINAL_CUBE_HEIGHT = 1.36


def material(name, color, metallic=0.0):
    item = bpy.data.materials.new(name)
    item.use_nodes = True
    item.diffuse_color = (*color, 1.0)
    shader = next(node for node in item.node_tree.nodes if node.type == "BSDF_PRINCIPLED")
    shader.inputs["Base Color"].default_value = (*color, 1.0)
    shader.inputs["Metallic"].default_value = metallic
    shader.inputs["Roughness"].default_value = 0.32
    return item


def box(collection, name, dimensions, position, finish, bevel):
    x, y, z = (value / 2 for value in dimensions)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z),
                      (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)], [],
                     [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5),
                      (2, 3, 7, 6), (3, 0, 4, 7)])
    mesh.materials.append(finish)
    item = bpy.data.objects.new(name, mesh)
    collection.objects.link(item)
    item.location = position
    modifier = item.modifiers.new("Rounded edges", "BEVEL")
    modifier.width, modifier.segments = bevel, 4
    item.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
    return item


def aim(item, target):
    item.rotation_euler = (Vector(target) - item.location).to_track_quat("-Z", "Y").to_euler()


def build_test_scene():
    scene = bpy.data.scenes.new(SCENE_NAME)
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x, scene.render.resolution_y = 960, 720
    scene.render.resolution_percentage = 100
    scene.frame_end = 1
    scene.view_settings.view_transform = "AgX"

    collection = bpy.data.collections.new("MCP test objects")
    scene.collection.children.link(collection)
    brass = material("Test cube • burnished amber", (0.69, 0.26, 0.055), 0.66)
    navy = material("Slate blue pedestal", (0.052, 0.12, 0.18), 0.38)
    ground = material("Deep teal stage", (0.035, 0.093, 0.112))
    white = material("Ivory type", (0.77, 0.88, 0.88))
    box(collection, "Studio floor", (200, 200, 0.12), (0, 0, -0.07), ground, 0.04)
    box(collection, "Test pedestal", (3.35, 2.48, 0.38), (0, 0, 0.18), navy, 0.085)
    box(collection, "Pedestal brass inlay", (3.31, 2.44, 0.045), (0, 0, 0.31), brass, 0.035)
    cube = box(collection, CUBE_NAME, (1.34, 1.34, 1.34), (0, 0, 1.04), brass, 0.075)
    cube.rotation_euler.z = math.radians(19)

    legend = bpy.data.curves.new("Version plate", "FONT")
    legend.body, legend.size = "MCP  /  5.3.1", 0.205
    legend.align_x, legend.align_y = "CENTER", "CENTER"
    legend.extrude = 0.0015
    legend.materials.append(white)
    label = bpy.data.objects.new("MCP version plate", legend)
    label.location, label.rotation_euler.x = (0, -1.244, 0.155), math.pi / 2
    collection.objects.link(label)

    for name, position, energy, color, size in (
        ("Soft amber key", (-4.3, -3.2, 5.8), 840, (1.0, 0.81, 0.59), 3.4),
        ("Blue edge light", (3.5, 2.8, 4.4), 970, (0.37, 0.69, 1.0), 3.0),
        ("Front soft fill", (1.8, -4.7, 3.4), 220, (0.81, 0.92, 1.0), 3.2),
    ):
        data = bpy.data.lights.new(name, "AREA")
        data.energy, data.color, data.size = energy, color, size
        light = bpy.data.objects.new(name, data)
        collection.objects.link(light)
        light.location = position
        aim(light, (0, 0, 0.7))

    camera_data = bpy.data.cameras.new("Test camera")
    camera_data.type, camera_data.ortho_scale = "ORTHO", 5.15
    camera = bpy.data.objects.new("Test camera", camera_data)
    collection.objects.link(camera)
    camera.location = (4.0, -7.3, 3.9)
    aim(camera, (0, -0.06, 0.93))
    scene.camera = camera
    return scene


if __name__ == "__main__":
    import os
    from pathlib import Path

    default = Path(__file__).resolve().parents[2] / "scenes/blender-531-mcp-test/blender-531-mcp-test-generated.blend"
    output = Path(os.environ.get("BLENDER_MCP_TEST_OUTPUT", str(default))).resolve()
    if output.suffix.lower() != ".blend" or output.exists():
        raise ValueError(f"Choose a new .blend output path: {output}")
    output.parent.mkdir(parents=True, exist_ok=True)
    scene = build_test_scene()
    scene.objects[CUBE_NAME].location.z = FINAL_CUBE_HEIGHT
    scene.render.filepath = "//" + output.with_suffix(".png").name
    bpy.context.window.scene = scene
    for area in bpy.context.window.screen.areas:
        if area.type == "VIEW_3D":
            area.spaces.active.region_3d.view_perspective = "CAMERA"
            area.spaces.active.shading.color_type = "MATERIAL"
    bpy.ops.wm.save_as_mainfile(filepath=str(output), compress=True)
