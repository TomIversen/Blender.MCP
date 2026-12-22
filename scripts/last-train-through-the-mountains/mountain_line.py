"""Route geometry and motion for the 45-second mountain crossing.

Chainage is signed distance along the centre line. Positive lateral offsets
point to the left of the train. The viaduct midpoint is chainage zero.
"""
from math import atan2, sin, cos, hypot, sqrt
import random

import bpy
from mathutils import Vector

START, END = -340, 250
BRIDGE = 67.0
BEND = 122.0
R = 136.0
EXIT_RADIUS = 148.0
HERO = 577
SPEED = 10.5
PORTAL = -115.6
PLATFORM = 98.0
SPUR = 137.0


def pose(d):
    """Return x, y and heading. Straight segments share the arc tangents."""
    a = max(-BRIDGE,min(d,BRIDGE))/R
    tangent = min(d,BEND)-a*R
    x = R*sin(a)+tangent*cos(a)
    y = R*(1-cos(a))+tangent*sin(a)
    if d>BEND:
        b = a+(d-BEND)/EXIT_RADIUS
        x += EXIT_RADIUS*(sin(b)-sin(a))
        y += EXIT_RADIUS*(cos(a)-cos(b))
        a = b
    return x,y,a


def point(d,lateral=0,z=0):
    x,y,a = pose(d)
    return x-lateral*sin(a),y+lateral*cos(a),z


def offset(frame):
    return (frame-HERO)*SPEED/24


def chord(d,half):
    if not half:
        return pose(d)
    x,y,_ = pose(d-half)
    u,v,_ = pose(d+half)
    return (x+u)/2,(y+v)/2,atan2(v-y,u-x)


def pin(body,x):
    u,v,a = body
    return u+x*cos(a),v+x*sin(a)


def bake(ob, channels, rows):
    """Write ordinary linear F-curves, keeping the rig portable without callbacks."""
    action = bpy.data.actions.new(ob.name+' | route')
    ob.animation_data_create().action = action
    slot = action.slots.new('OBJECT',ob.name)
    ob.animation_data.action_slot = slot
    bag = action.layers.new('Route').strips.new(type='KEYFRAME').channelbags.new(slot)
    for (path,idx),values in zip(channels,zip(*rows)):
        fc = bag.fcurves.new(data_path=path,index=idx)
        keys = fc.keyframe_points
        keys.add(len(rows))
        keys.foreach_set('co',[n for k,v in enumerate(values,1) for n in (k,v)])
        for key in keys:
            key.interpolation = 'LINEAR'
        fc.update()


def travel(scene,vehicles,plumes):
    # Sample every output frame, including the transition between radii.
    distances = [offset(f) for f in range(1,scene.frame_end+1)]
    transforms = [('location',0),('location',1),('rotation_euler',2)]
    rows = []
    for index,car in enumerate(vehicles):
        span = (1.86,1.41,5.3)[min(index,2)]
        positions = [chord(car['station']+d,span) for d in distances]
        rows.append(positions)
        bake(car,transforms,positions)
        for truck in car.children:
            if 'half_span' not in truck:
                continue
            samples = []
            for d,(x,y,a) in zip(distances,positions):
                u,v,b = chord(car['station']+d+truck.location.x,truck['half_span'])
                samples.append(((u-x)*cos(a)+(v-y)*sin(a),
                                (v-y)*cos(a)-(u-x)*sin(a), b-a))
            bake(truck,transforms,samples)

    # The drawgear takes up the small change in separation through the bends.
    for i in range(5):
        bar = bpy.data.objects['Drawbar %d'%(i+1)]
        samples = []
        for front,back in zip(rows[i],rows[i+1]):
            x,y = pin(front,bar['front_pin'])
            u,v = pin(back,bar['back_pin'])
            # Use an unwrapped angle near pi, avoiding a full spin at each tangent.
            a = front[2]
            dx = (u-x)*cos(a)+(v-y)*sin(a)
            dy = (v-y)*cos(a)-(u-x)*sin(a)
            samples.append((atan2(-dy,-dx)+3.141592653589793,hypot(dx,dy)/bar['length']))
        bake(bar,[('rotation_euler',2),('scale',0)],samples)

    # Keep the chimney aligned for route previews. Phase 8.4 replaces these
    # transported poses with the time-dependent exhaust.
    for plume in plumes:
        x,y,z = plume.location
        positions = []
        for d in distances:
            u,v,a = pose(x+d)
            px,py,pa = pose(x)
            dx,dy = x-px,y-py
            positions.append((u+dx*cos(a-pa)-dy*sin(a-pa),
                              v+dx*sin(a-pa)+dy*cos(a-pa)))
        bake(plume,transforms[:2],positions)
    # Inspection view for the unfinished shots. Keep the approved bridge angle.
    survey = bpy.data.objects.new('Route survey',bpy.data.cameras.new('Survey lens'))
    scene.collection.objects.link(survey)
    survey.data.lens = 40
    survey.data.clip_end = 1500
    views = []
    for d in distances:
        eye = Vector(point(d+17,-33,37))
        dx,dy,dz = Vector(point(d-5,0,1))-eye
        views.append((*eye,atan2(hypot(dx,dy),-dz),atan2(dy,dx)-1.57079632679))
    bake(survey,[('location',i) for i in range(3)]+[('rotation_euler',0),('rotation_euler',2)],views)
    scene.timeline_markers.clear()
    for f,name in [(1,'River'),(145,'Tunnel'),(289,'Portal exit'),(481,'Bridge'),
                   (HERO,'Approved frame'),(673,'Drivers'),(817,'Station'),(961,'Rock spur')]:
        marker = scene.timeline_markers.new(name,frame=f)
        if f in (1,673):
            marker.camera = survey
        if f==481:
            marker.camera = bpy.data.objects['Valley overlook']
    scene.frame_set(HERO)


