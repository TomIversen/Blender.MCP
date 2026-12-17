from kit import *
from race import *
from cars import build_car

def animate():
    for i,n in enumerate(IDS):
        root,body,wheels,r=build_car(i)
        travelled=[0.]*4
        previous=[None]*4
        for frame in range(211,2161):
            s,p,rot=state(i,(frame-1)/60)
            mat=Euler(rot).to_matrix()
            for j,w in enumerate(wheels):
                center=p+mat@w.parent.location
                if previous[j] is not None:
                    travelled[j]+=(center-previous[j]).length
                previous[j]=center
            if frame%3 and frame not in (211,1501,*FINISH): continue
            key(root,"location",frame,p)
            key(root,"rotation_euler",frame,rot)
            key(body,"rotation_euler",frame,(-.23*bank(s),0,0))
            if n==55:
                key(body,"location",frame,(0,0,.075*sin((s-339)*3)*ease(1-abs(s-340)/2)))
            for j,w in enumerate(wheels):
                key(w,"rotation_euler",frame,(0,travelled[j]/r,0))
                if j%2:
                    turn=state(i,(frame+1)/60)[2].z-state(i,(frame-3)/60)[2].z
                    key(w.parent,"rotation_euler",frame,(0,0,max(-.14,min(.14,turn*3))))
    sc.render.use_persistent_data=True

def camera_pose(j,tim,u):
    def car(i): return state(i,tim)[1]+V((0,0,.55))
    p=(car(0)+car(1))/2
    x,y,z=point(LINE)
    if j==0:
        target=V((x,y+1.8,z+3.8))
        return target+V((3+u,-6,1)),target,62
    if j==1:
        return V((-43-3*u,42+4*u,30-2*u)),V((-56+4*u,46,25.7)),32
    if j==2:
        return p+V((7,-11,3+u*2)),p+V((-1.2,0,.2)),36
    if j==3:
        return p+V((0,-5,27)),p+V((0,0,-.5)),29
    if j==4:
        p=(car(2)+car(3))/2
        return p+V((-4,8,3.5)),p,33
    if j==5:
        return p+V((2,-7,27+13*u)),p+V((0,0,-1)),24
    if j==6:
        return p+V((5,-19,7)),(p+car(2))/2,31
    if j==7:
        a=pose(state(1,tim)[0])[2]
        return p+V((12*cos(a)+6*sin(a),12*sin(a)-6*cos(a),5)),p,35
    if j==8:
        return p+V((-6,10,7)),p+V((0,0,-.6)),28
    if j==9:
        h=state(1,tim)[0]
        a=pose(h)[2]
        ahead=V((cos(a),sin(a),0))
        right=V((sin(a),-cos(a),0))
        eye=car(1)+ahead*9+right*1.55+V((0,0,1.1))
        return eye,car(1)-right*1.52-ahead*.22,41
    if j==10:
        pull=ease(u*3)*ease((1-u)*3)
        return car(2)+V((-5-3*pull,-11-11*pull,2.6+6*pull)),car(2)+V((-1-10*pull,-1.8,0)),36-10*pull
    if j==11:
        return V((x+.25,y-14,z+5.1)),V((x,y,z+1.01)),41
    target=V((x,y+1.8,z+3.8))
    k=ease(u*1.14)
    return target+V((6+14*k,-9-97*k,2+105*k)),target.lerp(V((0,0,9)),k),49-16*k

def cameras():
    t.group("13 • Cinematography")
    labels=["Bell","Grid","Descent","Hairpin","Gallery","Fork","Crossing","Reunion","Harbour","Lighthouse","Quay","Finish","Room"]
    for j,(a,b) in enumerate(zip(CUTS,(*CUTS[1:],2161))):
        cam=t.camera((0,0,0),(1,0,0),focus=(1,0,0),fstop=.65 if j in [0,1,2,9,10,11] else 1.5)
        cam.name=f"{j+1:02} | {labels[j]}"
        cam.data.clip_end=500
        if j==9: cam.data.dof.aperture_fstop=.44
        sc.timeline_markers.new(cam.name,frame=a).camera=cam
        last=None
        for f in sorted(set(range(a,b,3))|{b-1}):
            u=(f-a)/(b-1-a)
            pos,target,lens=camera_pose(j,(f-1)/60,u)
            q=(target-pos).to_track_quat("-Z","Y")
            rot=q.to_euler("XYZ",last) if last is not None else q.to_euler()
            last=rot.copy()
            key(cam,"location",f,pos)
            key(cam,"rotation_euler",f,rot)
            key(cam.data,"lens",f,lens)
            focus=(target-pos).length
            if j==0: focus+=3*ease((u-.59)*2.6)
            key(cam.data.dof,"focus_distance",f,focus)
        if j==9: hero=cam
    sc.camera=hero
