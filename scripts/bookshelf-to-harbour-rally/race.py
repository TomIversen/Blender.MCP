"""Course stations in 35 mm modelling units. Timing in seconds from first frame."""
from math import pi, sin, cos, atan2, hypot
from mathutils import Vector as V
from bisect import bisect_right

IDS=(7,24,12,31,55,3)
FINISH=(1849,1834,1831,1877,1928,1907)
LINE=536.
A=90+pi*10
B0=A+78
C=B0+pi*11
D=C+84
E=D+pi*12
F=E+84
G=F+pi*12
CUTS=(1,121,241,421,601,781,961,1141,1321,1441,1621,1801,1981)

def ease(x):
    x=max(0,min(1,x))
    return x*x*(3-2*x)

def curve(rows,t):
    # Cubic Hermite interpolation, harmonic tangents keep monotone segments monotone.
    if t<=rows[0][0]: return rows[0][1]
    if t>=rows[-1][0]: return rows[-1][1]
    i=bisect_right(rows,(t,float('inf')))-1
    a,b=rows[i:i+2]
    def slope(j):
        if j<=0 or j>=len(rows)-1: return 0
        p,q,r=rows[j-1:j+2]
        l=(q[1]-p[1])/(q[0]-p[0])
        h=(r[1]-q[1])/(r[0]-q[0])
        return 2*l*h/(l+h) if l*h>0 else 0
    d=b[0]-a[0]
    u=(t-a[0])/d
    return a[1]+(b[1]-a[1])*ease(u)+d*u*(1-u)*((1-u)*slope(i)-u*slope(i+1))

# Order within each row follows IDS.
beats=[
 (3.5,0,0,-3.6,-3.6,-7.2,-7.2),
 (5,20,19,16,16.5,12,12),
 (7,68,66,62,62.6,58,58),
 (10,139,136,131,132,127,127),
 (12,185,181,177,173,169,165),
 (13,211,207,203,199,195,191),
 (14.6,239,236,232,228,224,221),
 (16,261,259,256,252,249,246),
 (17.5,284,285,281,277,273,270),
 (19,312,314,310,305,301,298),
 (20,338,340,336,331,327,324),
 (22,388,390,386,381,377,374),
 (24,433,435,431,422,417,414),
 (25,453,455,454,443,437,434),
 (27,483,487,486.6,474,467,464),
 (28.5,504,508,508,496,486,485),
 (29.5,517,521,521,509,498,500)]
tables=[]
for i,f in enumerate(FINISH):
    u=(f-1)/60
    tables.append([(row[0],row[i+1]) for row in beats]+[(u,LINE-1.072),(u+1,LINE+10),(u+2.6,LINE+(23,25,26,20,17,18)[i])])

def pose(s):
    if s<90: return -54+s,46,0,0
    if s<A:
        a=(s-90)/10
        return 36+10*sin(a),36+10*cos(a),-a,-1
    if s<B0: return 36-(s-A),26,-pi,0
    if s<C:
        a=(s-B0)/11
        return -42-11*sin(a),15+11*cos(a),-pi+a,1
    if s<D: return -42+s-C,4,0,0
    if s<E:
        a=(s-D)/12
        return 42+12*sin(a),-8+12*cos(a),-a,-1
    if s<F: return 42-(s-E),-20,-pi,0
    if s<G:
        a=(s-F)/12
        return -42-12*sin(a),-32+12*cos(a),-pi+a,1
    return -42+s-G,-44,0,0

def level(s):
    return curve([(-9,24.3),(0,24.3),(80,19),(180,16),(231,15),(275,10),(321,5),(390,3),(475,1.6),(536,1.05),(580,.96)],s)

def bank(s):
    for a,b,k in [(90,A,1),(B0,C,-1),(D,E,1),(F,G,-1)]:
        if a<s<b: return k*.14*ease((s-a)/6)*ease((b-s)/6)
    return 0

def branch(s):
    return curve([(C,1.65),(C+17,5.6),(C+28,5.3),(C+56,-5.3),(C+67,-5.6),(D,-1.65)],s)

def point(s,w=0,side=0):
    x,y,a,_=pose(s)
    h=level(s)+bank(s)*w
    if C<=s<=D and side:
        w+=side*branch(s)
        h+=side*3.1*ease((s-C)/35)*ease((D-s)/35)
    return V((x-w*sin(a),y+w*cos(a),h))

def lane(i,s):
    start=.85 if i%2==0 else -.85
    side=1 if i in (0,1,4) else -1
    inner=(.8,-.8,.8,-.8,.8,-.8)[i]
    end=(0,-1.8,1.8,1.8,0,-1.8)[i]
    if s<C:
        return start+(side*1.65+inner-start)*ease((s-187)/30),0
    if s<=D: return inner,side
    return -side*1.65+inner+(end+side*1.65-inner)*ease((s-D)/16),0

def pos(i,s):
    return point(s,*lane(i,s))

def state(i,t):
    s=curve(tables[i],t)
    p=pos(i,s)
    v=pos(i,s+.15)-pos(i,s-.15)
    yaw=atan2(v.y,v.x)
    if yaw>pi/2: yaw-=2*pi
    return s,p,V((atan2(bank(s),1),-atan2(v.z,v.xy.length),yaw))