def terrain(b):
    """Continue the banks in track coordinates with a level station bench."""
    rng = random.Random(805)
    b.group('06 | Mountain line')
    soil = b.mat('Heather and grit',(.135,.107,.048),2.8)

    def land(d,y):
        side = abs(y)
        level = max(0,min(1,(abs(d)-51)/16))
        toe = -.243-(1-level)*5.6
        if side<=2:
            return toe
        f = min(1,(side-2)/4)
        if d>0 and y>0 and 72<d<121:
            f *= 1-max(0,min(1,(d-72)/6,(121-d)/6))*max(0,min(1,(24-side)/7))
        rise = min(1,(side-2)/14)
        ravine = (-.56 if y<0 else .49)*min(45,side-2)
        if d<0:
            ravine += max(0,1-abs(d-PORTAL)/27)*rise*(26 if y>0 else 20)
        if d>0 and y<0:
            ravine += max(0,1-abs(d-SPUR)/19)*rise*34
        detail = 5.8*b.fb(.046*d,.067*y)+1.18*b.fb(.34*d,.31*y)
        return toe+f*(ravine+detail*rise)

    for lo,hi,label in ((START-20,-51,'Western cutting'),(51,END+14,'Eastern valley')):
        b.g = b.Parts()
        def vertex(i,j):
            d = lo+i*.75
            y = j-57
            return point(d,y,land(d,y))
        b.surface(115,int((hi-lo)/.75)+1,vertex,soil)
        b.weathered_surface(label)
        # Continuous support under the rails between the masonry and the banks.
        b.g = b.Parts()
        for i in range(lo,hi):
            if abs(i+.5)<BRIDGE:
                continue
            b.box(i+.5,0,-2.41,1,4.16,4.34,b.rock)
        b.bend()
        b.g.finish(label+' | formation')
        for _ in range(int((hi-lo)*6)):
            d = rng.uniform(lo,hi)
            y = rng.choice((-1,1))*rng.uniform(6.8,51)
            if 71<d<122 and 0<y<24:
                continue
            h = rng.uniform(3,12)
            x1,y1,z1 = point(d,y,land(d,y))
            b.plant(x1,y1,z1,h)

    # Rock teeth on both shoulders of the western cut and the final spur.
    for center,side in ((PORTAL,-1),(PORTAL,1),(SPUR,-1)):
        b.g = b.Parts()
        for _ in range(162):
            d = center+rng.uniform(-17,17)
            y = side*rng.uniform(6.3,21)
            z = land(d,y)
            h = rng.uniform(2,6)*(1-abs(d-center)/23)
            r = rng.uniform(1.2,3.1)
            b.rod(point(d,y,z-5),point(d+.61,y,z+h),r,b.rock,7,r*.69)
        b.weathered_surface('Gneiss outcrop')
    for d,name in ((PORTAL,'Portal threshold'),(PLATFORM,'Station midpoint'),(SPUR,'Exit spur')):
        marker = b.obj(name,None)
        marker.location = point(d,0,.3)
        marker.rotation_euler.z = pose(d)[2]
        marker.empty_display_type = 'ARROWS'
        marker['chainage'] = d
