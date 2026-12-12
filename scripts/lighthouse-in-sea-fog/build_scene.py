"""Build a lighthouse diorama with a rotating beam, ocean swells and a bell buoy."""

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
TAU = math.tau
rng = random.Random(632)
s = Stage("Lighthouse in Sea Fog")


def angle(frame):
    return TAU * (frame - 1) / FRAMES


def period_frames(step):
    return range(1, FRAMES + 2, step)


def path_points(radius, z, count=80):
    return [(radius * math.cos(TAU * i / count), radius * math.sin(TAU * i / count), z)
            for i in range(count + 1)]


def rocky_mass(name, center, profile, material, seed, count=13):
    """Build broken basalt shelves from jagged, partly triangulated rings."""
    randomizer = random.Random(seed)
    vertices = []
    for row, (rx, ry, z) in enumerate(profile):
        for j in range(count):
            a = TAU * j / count + .095 * math.sin(row * 1.7 + j * 2.65)
            r = randomizer.uniform(.82, 1.17)
            rz = randomizer.uniform(-.16, .14)
            vertices.append((rx * r * math.cos(a), ry * r * math.sin(a), z + rz))
    faces = []
    for row in range(len(profile) - 1):
        for j in range(count):
            a, b = row * count + j, row * count + (j + 1) % count
            if (row + j) % 3 != 0:
                faces.extend(((a, b, b + count), (a, b + count, a + count)))
            else:
                faces.append((a, b, b + count, a + count))
    faces.append(tuple(range(len(vertices) - count, len(vertices))))
    return s.mesh(name, vertices, faces, material, location=center)


def directional_noise(material, low, high, size):
    nodes, links = material.node_tree.nodes, material.node_tree.links
    coords = nodes.new("ShaderNodeTexCoord")
    noise = nodes.new("ShaderNodeTexNoise")
    ramp = nodes.new("ShaderNodeValToRGB")
    noise.inputs["Scale"].default_value = size
    noise.inputs["Detail"].default_value = 3.2
    ramp.color_ramp.elements[0].color = (*low, 1)
    ramp.color_ramp.elements[1].color = (*high, 1)
    links.new(coords.outputs["Object"], noise.inputs["Vector"])
    links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], s.shader(material).inputs["Base Color"])


def fasten_lantern_panes(radius, bottom, top, material):
    """Use camera-visible panes so the spot can illuminate the fog through the glazing."""
    count = 10
    vertices = [(radius * math.cos(TAU*i/count), radius * math.sin(TAU*i/count), z)
                for z in (bottom, top) for i in range(count)]
    faces = [(i, (i + 1) % count, (i + 1) % count + count, i + count)
             for i in range(count)]
    s.mesh("Lantern room • amber panes", vertices, faces, material, location=(tx, ty, 0))


s.world((.16, .29, .42), .29)
s.group("Water and broken surf")
sea = s.mat("Cold sea • moving glossy swells", (.030, .083, .12), .19, .25)
sh = s.shader(sea)
nodes, links = sea.node_tree.nodes, sea.node_tree.links
coords = nodes.new("ShaderNodeTexCoord")
bump = nodes.new("ShaderNodeBump")
bump.inputs["Strength"].default_value = .28
bump.inputs["Distance"].default_value = .112
noise = nodes.new("ShaderNodeTexNoise")
noise.noise_dimensions = "4D"
noise.inputs["Scale"].default_value = 7.5
noise.inputs["Detail"].default_value = 2.1
warp = nodes.new("ShaderNodeVectorMath")
warp.operation = "MULTIPLY"
warp.inputs[1].default_value = (1.4, .54, .72)
links.new(coords.outputs["Object"], warp.inputs[0])
links.new(warp.outputs["Vector"], noise.inputs["Vector"])
links.new(noise.outputs["Fac"], bump.inputs["Height"])
links.new(bump.outputs["Normal"], sh.inputs["Normal"])
for f in period_frames(6):
    key(noise.inputs["W"], "default_value", f, .63 + .55 * math.sin(angle(f)))


def wave_phase(x, y):
    return .83 * x + 1.17 * y


def wave_height(x, y, theta):
    return .081 * math.sin(wave_phase(x, y) + theta) + .030 * math.sin(2.15 * x - 2.22 * y)


ocean = s.patch("Open water", (-29, 29), (-23, 37), (171, 171),
                lambda x, y: .030 * math.sin(2.15 * x - 2.22 * y), sea)
