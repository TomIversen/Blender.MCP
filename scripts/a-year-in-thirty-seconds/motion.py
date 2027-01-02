"""Seasonal timing in frames, including the trajectories across the lake."""
from math import sin, cos, pi
from scene_tools import key


def animate(obj, prop, keys):
    for frame, value in keys:
        key(obj, prop, frame, value)


def color(socket, keys):
    animate(socket, 'default_value', [(f, (*rgb, 1)) for f, rgb in keys])


def drift(ob, origin, first, duration, distance, size, phase, landing):
    x, y, z = origin
    for i in range(17):
        t = i / 16
        f = first + round(duration * t)
        flutter = sin(pi*t)
        p = (x + distance*t + .42*flutter*sin(phase+11*t),
             y + (landing-y)*t + .23*flutter*cos(phase+13*t),
             .013 + (z-.013)*(1-t) + .18*flutter*sin(phase+17*t))
        key(ob, 'location', f, p)
        key(ob, 'rotation_euler', f, (flutter*1.5, flutter*sin(t*14), phase+8*t))
    key(ob, 'location', first+duration+39, (x+distance+.38, landing-.1, .013))
    animate(ob, 'scale', [(first-5,(0,)*3), (first+3,(size,)*3),
                          (first+duration+19,(size,)*3), (first+duration+39,(0,)*3)])


def canopy(ob, delay, rng):
    """Scale blades about individual petioles and bend tips in a breeze."""
    basis = ob.shape_key_add(name='Open')
    closed = ob.shape_key_add(name='Dormancy')
    wind = ob.shape_key_add(name='Lake breeze')
    for j in range(0,len(basis.data),6):
        stem = basis.data[j].co.copy()
        for i in range(j,j+6):
            closed.data[i].co = stem
            p = wind.data[i].co
            p.x += .22*(p.z-stem.z)
            p.z -= .32*(p.x-stem.x)
    animate(closed,'value',[(1,1),(48+delay,1),(185+delay,.27),(265+delay,0),
                             (436+delay,0),(548+delay//4,1),(720,1)])
    animate(wind,'value',[(i, rng.uniform(.03,1)) for i in range(184,436,13)] + [(1,0),(155,0),(471,0),(720,0)])


