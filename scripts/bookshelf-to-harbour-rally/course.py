from kit import *
from race import *

def ribbon(a,b,l,r,low,hi,side,mat,name):
    v=[]; faces=[]
    count=int((b-a)*5)+1
    for j in range(count+1):
        s=a+(b-a)*j/count
        for w,h in [(l,low),(r,low),(r,hi),(l,hi)]:
            v.append(point(s,w,side)+V((0,0,h)))
        if j:
            for k in range(4):
                p=4*j+k; q=4*j+(k+1)%4
                faces.append((p-4,q-4,q,p))
    t.bevel(t.mesh(name,v,faces,mat),.012,2)

def local(s,w=0,side=0):
    p=point(s,w,side)
    a=pose(s)[2]
    o=t.obj("Station",location=p)
    o.rotation_euler=(atan2(bank(s),1),0,a)
    return o

def course():
    t.group("01 • Downhill")
    for a,b,side in [(-10,C,0),(C,D,1),(C,D,-1),(D,577,0)]:
        r=1.65 if side else 3.3
        ribbon(a,b,-r,r,-.126,0,side,orange,"Injection moulded track")
        for k in [-1,1]:
            ribbon(a,b,k*r-.048,k*r+.048,0,.096,side,orange,"Lip")
            ribbon(a,b,k*(r-.17)-.031,k*(r-.17)+.031,.001,.006,side,white,"Edge paint")
        for j in range(int(a)+2,int(b),6):
            if not side:
                root=local(j)
                B("Connector",(0,0,-.169),(.284,6.72,.11),navy,.022,root)
                if j<22 or 79<j<129 or 180<j<224 or 410<j<432:
                    for k in [-1,1]:
                        B("Marker",(0,k*3.29,.28),(.12,.12,.67),white,.018,root)
                        B("Reflector",(0,k*3.29,.542),(.129,.131,.17),red,.016,root)
        for j in range(int(a)+2,int(b),8):
            if side==1 and abs(j-C-42)<17: continue
            root=local(j,0,side)
            h=root.location.z-.17
            for k in [-1,1]:
                B("Pier",(0,k*r*.75,-h/2-.147),(.49,.52,h+.18),wood,.025,root)
            B("Sleeper",(0,0,-.282),(.64,2*r+.22,.27),wood,.02,root)
    t.group("02 • Viaducts")
    for side,start,length,width,height in [(1,C+12,60,1.79,2.7),(0,391,42,3.46,1.4)]:
        for k in [-1,1]:
            def node(s,z):
                return point(s,k*width,side)+V((0,0,z))
            for j in range(0,length,3):
                s=start+j
                for z in [-.22,height]:
                    t.beam("Chord",node(s,z),node(s+3,z),.144,.145,wood)
                t.beam("Brace",node(s,height if j%2 else 0),node(s+3,0 if j%2 else height),.102,.107,brick)
                t.beam("Post",node(s,-.31),node(s,height),.132,.132,wood)
                O("Rivet",node(s,height),(.126,)*3,gold,sides=8)
    for start,length,side,title in [(151,18,0,"VESTVIK"),(C+10,11,-1,"SKARV"),(C+63,10,-1,"HAVN")]:
        r=1.84 if side else 3.5
        for j in range(length):
            root=local(start+j,0,side)
            B("Cardboard lid",(0,0,2.55),(1.15,2*r+.55,.29),navy,.035,root)
            for k in [-1,1]:
                if side or j%3==0: B("Portal",(0,k*r,1.18),(1.12 if side else .145,.23,2.52),card,.023,root)
            if j in (0,length-1):
                B("Lintel",(0,0,2.48),(.5,r*2+.33,.77),brick,.04,root)
                for k in [-1,1]: t.text("Pass",title,(k*.259,0,2.46),.425,white,root,(Z,0,Z*k))
    for k,label in [(1,"FJELLVEG"),(-1,"KYSTVEG")]:
        root=local(181)
        B("Signpost",(0,k*3.65,1.4),(.16,.16,3.3),wood,.02,root)
        B("Route board",(0,k*2,2.86),(.18,3.8,.89),fir,.046,root)
        t.text("Route",label,(-.103,k*2,2.86),.478,white,root,(Z,0,-Z))
    root=local(339)
    B("Expansion joint",(0,0,.008),(.19,6.46,.017),gold,.006,root)

