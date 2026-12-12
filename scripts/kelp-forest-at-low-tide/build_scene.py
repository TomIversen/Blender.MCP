"""Build a looping shallow-water kelp forest from procedural Blender geometry."""

import math
import random
import sys
from pathlib import Path

from mathutils import Vector

sys.dont_write_bytecode = True
SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))
from scene_tools import Stage, key

ROOT = SCRIPTS.parent
FRAMES = 120
rng = random.Random(247)


def phase(frame):
    return math.tau * (frame - 1) / FRAMES


def loop_offset(socket, radius):
    for frame in range(1, FRAMES + 2, 8):
        angle = phase(frame)
        key(socket, "default_value", frame,
            (radius * math.cos(angle), radius * math.sin(angle), 0.0))


def ripple_coordinates(material, scale, wander, velocity):
    """Use intersecting, warped cell boundaries as a caustic mask."""
    nodes, links = material.node_tree.nodes, material.node_tree.links
    coords = nodes.new("ShaderNodeTexCoord")
    drift = nodes.new("ShaderNodeVectorMath")
    drift.operation = "ADD"
    links.new(coords.outputs["Object"], drift.inputs[0])
    loop_offset(drift.inputs[1], velocity)
    warp = nodes.new("ShaderNodeTexNoise")
    warp.inputs["Scale"].default_value = 1.65
    warp.inputs["Detail"].default_value = 2.8
    links.new(drift.outputs["Vector"], warp.inputs["Vector"])
    amount = nodes.new("ShaderNodeVectorMath")
    amount.operation = "SCALE"
    amount.inputs["Scale"].default_value = wander
    links.new(warp.outputs["Color"], amount.inputs[0])
    warped = nodes.new("ShaderNodeVectorMath")
    warped.operation = "ADD"
    links.new(drift.outputs["Vector"], warped.inputs[0])
    links.new(amount.outputs["Vector"], warped.inputs[1])
    cells = nodes.new("ShaderNodeTexVoronoi")
    cells.feature = "DISTANCE_TO_EDGE"
    cells.inputs["Scale"].default_value = scale
    cells.inputs["Randomness"].default_value = .82
    links.new(warped.outputs["Vector"], cells.inputs["Vector"])
    mask = nodes.new("ShaderNodeValToRGB")
    mask.color_ramp.elements[0].position = .012
    mask.color_ramp.elements[0].color = (.99, .99, .99, 1)
    mask.color_ramp.elements[1].position = .14
    mask.color_ramp.elements[1].color = (0, 0, 0, 1)
    links.new(cells.outputs["Distance"], mask.inputs["Fac"])
    return nodes, links, mask.outputs["Color"]


def seabed(x, y):
    ripples = .038 * math.sin(y * 11 + .9 * math.sin(x * 2.25))
    return ripples + .15 * math.sin(y * .36 + x * .65) + .095 * math.cos(x * 1.3 - y * .45)