ocean.shape_key_add(name="Still water")
swell = ocean.shape_key_add(name="Swell height")
roll = ocean.shape_key_add(name="Swell travel")
for vert, crest, trough in zip(ocean.data.vertices, swell.data, roll.data):
    x, y = vert.co[:2]
    crest.co.z += .081 * math.sin(wave_phase(x, y))
    trough.co.z += .081 * math.cos(wave_phase(x, y))
for deformation in (swell, roll):
    deformation.slider_min = -1
for f in period_frames(6):
    key(swell, "value", f, math.cos(angle(f)))
    key(roll, "value", f, math.sin(angle(f)))
foam = s.mat("Torn sea foam", (.42, .59, .59), .73, emission=.10)
surf = s.obj("Foam moving with the swell")
foam_patches = []
for i in range(39):
    a = rng.uniform(3.06, 5.57)
    radius = rng.uniform(1.02, 1.12)
    x, y = -3.37 + radius * 4.42 * math.cos(a), 2.94 + radius * 3.95 * math.sin(a)
    z = rng.uniform(.028, .099)
    size = rng.uniform(.065, .17)
    foam_patches.append(((x, y, z), (size, size * .34, .010)))
s.balls("Foam around the rock platform", foam_patches, foam, surf, sides=8)
for start, radius, span in ((3.55, 1.02, .22), (4.15, 1.13, .38),
                            (4.78, 1.02, .23), (5.30, .98, .18)):
    points = []
    for i in range(19):
        a = start + span*i/18
        edge = radius + .025*math.sin(27*a) + .019*math.cos(41*a)
        x, y = -3.37 + edge*4.42*math.cos(a), 2.94 + edge*3.95*math.sin(a)
        points.append((x, y, .047 + .028*math.sin(a*24)))
    s.tube("Broken foam line", points, .018, foam, surf)
for f in period_frames(6):
    a = angle(f)
    key(surf, "location", f, (.05 * math.sin(a), .063 * math.cos(a), .045 * math.sin(2*a)))

s.group("Tidal rocks and path")
stone = s.mat("Wet basalt • broken slate surfaces", (.067, .092, .108), .32, texture=15)
directional_noise(stone, (.023, .038, .055), (.14, .164, .169), 1.6)
stone_light = s.mat("Paler fractured seams", (.124, .149, .151), .40, texture=24)
moss = s.mat("Salt-tolerant grass", (.121, .148, .067), .85, texture=11)
block = s.mat("Weathered foundation stone", (.157, .173, .173), .77, texture=23)
rocky_mass("Headland • fractured basalt", (-3.37, 2.94, 0),
           ((4.45, 4.03, -.24), (4.03, 3.53, .46), (3.29, 3.13, 1.18), (2.22, 2.08, 1.67)),
           stone, 907, 17)
rocky_mass("Lower slate shelf", (-3.54, -.32, 0),
           ((2.12, 1.71, -.29), (1.79, 1.47, .46), (1.29, .95, .81)), stone, 52, 12)
rocky_mass("Windward shoulder", (-5.23, 3.14, 0),
           ((3.53, 2.76, -.09), (2.47, 2.08, 1.17), (1.18, 1.27, 1.73)), stone, 716, 13)
for i in range(20):
    a = rng.uniform(3.10, 5.91)
    r = rng.uniform(.55, 1.01)
    x = -3.65 + r * 3.60 * math.cos(a)
    y = 2.04 + r * 2.77 * math.sin(a)
    z = (1.03 - .71 * r) + rng.uniform(-.11, .10)
    size = rng.uniform(.24, .69)
    rocky_mass("Basalt rubble", (x, y, z),
               ((size, size*.67, -.18), (size*.76, size*.61, .16), (size*.54, size*.41, size*.72)),
               stone if i % 3 else stone_light, 210 + i, 8)
for i in range(10):
    x, y = -4.95 + rng.uniform(-.71, .6), 2.91 + rng.uniform(-.92, .57)
    s.oval("Grass clinging to the high shelf", (x,y, 1.69), (.31,.23,.06), moss, sides=12)

