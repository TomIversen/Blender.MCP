"""The Impossible Machine. One-based frames, counter dimensions in scene units."""
from math import pi, sin, cos, acos, asin, atan2, sqrt
import bpy
from mathutils import Vector
from scene_tools import key

Y=-1.46
Z=3.7
R=.235
STEP=.714
W=.34
H=.84
FIRST=-4.04
N=7
LAST=.46
BALL=FIRST-W-R

CUP=3.76
POT=6.08
PZ=3.64
TURN=.91
DROP=3.50

def clamp(t):
    return min(1,max(0,t))

def ease(f,start,end):
    t=clamp((f-start)/(end-start))
    return t*t*(3-2*t)

def spiral(u):
    angle=4*pi*u
    return (-5.75+1.46*sin(angle),-1.46*cos(angle),6.9-3.2*u)

def spoon_angle(f):
    return -.14+.14*ease(f,1,33)

def ball(f):
    if f<=33:
        t=spoon_angle(f)
        return (-7.84+1.2*cos(t)+R*sin(t),Y,6.9-1.2*sin(t)+R*cos(t))
    if f<49:
        t=(f-33)/16
        return (-6.64+.89*t*t,Y,6.9+R+.045*sin(pi*t*t)**2)
    if f<=193:
        x,y,z=spiral((f-49)/144)
        return x,y,z+R
    if f<205:
        return (-5.75+(BALL+5.75)*(f-193)/12,Y,Z+R)
    t=max(0,(f-1003)/24)
    d=Z-.54
    impact=sqrt(2*d/31)
    if t<impact:
        z=Z-15.5*t*t
    else:
        t-=impact
        z=.54
        for length in [.29,.126,.048]:
            if t<length:
                z+=15.5*t*(length-t)
                break
            t-=length
    return BALL,Y,z+R

def pivot(i):
    return LAST if i==N-1 else FIRST+i*STEP

def sugar(i,f):
    start=205+i*12
    if f<=start: return 0
    if i==N-1:
        return pi/2*clamp((f-start)/24)**1.6+.19*ease(f,301,324)
    gap=pivot(i+1)-pivot(i)
    if f<start+12:
        return asin((gap-W)/H)*((f-start)/12)**1.65
    b=sugar(i+1,f)
    # First the leading tip pushes the back of the next block.
    if i<N-2 and b<=acos(W/gap):
        return b+asin((gap*cos(b)-W)/H)
    if i==N-2:
        # Across the wider last gap the tip clears the other block.
        # Continue from the release angle to the stationary wooden runway.
        release=acos((gap*gap+W*W-H*H)/(2*gap*W))
        if b<=release:
            return b+asin((gap*cos(b)-W)/H)
        angle=atan2(gap-W*cos(release),W*sin(release))
        t=clamp((b-release)/(pi/2-release))
        return angle+(pi/2-angle)*t*t
    # At close spacing the lower back corner of the next block now
    # supports the underside of this one, even when block six lies flat.
    return atan2(gap-W*cos(b),W*sin(b))


def travel(f):
    return ease(f,333,625)

def tilt(f):
    return -.815*ease(f,647,795)-(TURN-.815)*ease(f,795,913)+TURN*ease(f,913,988)

def surface(f):
    return 1.01+.77*(1-(1-clamp((f-761)/174))**3)+.09*ease(f,761,935)

def spout(f):
    t=tilt(f)
    return (POT-2.17*cos(t)+1.21*sin(t),0,PZ+2.17*sin(t)+1.21*cos(t))

def pose(ob,f,pos=None,rot=None,scale=None):
    if pos is not None:key(ob,'location',f,pos)
    if rot is not None:key(ob,'rotation_euler',f,rot)
    if scale is not None:key(ob,'scale',f,scale)

def camera(a):
    scene=a.scene
    eye=a.camera((0,-15,7),(0,0,4),48)
    target=a.obj('Follow the handoff')
    track=eye.constraints.new('TRACK_TO')
    track.target=target
    track.track_axis='TRACK_NEGATIVE_Z'
    track.up_axis='UP_Y'
    for f,loc,aim,lens in [
        (1,(-8,-8,10),(-6.85,-1.3,7.02),52),
        (36,(-7.6,-8,10.2),(-6.52,-1.2,6.94),50),
        (61,(-4.7,-8.3,11),(-5.46,0,6.19),43),
        (127,(-3.55,-9.3,8.8),(-5.8,0,5.1),45),
        (174,(-5.52,-9.3,6.3),(-5.42,-.32,4.52),48),
        (204,(-4.5,-8.5,5.94),(-4.01,Y,4),51),
        (247,(-1.7,-8.5,5.72),(-1.94,Y,4.05),51),
        (290,(.51,-8.3,5.6),(.73,Y,3.89),54),
        (327,(1.13,-10,6.7),(1.7,-1.35,4.45),45),
        (380,(.31,-13,7.35),(1.3,-.5,3.5),41),
        (444,(-1.2,-14,6.6),(1.35,-.22,2.55),43),
        (522,(1.64,-12.4,5.98),(2.14,-.26,2.04),44),
        (594,(3.8,-9.1,4.17),(3.82,-.39,1.57),49),
        (633,(4.28,-8.45,3.44),(4.33,-.48,1.61),48),
        (701,(4.5,-12.5,6.15),(5.68,0,3.2),44),
        (772,(3.6,-12,6.36),(5.34,0,2.83),45),
        (841,(2.2,-11.4,8.65),(5.29,0,2.75),45),
        (906,(2.96,-12.7,8.52),(5.56,0,2.86),44),
        (943,(5.1,-13.2,5.74),(6.2,0,3.13),43),
        (972,(2,-17,7.25),(2.9,0,3.1),37),
        (996,(-3.32,-12,5.1),(-4.18,-1,2.76),41),
        (1006,(-4.92,-10.9,4.83),(BALL,Y,2.72),42),
        (1015,(-5.7,-8,4.25),(BALL,Y,1.04),51),
        (1032,(-5.6,-7.94,4.24),(BALL,Y,.94),51),
        (1080,(.7,-20,9.05),(.18,0,3.73),34)]:
        pose(eye,f,loc)
        pose(target,f,aim)
        key(eye.data,'lens',f,lens)
    for f,name in [(1,'The teaspoon'),(49,'Two turns'),(205,'Sugar'),(301,'Balance'),(333,'Counterweight'),(625,'Latch'),(753,'First drop'),(841,'Coffee'),(913,'Return'),(1003,'Saucer')]:
        scene.timeline_markers.new(name,frame=f)