def add_kelp(stage, name, x, y, height, lean, bearing, stiffness, materials):
    base = seabed(x, y) - .018
    heading = Vector((math.cos(bearing), math.sin(bearing), 0))
    cross = Vector((-heading.y, heading.x, 0))
    vertices, faces, material_ids = [], [], []

    def stem(t):
        return Vector((0, 0, height * t)) + heading * (lean * t**1.55) + cross * (.21 * t * math.sin(5 * t))

    for row in range(21):
        t = row / 20
        radius = (.047 - .037 * t) * (height / 3.7) ** .3
        for side in range(8):
            a = side * math.tau / 8
            vertices.append(stem(t) + radius * (math.cos(a) * Vector((1, 0, 0)) +
                                                math.sin(a) * Vector((0, 1, 0))))
    for row in range(20):
        for side in range(8):
            a = row * 8 + side
            b = row * 8 + (side + 1) % 8
            faces.append((a, b, b + 8, a + 8))
            material_ids.append(0)

    for j in range(14):
        t = .17 + j * .057
        side = -1 if j % 2 else 1
        origin = stem(t)
        length = rng.uniform(.71, 1.37) * (1.34 - .43 * t) * (height / 3.4)**.6
        axis = (heading * side + cross * rng.uniform(-.78, .78)).normalized()
        width_axis = Vector((-axis.y, axis.x, 0))
        width = rng.uniform(.084, .174) * (height / 3.4)**.5
        start = len(vertices)
        material = rng.choices((1, 2, 3), (6, 4, 2))[0]
        for row in range(17):
            u = row / 16
            rise = length * (.52 * u - .34 * u**2 + .24 * math.sin(3.2 * u + j * .73) * u)
            spine = origin + axis * (length * u) + cross * (.17 * length * u * math.sin(u * 2.8))
            spine.z += rise
            envelope = .022 + math.sin(math.pi * u)**.76 * (1.0 - .28 * u)
            twist = .83 * math.sin(u * 4.5 + j * 1.6) * u + side * .32
            lateral = width_axis * math.cos(twist) + Vector((0, 0, math.sin(twist)))
            for col in range(5):
                v = col / 2 - 1
                edge = 1 + .14 * abs(v) * math.sin(u * 24 + j * 1.5)
                point = spine + lateral * (v * width * envelope * edge)
                point.z += width * envelope * (.33 * (1 - v**2) +
                                               .38 * abs(v)**2 * math.sin(u * 21 + side * v * 2))
                vertices.append(point)
        for row in range(16):
            for col in range(4):
                p = start + row * 5 + col
                faces.append((p, p + 1, p + 6, p + 5))
                material_ids.append(material)

    kelp = stage.mesh(name, vertices, faces, materials[0], location=(x, y, base))
    for material in materials[1:]:
        kelp.data.materials.append(material)
    for polygon, material_id in zip(kelp.data.polygons, material_ids):
        polygon.material_index = material_id
        polygon.use_smooth = True
    kelp.shape_key_add(name="Rest pose")
    wave = kelp.shape_key_add(name="Surge along the bed")
    drag = kelp.shape_key_add(name="Lag at the blade tips")
    for index, vertex in enumerate(vertices):
        t = max(0, vertex.z / height)
        amp = t**1.65 * height * .16 / stiffness
        horizontal = heading * (.31 * vertex.x + .14 * vertex.y)
        wave.data[index].co = vertex + (cross + horizontal) * (amp * math.cos(t * 1.6))
        drag.data[index].co = vertex + (cross - horizontal) * (amp * math.sin(t * 1.6))
        drag.data[index].co.z += .095 * t**2 * math.sin(vertex.x * 2.2)
    for deformation in (wave, drag):
        deformation.slider_min = -1
    offset = rng.uniform(0, math.tau)
    cycles = 1 if stiffness < 1.15 else 2
    for frame in range(1, FRAMES + 2, 5):
        angle = cycles * phase(frame) + offset
        key(wave, "value", frame, math.sin(angle))
        key(drag, "value", frame, math.cos(angle))
    skin = kelp.modifiers.new("Thin kelp tissue", "SOLIDIFY")
    skin.thickness = .008
    return kelp