def gate():
    t.group("03 • Start")
    for k in [-1,1]:
        B("Pencil",(-52.6,46+k*3.57,26.2),(.23,.23,4),yellow)
    B("Header",(-52.6,46,28),(.3,7.66,1.15),navy,.034)
    t.text("Header","S T A R T",(-52.42,46,28),.76,white,None,(Z,0,Z))
    for j in range(3):
        arm=t.obj("Release",location=(-52.76-3.6*j,44.12,24.78))
        B("Ruler",(0,1.88,0),(.15,3.76,.264),wood,.018,arm)
        for m in range(18): B("Ticks",(.08,.15+.2*m,0),(.012,.027,.178 if m%5==0 else .103),black,0,arm)
        for f,a in [(210,0),(222,1.62)]: key(arm,"rotation_euler",f,(a,0,0))
        O("Socket",(-52.5,45+j,27.02),(.33,)*3,black)
        bulb=O("Signal",(-52.26,45+j,27.02),(.142,.24,.24),M("Signal",(1,.004,.004),.2,0,5))
        for f,v in [(147+31*j,1),(148+31*j,.001)]: key(bulb,"scale",f,(v,)*3)
    for a in [-.18,.18]: B("Peg",(-53,44,24.62),(.99,.13,.19),wood,.034,None,(0,0,a))

def finish():
    t.group("04 • Bell")
    x,y,z=point(LINE)
    for k in [1]:
        B("Pillar",(x,y+k*3.61,z+2.28),(.232,.24,5.19),wood)
        for j in range(7): B("Tape",(x,y+k*3.61,z+.36+.51*j),(.25,.26,.26),red)
    t.beam("Bracket",(x,y+3.61,z+3.18),(x,y+2.57,z+4.6),.144,.144,wood)
    B("Crossbar",(x,y,z+4.65),(.26,7.77,.256),yellow)
    for j in range(22):
        for m in range(2):
            B("Check",(x+.146+.29*m,y-3.045+j*.29,z+.009),(.29,.29,.013),black if (j+m)%2 else white,0)
    B("Mål",(x,y-1.35,z+3.88),(.16,3.93,1.16),navy,.052)
    for k in [-1,1]: t.text("Finish","M Å L",(x+k*.088,y-1.35,z+3.88),.765,white,None,(Z,0,k*Z))
    bell=t.obj("Bell",location=(x,y+1.8,z+4.5))
    t.lathe("Brass bell",(0,0,0),[(.13,0),(.32,-.19),(.39,-.41),(.5,-.81),(.69,-.93),(.69,-1.03),(.55,-1.05)],gold,40,parent=bell)
    O("Clapper",(0,0,-1.12),(.145,)*3,black,bell)
    paddle=t.obj("Paddle",location=(x+.023,y+1.8,z+3.32))
    B("Paper trigger",(0,0,-2.61),(.047,.36,.43),white,.018,paddle)
    T("Cord",[(0,0,.12),(0,0,-2.55)],.022,black,paddle)
    B("Pennant",(0,.27,-.33),(.029,.56,.266),red,.02,paddle)
    for f,a in [(1830,0),(1831,0),(1836,-1),(1844,-1.34),(1941,-1.31),(1964,.24),(1990,0)]:
        key(paddle,"rotation_euler",f,(0,a,0))
    for f,a in [(1831,0),(1839,-.62),(1858,.39),(1877,-.27),(1896,.19),(1920,-.111),(1950,.08),(1995,0)]: key(bell,"rotation_euler",f,(0,a,0))
    B("Felt",(x+31,y,z+1),(2,7,2),fir,.35)