s.group("Masonry lighthouse and service door")
tx, ty = -2.88, 2.88
ivory = s.mat("Limewashed tower", (.56, .57, .48), .73, texture=28)
directional_noise(ivory, (.325, .350, .31), (.72, .677, .55), 2.7)
red = s.mat("Faded oxblood paint", (.34, .066, .039), .64, texture=25)
directional_noise(red, (.19, .022, .018), (.44, .106, .051), 3.8)
iron = s.mat("Dark iron rail and hardware", (.048, .061, .069), .36, .55, texture=19)
brass = s.mat("Tarnished bell bronze", (.44, .25, .088), .29, .72)
cream = s.mat("Warm window and door light", (1, .55, .19), .32, emission=3.7)
for name, profile, material in (
    ("Foundation plinth", [(1.16, 1.43), (1.13, 1.66), (.94, 1.79), (.94, 1.91)], block),
    ("Tapered masonry shaft", [(.83,1.83), (.81,2.08), (.685,3.27)], ivory),
    ("Oxblood daymark", [(.685,3.27), (.595,4.13)], red),
    ("Upper white shaft", [(.595,4.13), (.525,4.83)], ivory),
    ("Stone corbels and gallery deck", [(.52,4.77), (.67,4.85), (.79,4.94), (.83,5.05), (.83,5.12)], block),
    ("Gallery floor rim", [(.825,5.05), (.845,5.08), (.845,5.14), (.823,5.17)], iron),
):
    s.lathe(name, (tx,ty,0), profile, material, 54)
for i in range(10):
    a = TAU * i / 10
    x, y = tx + .78 * math.cos(a), ty + .78 * math.sin(a)
    s.tube("Gallery guardrail post", [(x,y,5.14),(x,y,5.50)], .026, iron)
for z in (5.31, 5.50):
    s.tube("Gallery guardrail ring", [(tx+x,ty+y,h) for x,y,h in path_points(.78,z)], .021, iron)
door_y = ty - .799
s.box("Service door • thick stone frame", (tx, door_y, 2.28), (.59,.14,.84), block, .058)
s.box("Service door • warm glass", (tx,door_y-.078,2.32), (.35,.038,.61), cream, .028)
for side in (-1,1):
    s.box("Service door jamb", (tx+.192*side,door_y-.11,2.30), (.05,.064,.66), iron, .008)
s.box("Service door kick plate", (tx,door_y-.108,2.025), (.41,.067,.13), iron, .011)
s.box("Door muntin", (tx,door_y-.112,2.43), (.37,.065,.041), iron, .006)
s.oval("Brass door handle", (tx+.125,door_y-.15,2.28), (.029,.029,.033), brass, sides=14)
for i in range(5):
    s.box("Weathered stone step", (tx+.076*i,door_y-.25-.22*i,1.768-.125*i),
          (.73+.046*i,.29,.22), block,.025)
s.light("Warm pool outside the service door", (tx,door_y-.30,2.24),
        (tx+.4,door_y-1.5,.79), 71,(1,.35,.095), .19,"POINT")

s.group("Lantern, copper roof and rotary optic")
glass = s.mat("Lantern panes • warm beveled glass", (.86,.47,.18), .24)
nodes, links = glass.node_tree.nodes, glass.node_tree.links
lens_rays = nodes.new("ShaderNodeLightPath")
clear = nodes.new("ShaderNodeBsdfTransparent")
mixer = nodes.new("ShaderNodeMixShader")
thermal = nodes.new("ShaderNodeEmission")
thermal.inputs["Color"].default_value = (1.0,.59,.23,1)
thermal.inputs["Strength"].default_value = 1.55
links.new(lens_rays.outputs["Is Camera Ray"], mixer.inputs[0])
links.new(clear.outputs[0], mixer.inputs[1])
links.new(thermal.outputs[0], mixer.inputs[2])
links.new(mixer.outputs[0], next(node for node in nodes if node.type == "OUTPUT_MATERIAL").inputs["Surface"])
fasten_lantern_panes(.465, 5.20, 5.94, glass)
for i in range(10):
    a = TAU*i/10
    x,y=tx+.47*math.cos(a),ty+.47*math.sin(a)
    s.tube("Glazing mullion", [(x,y,5.18),(x,y,5.95)], .029, iron)
for z in (5.20,5.60,5.93):
    s.tube("Glazing ring",[(tx+x,ty+y,h) for x,y,h in path_points(.467,z,10)],.025,iron)
roof = s.mat("Verdigris copper roof", (.077,.184,.167), .49, .48, texture=26)
s.lathe("Copper lantern roof", (tx,ty,0), [(.545,5.93),(.548,6.00),(.438,6.20),(.228,6.38),
                                        (.081,6.48),(.055,6.61)],roof,54)
for i in range(10):
    a=TAU*i/10
    s.tube("Folded copper roof seam",[(tx+r*math.cos(a),ty+r*math.sin(a),z)
           for r,z in ((.549,6.003),(.440,6.203),(.232,6.383),(.083,6.485))],.014,iron)
s.oval("Finial", (tx,ty,6.59),(.067,.067,.12),brass)
s.tube("Lightning rod", [(tx,ty,6.60),(tx,ty,6.89)], .014, iron)

