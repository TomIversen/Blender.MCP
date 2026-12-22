"""Geometry checks shared by the full route and the crossing study."""
from math import cos, sin, atan2, hypot
import numpy as np
import mountain_line as line

west,east,exit_start = [line.pose(d) for d in (-67,67,122)]


def project(x,y):
    """Signed chainage and lateral distance on the four track sections."""
    u,v,a = west
    w = (x-u)*cos(a)+(y-v)*sin(a)
    if w <= 0:
        return w-67, (y-v)*cos(a)-(x-u)*sin(a)
    u,v,a = east
    e = (x-u)*cos(a)+(y-v)*sin(a)
    if e <= 0:
        return 136*atan2(x,136-y),136-hypot(x,y-136)
    if e <= 55:
        return 67+e,(y-v)*cos(a)-(x-u)*sin(a)
    u,v,a = exit_start
    dx = x-u+148*sin(a)
    dy = v+148*cos(a)-y
    return 122+148*(atan2(dx,dy)-a),148-hypot(dx,dy)


def corridor(scene):
    """Test terrain and vegetation vertices inside the train height envelope."""
    cache = {}
    nearest = {}
    for obj in scene.objects:
        if obj.type!='MESH' or not obj.users_collection[0].name.startswith(('04','06','07','08')):
            continue
        x,y,z = obj.location
        category = obj.name.split('.')[0]
        if category in ('Birch','Spruce'):
            if abs(project(x,y)[1])>10 or z>5 or z+obj.scale.z*1.4<0:
                continue
        if obj.data.name not in cache:
            coords = np.empty(3*len(obj.data.vertices),dtype=np.float32)
            obj.data.vertices.foreach_get('co',coords)
            cache[obj.data.name] = coords.reshape((-1,3))
        mat = np.array(obj.matrix_world)
        x,y,z = (cache[obj.data.name]@mat[:3,:3].T+mat[:3,3]).T
        mask = (z>-.024)&(z<4.63)
        x,y = x[mask],y[mask]
        if not x.size:
            continue
        u,v,a = west
        w = (x-u)*cos(a)+(y-v)*sin(a)
        west_side = (y-v)*cos(a)-(x-u)*sin(a)
        u,v,a = east
        e = (x-u)*cos(a)+(y-v)*sin(a)
        east_side = (y-v)*cos(a)-(x-u)*sin(a)
        u,v,a = exit_start
        bend = 148-np.hypot(x-u+148*sin(a),y-v-148*cos(a))
        side = np.where(w<0,west_side,np.where(e<=0,136-np.hypot(x,y-136),
                                               np.where(e<=55,east_side,bend)))
        # Restrict before taking the minimum, including meshes spanning an endpoint.
        bx,by,ba = line.pose(line.END)
        mask = (w>=line.START+67)&((e<=55)|((x-bx)*cos(ba)+(y-by)*sin(ba)<=0))
        if not mask.any():
            continue
        k = np.argmin(np.where(mask,np.abs(side),np.inf))
        d,gap = project(x[k],y[k])
        if abs(gap)<nearest.get(category, (1000,))[0]:
            nearest[category] = (abs(gap),d,obj.name)
    print('Nearest geometry by category',sorted(nearest.values())[:12])
    assert min(nearest.values())[0]>1.77, 'Route obstruction'
