"""Add a camera orbit and falling snow to Cabin in a Snow Globe."""

import math
import random

import bpy
from mathutils import Matrix


SNOW_NAME = "Snødryss i glasskulen"
ORBIT_NAME = "Kamerarunde • dreiepunkt"
FALL_NAME = "Dalende snø"
START = 1
FPS = 24
FRAMES = 8 * FPS


def flake_components(mesh):
    """Find the vertices belonging to each snowflake in the combined mesh."""
    neighbors = [[] for _ in mesh.vertices]
    for edge in mesh.edges:
        a, b = edge.vertices
        neighbors[a].append(b)
        neighbors[b].append(a)

    seen = set()
    for vertex in mesh.vertices:
        if vertex.index in seen:
            continue
        component = []
        stack = [vertex.index]
        seen.add(vertex.index)
        while stack:
            index = stack.pop()
            component.append(index)
            for adjacent in neighbors[index]:
                if adjacent not in seen:
                    seen.add(adjacent)
                    stack.append(adjacent)
        yield component


def store_flake_attributes(mesh):
    count = len(mesh.vertices)
    centers = [0.0] * (count * 3)
    phases = [0.0] * count
    ranges = [0.0] * count
    speeds = [0.0] * count
    rng = random.Random(421)
    for indices in flake_components(mesh):
        points = [mesh.vertices[index].co for index in indices]
        x, y, z = [
            (min(point[axis] for point in points) + max(point[axis] for point in points)) / 2
            for axis in range(3)
        ]
        # The path stays inside the glass, leaving room for the flake itself.
        vertical_half_span = math.sqrt(max(0, 2.19**2 - x*x - y*y))
        bottom = max(1.49, 2.78 - vertical_half_span)
        top = min(5.00, 2.78 + vertical_half_span)
        travel = top - bottom
        phase = (z - bottom) / travel
        speed = 2.0 if rng.random() < .17 else 1.0
        for index in indices:
            offset = index * 3
            centers[offset:offset + 3] = (x, y, z)
            phases[index] = phase
            ranges[index] = travel
            speeds[index] = speed

    for name, kind, field, values in (
        ("flake_center", "FLOAT_VECTOR", "vector", centers),
        ("flake_phase", "FLOAT", "value", phases),
        ("flake_travel", "FLOAT", "value", ranges),
        ("flake_cycles", "FLOAT", "value", speeds),
    ):
        attribute = mesh.attributes.get(name)
        if attribute is None:
            attribute = mesh.attributes.new(name, kind, "POINT")
        attribute.data.foreach_set(field, values)


