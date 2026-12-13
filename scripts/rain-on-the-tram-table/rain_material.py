"""Clear rainwater shared by the scene builder and existing projects."""


def configure_rainwater(material):
    material.name = "Rainwater • clear refraction"
    material.diffuse_color = (0.91, 0.98, 1.0, 1.0)
    tree = material.node_tree
    output = next(node for node in tree.nodes if node.type == "OUTPUT_MATERIAL")
    glass = next((node for node in tree.nodes if node.type == "BSDF_GLASS"), None)
    if glass is None:
        glass = tree.nodes.new("ShaderNodeBsdfGlass")
        for node in tuple(tree.nodes):
            if node.type == "BSDF_PRINCIPLED":
                tree.nodes.remove(node)
    glass.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)
    glass.inputs["Roughness"].default_value = 0.025
    glass.inputs["IOR"].default_value = 1.333
    tree.links.new(glass.outputs["BSDF"], output.inputs["Surface"])