def add_fish(stage, silver, blue, ivory, fin, eye, pupil):
    fish = stage.obj("Pollack • swim path")
    stage.oval("Silver flank", (0, 0, 0), (.40, .095, .114), silver, fish, sides=30)
    stage.oval("Dark blue back", (-.025, 0, .052), (.33, .081, .070), blue, fish)
    stage.oval("Pale belly", (.039, 0, -.054), (.29, .077, .060), ivory, fish)
    tail = stage.obj("Pollack • tail beat", parent=fish, location=(-.34, 0, 0))
    tail_fin = stage.mesh("Forked tail", [(0, 0, .028), (-.30, 0, .126),
                          (-.236, 0, .009), (-.29, 0, -.128), (0, 0, -.030)],
                          [(0, 1, 2, 4), (2, 3, 4)], fin, tail)
    tail_fin.modifiers.new("Fin thickness", "SOLIDIFY").thickness = .008
    dorsal = stage.mesh("Dorsal fin", [(.12, 0, .086), (.033, 0, .207),
                         (-.114, 0, .172), (-.253, 0, .105)], [(0, 1, 2, 3)], fin, fish)
    dorsal.modifiers.new("Fin thickness", "SOLIDIFY").thickness = .006
    for side in (-1, 1):
        stage.oval("Pectoral fin", (-.035, side * .081, -.030), (.135, .019, .035),
                   fin, fish, rot=(0, -.40, side * .38))
        stage.oval("Copper iris", (.266, side * .067, .024), (.031, .014, .031), eye, fish)
        stage.oval("Dark pupil", (.272, side * .078, .024), (.017, .006, .018), pupil, fish)
        stage.tube("Gill crease", [(.158, side * .084, .057), (.132, side * .095, .002),
                                  (.171, side * .080, -.056)], .005, blue, fish)
    for frame in range(1, FRAMES + 2, 3):
        t = (frame - 1) / FRAMES
        a = phase(frame)
        key(fish, "location", frame, (-6.4 + 12.8 * t, 3.28 - .39 * math.sin(a),
                                      1.37 + .19 * math.sin(a + 1.0)))
        key(fish, "rotation_euler", frame, (0, .039 * math.cos(a), -.14 * math.cos(a) + .048 * math.sin(6*a)))
        key(tail, "rotation_euler", frame, (0, .035 * math.cos(9*a), .54 * math.sin(9*a)))


s = Stage("Kelp Forest at Low Tide")
s.world((.19, .63, .72), .26)
s.group("Rippled seabed and tide pools")
sand = s.mat("Rippling sand under projected caustics", (.268, .285, .173), .83, texture=37)
nodes, links, caustic = ripple_coordinates(sand, 2.34, .49, .31)
sh = s.shader(sand)
sh.inputs["Emission Color"].default_value = (.34, .77, .63, 1)
power = nodes.new("ShaderNodeMath")
power.operation = "MULTIPLY"
power.inputs[1].default_value = .29
links.new(caustic, power.inputs[0])
links.new(power.outputs[0], sh.inputs["Emission Strength"])
coords = nodes.new("ShaderNodeTexCoord")
variation = nodes.new("ShaderNodeTexNoise")
variation.inputs["Scale"].default_value = 2.1
variation.inputs["Detail"].default_value = 3.0
links.new(coords.outputs["Object"], variation.inputs["Vector"])
tones = nodes.new("ShaderNodeValToRGB")
tones.color_ramp.elements[0].color = (.082, .124, .088, 1)
tones.color_ramp.elements[1].color = (.47, .417, .235, 1)
links.new(variation.outputs["Fac"], tones.inputs["Fac"])
links.new(tones.outputs["Color"], sh.inputs["Base Color"])
s.patch("Sand ridges", (-17, 17), (-7, 27), (181, 245), seabed, sand)
rocks = [
    s.mat("Basalt with algae", (.075, .129, .106), .74, texture=11),
    s.mat("Gray-green granite", (.146, .196, .149), .82, texture=17),
    s.mat("Pale scallop shell", (.50, .493, .35), .67, texture=22),
]
for i in range(88):
    x, y = rng.uniform(-8.3, 8.3), rng.uniform(-3.0, 14)
    r = rng.uniform(.022, .17) if abs(x) < 1.25 else rng.uniform(.052, .36)
    s.oval("Rounded pebble", (x, y, seabed(x, y) + .09 * r),
           (r, r * rng.uniform(.55, .98), r * rng.uniform(.24, .55)), rng.choice(rocks),
           rot=(0, rng.uniform(-.2, .2), rng.uniform(0, math.tau)), sides=10)
