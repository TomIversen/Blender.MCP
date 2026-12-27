"""Check the landing, fold sequence, framing and ripple controls in the saved project."""
import bpy
from math import radians, pi
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

s = bpy.context.scene
assert s.frame_current == s.frame_start == 1 and s.frame_end == 192
assert s.render.fps / s.render.fps_base == 24
assert s.render.engine == 'CYCLES' and s.cycles.device == 'GPU'
ship = s.objects['Red Five']
skids = [o for o in s.objects if o.name.startswith('Landing skid')]
foils = [o for o in s.objects if o.name.endswith(' foil')]
tips = [o for o in s.objects if o.name.startswith(('Nose cap','Cannon housing'))]
assert len(skids)==3 and len(foils)==4 and len(tips)==5
nodes = bpy.data.materials['Runway • rainwater'].node_tree.nodes
waves = next(n for n in nodes if n.label=='Downwash')
strength = []
margin = 1
for f in range(1,193):
    s.frame_set(f)
    strength.append(waves.outputs[0].default_value)
    for pad in skids:
        lowest = min((pad.matrix_world @ Vector(p)).z for p in pad.bound_box)
        assert lowest >= -1e-5, (f,pad.name,lowest)
        if f == 1:
            assert abs(lowest)<1e-5
        if f >= 112:
            assert abs(pad.parent.rotation_euler.x-pi/2)<.001
    for foil in foils:
        direction = (1 if 'Port' in foil.name else -1)*(1 if 'upper' in foil.name else -1)
        angle = direction*foil.rotation_euler.y
        assert -.001 <= angle <= radians(13.41)
        if f <= 111:
            assert angle < .001
        if f >= 180:
            assert abs(angle-radians(13.4))<.001
    for tip in tips:
        for p in tip.bound_box:
            x,y,z = world_to_camera_view(s,s.camera,tip.matrix_world @ Vector(p))
            assert z > 0
            margin = min(margin,x,1-x,y,1-y)
assert ship.location.z > 5 and margin>0 and strength[-1]>10*strength[0]
print(f'192 frames verified. Minimum nose and cannon housing margin {margin:.2%}')
s.frame_set(1)
