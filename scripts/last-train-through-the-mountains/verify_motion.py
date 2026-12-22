"""Check the five-second study or extended route after reopening the blend."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import check_line
import check_cameras
import check_weather
import mountain_line as line
from math import hypot, sin, cos, atan2, pi
import bpy
import numpy as np
from mathutils import Vector

s = bpy.context.scene
train = bpy.data.collections['03 | Mountain express'].objects
vehicles = sorted([o for o in train if 'station' in o],key=lambda o:-o['station'])
wheels = [o for o in train if 'radius' in o]
drivers = sorted([o for o in wheels if o.name.startswith('Driving')],key=lambda o:o.location.x)
bars = sorted([o for o in train if o.name.startswith('Drawbar')],key=lambda o:o.name)
assert (len(vehicles),len(wheels),len(drivers),len(bars)) == (6,27,4,5)
assert len([o for o in train if 'half_span' in o]) == 12
route = s.frame_end==1080
saved = line.HERO if route else 1
assert (s.frame_start,s.render.fps,s.frame_current)==(1,24,saved)
assert s.frame_end in (120,1080)
car = vehicles[0]
max_offset = pin_error = link_error = 0
min_gap = 10
wayside = 'Skardli halt' in ' '.join(c.name for c in s.collection.children)
weather = check_weather.Weather(s) if s.get('effects_phase') else None
edit = check_cameras.Edit(s) if s.get('cut_version') else None
if route:
    check_line.corridor(s)
    if wayside:
        assert len([o for o in s.objects if o.name.startswith('Rail beam') and o.parent==car])==2
        assert bpy.data.objects['Sooted bore and keyed arch']
        assert bpy.data.objects['Granite platform and oak decking']
for f in range(1,s.frame_end+1):
    s.frame_set(f)
    if route:
        view = "Valley overlook" if 481<=f<673 else "Route survey"
        if wayside:
            if f<340:
                view = 'Portal approach' if f<289 else 'Out of the mountain'
            if 730<=f<961:
                view = 'Skardli from the valley' if f<817 else 'Platform edge'
            if weather:
                weather.check(f)
            else:
                assert bpy.data.objects['Steam pulse 00'].hide_render == (line.offset(f)+8.34<=line.PORTAL)
        if edit:
            edit.check(s,f,vehicles)
        else:
            assert s.camera.name == view, (f,s.camera.name)
    else:
        assert s.camera.name.startswith('Valley' if f<37 else 'Running gear')
    distance = line.offset(f) if route else (f-1)*3.45/24
    for body in vehicles:
        x,y,_ = body.matrix_world.translation
        station = check_line.project(x,y)[0] if route else 136*atan2(x,136-y)
        assert abs(station-body['station']-distance)<.006, (f,body.name,station,distance)
    for wheel in wheels:
        r = wheel['radius']
        assert abs(wheel.rotation_euler.y-distance/r)<.0001
        for side in (-1,1):
            x,y,z = wheel.matrix_world @ Vector((0,.752*side,0))
            d,lat = check_line.project(x,y) if route else (136*atan2(x,136-y),136-hypot(x,136-y))
            offset = abs(lat-.752*side)
            max_offset = max(max_offset,offset)
            assert abs(z-r)<.0001 and offset < .017, (f,wheel.name,x,y,z,r,d,offset)
            assert line.START < d < line.END
    for side in (-1,1):
        def part(name):
            return next(o for o in train if o.name.startswith(name) and o['side']==side)
        coupling = part('Coupling rod')
        main = part('Main connecting rod')
        slide = part('Crosshead and piston')
        for i,wheel in enumerate(drivers):
            pin = Vector((.14,side*1.054,-.345))
            if side>0:
                pin.x,pin.z = pin.z,-pin.x
            joint = coupling.matrix_world @ Vector(((i-1)*1.66,0,0))
            pin_error = max(pin_error,(wheel.matrix_world @ pin-joint).length)
        assert (main.location.xz-coupling.location.xz).length<.00005
        wrist = main.matrix_world @ Vector((-.375,0,3.52) if route else (3.52,0,.375))
        pin_error = max(pin_error,(wrist-slide.matrix_world.translation).length)
        assert 2.32<slide.location.x<3.11
    for i,bar in enumerate(bars):
        a,b = vehicles[i:i+2]
        q = b.matrix_world @ Vector((bar['back_pin'],0,1))
        tip = bar.matrix_world @ Vector((bar['length'],0,0))
        link_error = max(link_error,(tip-q).length)
        # Project the corners of adjacent end faces onto the angle bisector.
        # Exclude the drawbar itself. Include buffer heads and gangways.
        axis = (a.matrix_world.translation-b.matrix_world.translation).normalized()
        back_extent = (5.16,2.714,7.60)[min(i,2)]
        front_extent = 2.714 if i==0 else 7.755
        def face(body, x):
            return [(body.matrix_world @ Vector((x,y,1))).dot(axis) for y in (-1.55,1.55)]
        gap = min(face(a,-back_extent))-max(face(b,front_extent))
        min_gap = min(min_gap,gap)
    assert all(d.is_valid for o in train if o.animation_data for d in o.animation_data.drivers)
s.frame_set(saved)
print(s.frame_end,'frames. Peak errors in mm: wheel centre %.3f, rod %.4f, drawbar %.4f. Minimum projected end gap %.2f mm.' %
      (1000*max_offset,1000*pin_error,1000*link_error,1000*min_gap))
assert pin_error<.0001 and link_error<.0001 and min_gap>.001

if route:
    print('Route checks passed')

# Cull distant stands before checking individual vertices in the swept corridor.
cache = {}
clearance = float('inf')
for tree in ([] if route else s.objects):
    if tree.name.split('.')[0] not in {'Birch','Spruce'}:
        continue
    x,y,z = tree.location
    if abs(hypot(x,136-y)-136)>9 or z>5 or z+tree.scale.z*1.35<0:
        continue
    if tree.data.name not in cache:
        coords = np.empty(3*len(tree.data.vertices),dtype=np.float32)
        tree.data.vertices.foreach_get('co',coords)
        cache[tree.data.name] = coords.reshape((-1,3))
    mat = np.array(tree.matrix_world)
    x,y,z = (cache[tree.data.name]@mat[:3,:3].T + mat[:3,3]).T
    position = 136*np.arctan2(x,136-y)
    mask = (position>-69)&(position<28)&(z>0)&(z<4.6)
    if np.any(mask):
        clearance = min(clearance,np.min(np.abs(np.hypot(x[mask],136-y[mask])-136)))
if not route:
    print('Closest sampled vegetation vertex to track centre: %.3f m'%clearance)
    assert clearance>2