for x, y, size in [(-2.1, -1.04, .76), (2.7, -.16, .92), (3.24, 2.02, .82),
                   (-3.57, 5.0, .96), (1.85, 7.14, .91), (-.53, 11.5, 1.20)]:
    s.oval("Glacial boulder", (x, y, seabed(x, y) + .15 * size),
           (size, .72 * size, .50 * size), rocks[0], rot=(.17, -.19, x), sides=13)

s.group("Kelp plants with looped deformation")
stem = s.mat("Brown kelp stipe", (.17, .123, .040), .50, texture=24)
blades = []
for name, tone in (("Olive kelp", (.13, .186, .035)), ("Golden kelp", (.56, .26, .038)),
                   ("Young green kelp", (.093, .221, .063))):
    material = s.mat(name, tone, .43, texture=26, stretch=(2.5, 2.5, .40))
    shading = s.shader(material)
    shading.inputs["Subsurface Weight"].default_value = .13
    shading.inputs["Subsurface Radius"].default_value = (.25, .60, .15)
    shading.inputs["Subsurface Scale"].default_value = .14
    shading.inputs["Coat Weight"].default_value = .095
    blades.append(material)
materials = [stem, *blades]
layout = [
    (-2.22, -.57, 3.72, .64, .58, .93), (2.32, -.40, 3.31, .62, 2.84, 1.19),
    (-2.86, 1.29, 3.29, -.52, .42, 1.32), (2.85, 1.43, 3.80, .50, 2.75, .91),
    (-1.93, 2.29, 2.82, .38, .64, .84), (2.09, 3.51, 3.42, .42, 3.2, 1.31),
    (-3.50, 3.32, 3.38, .58, .90, 1.18), (3.60, 4.57, 3.36, .67, 2.76, 1.01),
    (-1.46, 5.18, 2.41, -.44, .27, 1.19), (1.24, 6.35, 3.64, .55, 1.95, .91),
    (-2.63, 7.38, 3.78, .46, .17, 1.02), (3.44, 7.02, 2.56, .34, 2.59, 1.31),
]
for _ in range(19):
    layout.append((rng.uniform(-7.3, 7.3), rng.uniform(8.4, 21.4), rng.uniform(2.5, 3.95),
                   rng.uniform(-.60, .66), rng.uniform(0, math.tau), rng.uniform(.85, 1.38)))
for index, (x, y, height, lean, bearing, stiffness) in enumerate(layout):
    s.oval("Kelp holdfast", (x, y, seabed(x, y)), (.16, .16, .067), stem, sides=11)
    add_kelp(s, f"Kelp plant {index + 1:02}", x, y, height, lean, bearing, stiffness, materials)

s.group("Single passing fish")
silver = s.mat("Fish • scaled silver", (.49, .62, .60), .28, metal=.62, texture=77)
blue = s.mat("Fish • blue back and gills", (.057, .191, .204), .37, metal=.29)
ivory = s.mat("Fish • pale underside", (.57, .64, .57), .40, metal=.17)
fin = s.mat("Fish • olive fins", (.157, .238, .161), .36, metal=.23)
iris = s.mat("Fish • gold iris", (.63, .43, .13), .29, metal=.29)
pupil = s.mat("Fish • pupil", (.014, .022, .018), .2)
add_fish(s, silver, blue, ivory, fin, iris, pupil)