s.group("Offshore bell buoy")
bx, by = 4.60, .28
ox = s.mat("Buoy • chipped vermilion", (.55,.065,.029), .46, .22, texture=28)
directional_noise(ox,(.26,.024,.019),(.67,.11,.046),5)
faded = s.mat("Buoy • pale reflective band", (.71,.64,.45), .49, .21, texture=25)
buoy = s.obj("Bell buoy • swell rig", location=(bx,by,0))
s.lathe("Floating steel hull", (0,0,0), [(.31,-.21),(.51,-.10),(.54,.043),(.50,.14),(.34,.22)], ox,48,parent=buoy)
s.lathe("Waterline guard band", (0,0,0), [(.53,-.008),(.55,.024),(.541,.075)],faded,48,parent=buoy)
s.lathe("Pedestal on buoy", (0,0,0),[(.30,.20),(.20,.29),(.14,.39)],iron,30,parent=buoy)
for i in range(4):
    a = TAU*i/4 + .36
    s.tube("Triangulated cage post", [(.373*math.cos(a),.373*math.sin(a),.17),
                                      (.215*math.cos(a),.215*math.sin(a),.94),
                                      (.183*math.cos(a),.183*math.sin(a),1.13)],.027,ox,buoy)
for r,z in ((.28,.56),(.211,.96),(.189,1.12)):
    s.tube("Round stiffening ring",path_points(r,z,34),.022,ox,buoy)
s.lathe("Buoy bell", (0,0,0),[(.143,.68),(.146,.71),(.103,.74),(.079,.87),(.049,.93)],brass,42,parent=buoy)
s.oval("Bell clapper", (0,0,.662),(.035,.035,.065),iron,buoy,sides=15)
s.lathe("Buoy roof", (0,0,0),[(.24,1.11),(.25,1.16),(.025,1.28)],ox,36,parent=buoy)
s.tube("Lift ring",[(.055*math.cos(i*TAU/32),0,1.303+.053*math.sin(i*TAU/32)) for i in range(33)],
       .011,iron,buoy)
for f in period_frames(6):
    a = angle(f)
    key(buoy,"location",f,(bx+.062*math.sin(a),by+.072*math.cos(a),wave_height(bx,by,a)))
    key(buoy,"rotation_euler",f,(.14*math.sin(a+.37),.17*math.cos(a+.22),.10*math.sin(a-.54)))

s.group("Sea fog and beams")
s.gradient_backdrop(29,(.114,.206,.312),(.034,.064,.139),.70)
s.collection.objects["Distant sky gradient"].scale.z = 4.0
fog = s.mat("Marine fog • fine volume", (.64,.70,.76))
nodes, links = fog.node_tree.nodes, fog.node_tree.links
nodes.clear()
medium = nodes.new("ShaderNodeVolumeScatter")
medium.inputs["Color"].default_value = (.55,.64,.76,1)
medium.inputs["Density"].default_value = .032
medium.inputs["Anisotropy"].default_value = .21
out = nodes.new("ShaderNodeOutputMaterial")
links.new(medium.outputs["Volume"],out.inputs["Volume"])
s.box("Fog bank", (0,7,4.15), (39,45,10),fog,0)
bowl = (tx,ty,5.74)
pivot = s.obj("Rotating lighthouse optic", location=bowl)
target = Vector((bx,by,.72))
aim = target - Vector(bowl)
# Place the light above the gallery and clear of the glazing mullions.
emitter = Vector((aim.x, aim.y, 0)).normalized() * .58
beam = s.light("Lighthouse • main sweeping beam", emitter, aim, 4800,
               (1,.68,.32), .13, "SPOT")
beam.parent = pivot
beam.data.spot_size = math.radians(18)
beam.data.spot_blend = .38
core = s.light("Lighthouse • tight Fresnel core", emitter, aim, 1850,
               (1,.81,.49), .07, "SPOT")
core.parent = pivot
core.data.spot_size = math.radians(8.6)
core.data.spot_blend = .53
for f in period_frames(5):
    key(pivot,"rotation_euler",f,(0,0,angle(f)-math.pi))

s.light("Clouded evening fill", (4,-5,9),(0,1,2),542,(.42,.63,1),8.5)
s.light("Pale light from the sea", (-2,7,7),(-2,0,2.8), 430,(.5,.72,1),6.6)
s.light("Warm tone at the horizon", (-12,7,4),(-2,1,1), 235,(1,.49,.24),7.0)
s.camera((.19,-14.45,1.72),(.35,2.16,3.30),lens=33)
s.scene.view_settings.exposure = -.19
s.finish(ROOT/"scenes/lighthouse-in-sea-fog/lighthouse-in-sea-fog-generated.blend",hero=60,end=FRAMES,samples=56)