def snowfall_nodes():
    tree = bpy.data.node_groups.new("Snøfall • sømløs sløyfe", "GeometryNodeTree")
    for direction in ("INPUT", "OUTPUT"):
        tree.interface.new_socket(name="Geometry", in_out=direction, socket_type="NodeSocketGeometry")

    def node(kind, label, x, y):
        item = tree.nodes.new(kind)
        item.label = label
        item.location = x, y
        return item

    def connect(value, target):
        if isinstance(value, bpy.types.NodeSocket):
            tree.links.new(value, target)
        else:
            target.default_value = value

    def math_node(operation, label, x, y, a, b=None):
        item = node("ShaderNodeMath", label, x, y)
        item.operation = operation
        connect(a, item.inputs[0])
        if b is not None:
            connect(b, item.inputs[1])
        return item.outputs[0]

    def vector_node(operation, label, x, y, a, b):
        item = node("ShaderNodeVectorMath", label, x, y)
        item.operation = operation
        connect(a, item.inputs[0])
        connect(b, item.inputs["Scale"] if operation == "SCALE" else item.inputs[1])
        return item.outputs["Vector"]

    def attribute(name, kind, label, y):
        item = node("GeometryNodeInputNamedAttribute", label, -1020, y)
        item.data_type = kind
        item.inputs["Name"].default_value = name
        return item.outputs["Attribute"]

    geometry = node("NodeGroupInput", "Snøfnugg", 700, 350)
    output = node("NodeGroupOutput", "Animert snø", 1190, 350)
    time = node("GeometryNodeInputSceneTime", "Bilde i tidslinjen", -1020, 470)
    phase = attribute("flake_phase", "FLOAT", "Starthøyde", -30)
    speed = attribute("flake_cycles", "FLOAT", "Hastighet", 180)
    travel = attribute("flake_travel", "FLOAT", "Fallhøyde", -240)
    center = attribute("flake_center", "FLOAT_VECTOR", "Sentrum", -665)

    elapsed = math_node("SUBTRACT", "Bilder siden start", -810, 470, time.outputs["Frame"], START)
    progress = math_node("DIVIDE", "Andel av kamerarunden", -620, 470, elapsed, FRAMES)
    distance = math_node("MULTIPLY", "Fall per fnugg", -430, 470, progress, speed)
    falling_phase = math_node("SUBTRACT", "Fallende høyde", -235, 470, phase, distance)
    cycle = math_node("FRACT", "Gjenta fra toppen", -40, 470, falling_phase)
    delta = math_node("SUBTRACT", "Høyde fra start", 155, 520, cycle, phase)
    dz = math_node("MULTIPLY", "Flytting langs Z", 350, 520, delta, travel)
    height = node("ShaderNodeCombineXYZ", "Vertikalt fall", 560, 520)
    connect(dz, height.inputs["Z"])

    from_top = math_node("SUBTRACT", "Avstand til toppen", 155, 265, 1.0, cycle)
    edge = math_node("MINIMUM", "Nærmeste vendepunkt", 350, 245, cycle, from_top)
    fade = math_node("MULTIPLY", "Myk inn- og utfasing", 560, 220, edge, 12.5)
    size = math_node("MINIMUM", "Full størrelse i fallet", 750, 150, fade, 1.0)

    position = node("GeometryNodeInputPosition", "Hjørneposisjon", -220, -415)
    local = vector_node("SUBTRACT", "Form rundt eget sentrum", 10, -415, position.outputs[0], center)
    scaled = vector_node("SCALE", "Skaler hele fnugget", 360, -365, local, size)
    shifted_center = vector_node("ADD", "Nytt sentrum", 750, -250, center, height.outputs["Vector"])
    point = vector_node("ADD", "Ny hjørneposisjon", 950, -90, shifted_center, scaled)
    set_position = node("GeometryNodeSetPosition", "Flytt snøfnugg", 1000, 350)
    connect(geometry.outputs["Geometry"], set_position.inputs["Geometry"])
    connect(point, set_position.inputs["Position"])
    connect(set_position.outputs["Geometry"], output.inputs["Geometry"])
    return tree


def animate_scene(scene):
    """Keep the original camera view at frame 1 and complete one orbit in eight seconds."""
    camera = scene.camera
    flakes = scene.objects.get(SNOW_NAME)
    if camera is None or flakes is None or flakes.type != "MESH":
        raise ValueError("The scene must have an active camera and the snowflake mesh from build_scene.py.")

    orbit = scene.objects.get(ORBIT_NAME)
    if orbit is None:
        if camera.parent is not None:
            raise ValueError("The product camera already has a parent.")
        orbit = bpy.data.objects.new(ORBIT_NAME, None)
        camera.users_collection[0].objects.link(orbit)
        orbit.empty_display_size = .35
        # The parent starts as the identity, preserving the camera's local pose.
        camera.parent = orbit
        camera.matrix_parent_inverse = Matrix.Identity(4)

    driver = orbit.driver_add("rotation_euler", 2).driver
    driver.expression = f"(frame - {START}) * {math.tau / FRAMES!r}"

    store_flake_attributes(flakes.data)
    modifier = flakes.modifiers.get(FALL_NAME)
    if modifier is None:
        modifier = flakes.modifiers.new(FALL_NAME, "NODES")
    previous = modifier.node_group
    modifier.node_group = snowfall_nodes()
    if previous is not None and previous.users == 0:
        bpy.data.node_groups.remove(previous)

    scene.render.fps = FPS
    scene.render.fps_base = 1.0
    scene.frame_start = START
    scene.frame_end = START + FRAMES - 1
    scene.frame_set(START)


if __name__ == "__main__":
    animate_scene(bpy.context.scene)

