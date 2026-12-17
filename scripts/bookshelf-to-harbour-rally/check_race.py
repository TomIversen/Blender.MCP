"""Audit saved keyframes, envelopes and cue timing without rendering."""
from pathlib import Path
import sys
from itertools import combinations
from math import cos, sin, pi
import bpy
from bpy_extras.object_utils import world_to_camera_view

sys.path.insert(0,str(Path(__file__).resolve().parent))
from race import IDS, FINISH, LINE, CUTS, C, V, curve, tables, lane, point, pos


def check_gap(a,b,frame):
    # Separating axis test on two oriented die-cast body envelopes.
    d=a.location-b.location
    if d.length>2.5:
        return
    x,y=a.rotation_euler.z,b.rotation_euler.z
    def extent(t):
        return 1.072*abs(cos(t))+.56*abs(sin(t))
    gap=max(abs(d.x*cos(k)+d.y*sin(k))-extent(x-k)-extent(y-k)
            for k in (x,y,x+pi/2,y+pi/2))
    assert gap>=0, (frame,a.name,b.name,gap)


def check(sc):
    assert (sc.frame_start,sc.frame_end,sc.render.fps,sc.frame_current)==(1,2160,60,1501)
    assert tuple(sorted(m.frame for m in sc.timeline_markers if m.camera))==CUTS
    cars=[sc.objects[f"Car {n}"] for n in IDS]
    wheels=[[sc.objects[f"Wheel {n} {j}"] for j in range(4)] for n in IDS]
    crossing=point(C+42,0,1)-point(C+42,0,-1)
    assert crossing.xy.length<.001 and crossing.z-.42>=4
    previous={}
    angles={}
    line=point(LINE).x
    arrivals={}
    worst_roll=worst_pos=worst_spin=0
    for f in range(1,2161):
        sc.frame_set(f)
        if f in (1,210):
            assert sc.objects["Release"].rotation_euler.x==0
        if f==222:
            assert sc.objects["Release"].rotation_euler.x>1.5
        if f==1831:
            assert sc.objects["Bell"].rotation_euler.y==sc.objects["Paddle"].rotation_euler.y==0
        if f==1839:
            assert sc.objects["Bell"].rotation_euler.y<-.55 and sc.objects["Paddle"].rotation_euler.y<-1
        if f<210:
            continue
        for i,car in enumerate(cars):
            station=curve(tables[i],(f-1)/60)
            w,side=lane(i,station)
            assert abs(w)+.59<(1.65 if side else 3.3), (f,car.name,w)
            error=(car.location-pos(i,station)).length
            worst_pos=max(worst_pos,error)
            assert error<.08,(f,car.name,error)
            if f in (510,1501,1710):
                v=world_to_camera_view(sc,sc.camera,car.location+V((0,0,.5)))
                assert 0<v.x<1 and 0<v.y<1 and v.z>0,(f,car.name,v)
            for wheel in wheels[i]:
                angle=wheel.rotation_euler.y
                delta=angle-angles.get(wheel,angle)
                angles[wheel]=angle
                hub=wheel.matrix_world.translation.copy()
                step=(hub-previous.get(wheel,hub)).length
                previous[wheel]=hub
                roll=delta*wheel.parent.location.z
                worst_roll=max(worst_roll,abs(roll-step))
                worst_spin=max(worst_spin,delta)
                assert -.001<=delta<pi and abs(roll-step)<.03,(f,wheel.name,delta,step,roll)
        for a,b in combinations(cars,2):
            check_gap(a,b,f)
        if 1800<=f<=1931:
            for i,car in enumerate(cars):
                nose=(car.matrix_world@V((1.072,0,.4))).x
                if nose>=line and i not in arrivals:
                    arrivals[i]=f
    assert len(arrivals)==6 and all(abs(arrivals[i]-f)<=1 for i,f in enumerate(FINISH)),arrivals
    for i,f in enumerate(FINISH):
        for frac in (.25,.5,.75):
            sc.frame_set(f-1,subframe=frac)
            for a,b in combinations(cars,2):
                check_gap(a,b,f-1+frac)
    sc.frame_set(1501)
    print("Bumper crossings",[(IDS[i],f) for i,f in arrivals.items()])
    print("Peak wheel step (rad), roll error and position error (units)",worst_spin,worst_roll,worst_pos)
    print("Verified 13 cuts, 6 cars, 24 wheels, course, gate and finish.")


if __name__=="__main__":
    check(bpy.context.scene)