s.group("Water surface, visibility and light")
surface = s.mat("Sunlit surface seen from below", (.25, .73, .75))
nodes, links, foam = ripple_coordinates(surface, 1.16, .68, .27)
palette = nodes.new("ShaderNodeValToRGB")
palette.color_ramp.elements[0].color = (.020, .159, .253, 1)
palette.color_ramp.elements[1].color = (.208, .640, .606, 1)
links.new(foam, palette.inputs["Fac"])
glow = nodes.new("ShaderNodeEmission")
links.new(palette.outputs["Color"], glow.inputs["Color"])
position = nodes.new("ShaderNodeNewGeometry")
distance = nodes.new("ShaderNodeVectorMath")
distance.operation = "DISTANCE"
distance.inputs[1].default_value = (-3.2, .8, 4.27)
links.new(position.outputs["Position"], distance.inputs[0])
falloff = nodes.new("ShaderNodeMapRange")
falloff.inputs["From Max"].default_value = 12
falloff.inputs["To Min"].default_value = 1.55
falloff.inputs["To Max"].default_value = .27
links.new(distance.outputs["Value"], falloff.inputs["Value"])
links.new(falloff.outputs["Result"], glow.inputs["Strength"])
rays = nodes.new("ShaderNodeLightPath")
transparent = nodes.new("ShaderNodeBsdfTransparent")
visible_surface = nodes.new("ShaderNodeMixShader")
links.new(rays.outputs["Is Camera Ray"], visible_surface.inputs[0])
links.new(transparent.outputs[0], visible_surface.inputs[1])
links.new(glow.outputs[0], visible_surface.inputs[2])
output = next(node for node in nodes if node.type == "OUTPUT_MATERIAL")
links.new(visible_surface.outputs[0], output.inputs["Surface"])
s.patch("Rippled underside of the water", (-16, 16), (-10, 28), (91, 107),
        lambda x,y: 4.26 + .074 * math.sin(x * 1.6 + y * 2) + .027 * math.sin(x * 4.4 - y * 3.1), surface)
s.gradient_backdrop(26, (.025, .23, .232), (.22, .54, .59), .81)

water = s.mat("Water volume", (.36, .76, .71))
nodes, links = water.node_tree.nodes, water.node_tree.links
nodes.clear()
medium = nodes.new("ShaderNodeVolumeScatter")
medium.inputs["Color"].default_value = (.36, .76, .71, 1)
medium.inputs["Density"].default_value = .029
medium.inputs["Anisotropy"].default_value = .25
absorption = nodes.new("ShaderNodeVolumeAbsorption")
absorption.inputs["Color"].default_value = (.40, .77, .89, 1)
absorption.inputs["Density"].default_value = .035
volume = nodes.new("ShaderNodeAddShader")
links.new(medium.outputs["Volume"], volume.inputs[0])
links.new(absorption.outputs["Volume"], volume.inputs[1])
out = nodes.new("ShaderNodeOutputMaterial")
links.new(volume.outputs[0], out.inputs["Volume"])
s.box("Shallow water column", (0, 9, 1.95), (28, 35, 4.47), water, edge=0)
s.light("Sun slanting through the surface", (-3.5, 1.3, 5.2), (1.1, 5.2, .24), 815, (.78, 1, .81), 2.25)
s.light("Blue fill from open water", (4.8, 7.5, 3.35), (0, 3.2, .9), 365, (.30, .82, 1), 6)
s.light("Soft reflection from the shallows", (-1.2, -3.5, 1.95), (1.2, 2, 1.2), 104, (.42, .80, .77), 4)
speck = s.mat("Suspended plankton", (.33, .58, .44), .72, emission=.13)
drift = s.obj("Slow drift in the water")
particles = []
for _ in range(123):
    radius = rng.uniform(.003, .012)
    particles.append(((rng.uniform(-7, 7), rng.uniform(-2, 15), rng.uniform(.34, 4)),
                      (radius, radius, radius)))
s.balls("Suspended particles", particles, speck, drift, sides=8)
for frame in range(1, FRAMES + 2, 10):
    a = phase(frame)
    key(drift, "location", frame, (.18 * math.sin(a), .11 * math.cos(a), .12 * math.sin(a + 1.4)))

s.camera((.035, -4.65, .59), (-.26, 4.4, 1.84), lens=27)
s.scene.view_settings.exposure = -.32
s.finish(ROOT / "scenes/kelp-forest-at-low-tide/kelp-forest-at-low-tide-generated.blend",
         hero=63, end=FRAMES, samples=48)
