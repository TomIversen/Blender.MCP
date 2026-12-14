"""Reproduce the live card's finish with Blender's bundled film stock."""
import bpy
from pathlib import Path


def apply_compositor(scene):
    assets = Path(bpy.utils.system_resource("DATAFILES")) / "assets/nodes"
    with bpy.data.libraries.load(str(assets / "compositing_nodes_essentials.blend")) as (_, data):
        data.node_groups = ["Film Grain"]

    tree = bpy.data.node_groups.new("Scene Compositor", "CompositorNodeTree")
    scene.compositing_node_group = tree
    scene.render.use_compositing = True
    scene.render.compositor_device = "GPU"
    tree.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")

    def node(kind, x):
        n = tree.nodes.new(kind)
        n.location = (x, 0)
        return n

    source = node("CompositorNodeRLayers", -600)
    source.scene = scene
    glow = node("CompositorNodeGlare", -300)
    glow.inputs["Type"].default_value = "Fog Glow"
    glow.inputs["Quality"].default_value = "Low"
    glow.inputs["Size"].default_value = 0.8
    bloom = node("CompositorNodeGlare", 0)
    bloom.inputs["Type"].default_value = "Bloom"
    bloom.inputs["Quality"].default_value = "Medium"
    bloom.inputs["Strength"].default_value = 0.1666666865348816
    grain = node("CompositorNodeGroup", 300)
    grain.name = "Film Grain"
    grain.node_tree = data.node_groups[0]
    grain.inputs["Preset"].default_value = "Super 8 mm"
    grain.inputs["Factor"].default_value = 0.4
    grain.inputs["Animated"].default_value = True
    output = node("NodeGroupOutput", 600)
    tree.links.new(source.outputs["Image"], glow.inputs["Image"])
    tree.links.new(glow.outputs["Image"], bloom.inputs["Image"])
    tree.links.new(bloom.outputs["Image"], grain.inputs["Input"])
    tree.links.new(grain.outputs["Result"], output.inputs["Image"])


apply_compositor(scene)
