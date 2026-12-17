from kit import *
from race import *

def cottage(x,y,z,w,h,mat,roof,title):
    a=t.obj(title,location=(x,y,z))
    B("Painted card",(0,0,h/2),(w,w*.77,h),mat,.04,a)
    for k in [-1,1]:
        y0=k*w*.39
        t.mesh("Gable",[(-w/2,y0,h),(w/2,y0,h),(0,y0,h+.36*w)],[(0,1,2)],mat,a)
        B("Roof",(k*w*.265,0,h+w*.18),(.69*w,w*.92,.144),roof,.03,a,(0,k*.623,0))
        for j in range(12):
            B("Lap siding",(-.47*w+j*w*.085,y0,h/2),(.067,.079,h),mat,.01,a)
            B("Roof seam",(k*w*.265,-.43*w+j*w*.078,h+w*.185+.078),(.686*w,.042,.042),roof,.005,a,(0,k*.623,0))
        B("Trim",(k*w*.49,y0,h/2),(.146,.136,h),white,.016,a)
        for l in [-1,1]:
            for px,py,sx,sy in [(l*w*.277,y0*1.035,1,.124),(k*w*.51,l*w*.201,.124,1)]:
                B("Window case",(px,py,h*.633),(sx,sy,1.31),white,.021,a)
                B("Light",(px,py,h*.633),(.79 if sx==1 else .16,.79 if sy==1 else .16,1.06),light,.015,a)
                B("Bar",(px,py,h*.633),(.19,.19,1.1),white,.01,a)
                B("Bar",(px,py,h*.633),(sx+.09,sy+.09,.063),white,.01,a)
    B("Door",(0,-w*.405,1.05),(1.29,.19,2.1),navy,.035,a)
    B("Sign",(0,-w*.409,h+.16),(w*.67,.147,.72),navy,.022,a)
    t.text("Letters",title,(0,-w*.43,h+.16),w*.116,white,a)
    B("Chimney",(w*.26,w*.2,h+.28*w),(.59,.52,1.57),brick,.045,a)

def harbour():
    t.group("05 • Vestvik")
    foil=M("Foil beneath blue film",(.087,.39,.565),.215,.65,texture=6)
    t.patch("Folded foil",(-65,51),(-51,-10),(420,170),lambda x,y:.131+.051*sin(3*y+sin(2*x))+.045*U(-1,1),foil)
    for x in range(-41,44):
        B("Dock plank",(x,-35,.329),(.976,12,.39),wood,.042)
        if x%3==0:
            for y in [-29,-41]:
                B("Mooring post",(x,y,.56),(.34,.34,1.3),card,.04)
                O("Snow",(x,y,1.221),(.24,.24,.11),snow,sides=10)
    for x in range(-32,48):
        B("Wharf",(x,-44,.395),(.984,7.55,.58),card,.018)
    for x,y,w,h,m,r,title in [(-30,-33,6,5,brick,navy,"SILD"),(-22,-34,6,4.4,brick,black,"FISK"),(-12,-34,8,6,yellow,navy,"VESTVIK"),(30,-34,7,5.4,white,brick,"HAMN")]:
        cottage(x,y,.52,w,h,m,r,title)
    x,y=-51,-11.55
    t.lathe("Island",(x,y,0),[(4.7,.05),(4.3,.64),(3.2,1.12)],card,18,.25)
    t.lathe("Island frost",(x,y,0),[(3.85,1),(3.7,1.28),(2,1.32)],snow,24,.21)
    for j in range(6):
        r=1.83-.13*j
        t.lathe("Thread reel",(x,y,1.31+j*1.32),[(r,0),(r-.13,1.32)],white if j%2==0 else brick)
    for z,r,h,m in [(1.24,2,.32,navy),(9.22,1.52,.39,navy),(9.6,.867,1.49,light),(11.1,1.41,.19,navy)]:
        t.lathe("Gallery",(x,y,z),[(r,0),(r,h)],m)
    t.lathe("Copper hood",(x,y,11.28),[(1.48,0),(.14,1)],brick)
    O("Finial",(x,y,12.43),(.21,)*3,gold)
    for j in range(10):
        a=j*pi/5
        B("Lantern frame",(x+.92*cos(a),y+.92*sin(a),10.38),(.088,.088,1.63),navy)
    for j in range(3):
        B("Light slit",(x-1.65+j*.25,y,2.1+2.64*j),(.19,.51,.74),navy,.06)
    beam=t.light("Beacon",(x,y,10.4),(-56,-28,0),2800,(1,.64,.23),.24,"SPOT")
    beam.data.spot_size=.44
    for f,a in [(1,0),(1320,2),(1440,4.48),(2160,6.28)]:
        key(beam,"location",f,(x+1.12*cos(a),y+1.12*sin(a),10.4))
        key(beam,"rotation_euler",f,(.89,0,a-Z))
    for j in range(2):
        boat=t.obj("Cork trawler",location=(-25+j*24,-25,.17))
        for f in range(1,2180,24):
            key(boat,"rotation_euler",f,(.04*sin(f*.042),.035*cos(f*.026),.14+j*.4))
        t.lathe("Hull",(0,0,0),[(.65,0),(1,.67),(.94,.79)],brick,19,parent=boat,scale=(3,1))
        B("Cabin",(-.56,0,1.18),(1.42,1.33,1.13),white,.11,boat)
        B("Glazing",(-.56,0,1.34),(1.45,1.36,.43),navy,.03,boat)
        B("Roof",(-.56,0,1.8),(1.67,1.57,.15),yellow,.032,boat)
        T("Mast",[(.72,0,.5),(.72,0,3.5)],.057,wood,boat)
        T("Line",[(2.6,0,.77),(3,-1.68,.39),(3.33,-3.8,.78)],.03,card,boat)
        for k in range(3): O("Fender",(k-1,-.96,.68),(.19,.144,.34),black,boat)
    for j in range(23):
        x=U(-4,9); y=U(-38,-34)
        B("Fish box",(x,y,.91),(1.3,.93,.72),wood,.049)
        for k in [-1,1]: B("Slat",(x+.49*k,y,.94),(.08,.98,.79),card)
    for j in range(14):
        x=-5+1.31*j
        y=-40
        B("Cap",(x,y,.7),(.88,.84,.4),[navy,red,white][j%3],.155)
        t.lathe("Spectator",(x,y,.88),[(.31,0),(.27,.84),(.19,1.09)],[yellow,blue,brick,green][j%4],14)
        O("Head",(x,y,2.17),(.33,)*3,wood)
        O("Hat",(x,y,2.38),(.36,.36,.205),[red,navy,white][j%3])
        for k in [-1,1]: O("Eye",(x+k*.112,y-.31,2.16),(.039,)*3,black,sides=8)
    flag=t.obj("Yellow supporter",location=(11,-40,1.64))
    B("Flagstaff",(0,0,1),(.055,.055,2.38),wood,0,flag)
    B("Flag",(.56,0,1.8),(1.11,.041,.68),yellow,.03,flag)
    for f,a in [(1,1.26),(1832,1.26),(1856,-.13),(1881,.17),(1911,0)]: key(flag,"rotation_euler",f,(0,a,0))
    B("Masking tape",(36,-51,.157),(1,11,.027),blue,.01,None,(0,0,.26))

def room():
    t.group("06 • Rainy afternoon")
    oak=M("Oak",(.278,.128,.054),.46,texture=3,stretch=(.17,2,1))
    paint=M("Wall",(.087,.175,.203),.72)
    for i in range(-15,16): B("Board",(0,i*4,-.164),(154,3.988,.32),oak,.024)
    B("Wall",(0,60,28),(153,1,58),paint)
    for k in [-1,1]:
        B("Wall",(k*74,0,28),(1,120,58),paint)
        B("Skirting",(k*73,0,1.2),(1,120,2.6),white)
    sky=M("Rainy glass",(.56,.764,1),.21,.1,1.5)
    B("Window",(-73,0,29),(.23,56,39),sky)
    for j in range(-2,3): B("Frame",(-72.6,j*14,29),(.75,.61,39),white)
    for j in range(26): B("Radiator",(-72,j*1.6-20,4),(2,1.27,7),white,.38)
    t.balls("Rain beads",[((-72.86,U(-28,28),U(10,48)),(.08,.103,U(.1,.36))) for _ in range(270)],glass,sides=7)
    for z in [1,12,23.58]:
        B("Bookcase",(-57,48,z),(20,19,1.1),wood,.11)
        for j in range(10):
            x=-65+j*1.7
            h=U(5,9.8)
            B("Volume",(x,54,z+.56+h/2),(1.55,6,h),[red,navy,green,card,plum][j%5],.112)
            for m in [1,1.42,h-.72]: B("Spine", (x,50.93,z+.56+m),(1.46,.18,.1),gold)
    B("Map",(-57,50.6,28),(8,.16,5.4),white,.05)
    T("Route",[(-60,50.48,29),(-54,50.48,29),(-54,50.48,28),(-60,50.48,28),(-60,50.48,27),(-54,50.48,27)],.066,brick)
    for x,y,h,r in [(26,36,21,7),(-28,15,22,8),(44,-7,14,6),(-8,36,12,6),(-59,31,18,7),(22,15,14,5)]:
        t.lathe("Paper peak",(x,y,0),[(r*1.12,0),(r*.82,h*.4),(.26,h)],card,7,.3)
        t.lathe("Snow paint",(x,y,0),[(r*.49,h*.69),(.34,h+.19)],snow,7,.23)
    for j in range(62):
        x=U(-39,36); y=[36,15,-7][j%3]+U(-1.2,1.2)
        h=U(3,9)
        if not (-42<x<-12 and y<0): t.spruce(x,y,0,h,h*.236,fir,snow,wood)
    for j in range(17):
        x=U(-40,39); y=U(-39,-31)
        h=U(2.3,4.85)
        if -35<x<-6 or -5<x<13: continue
        t.spruce(x,y,.48,h,h*.23,fir,snow,wood)
    t.balls("Ice floes",[((U(-47,45),U(-29,-27),.19),(U(.29,1.19),.5,.18)) for _ in range(97)],snow,sides=10)
    for j in range(3):
        T("Light cable",[(-68+i*5,57,14+j*9+2*sin(i*.7)) for i in range(28)],.045,black)
        t.balls("Lamp string",[((-68+i*5,57,14+j*9+2*sin(i*.7)),(.235,)*3) for i in range(28)],light,sides=9)
    for j in range(15):
        x=-61+j*2.15
        h=U(2.2,6.7)
        if abs(x+51)>3:
            t.spruce(x,-11.5,.1,h,h*.222,fir,snow,wood)
    for j in range(3):
        t.balls("Pier lamps",[((-65+i*1.83,-9,2.7+j*1.34+.72*sin(i*.61)),(.077,)*3) for i in range(23)],light,sides=10)
    for x,y,rx,ry in [(-52,-12,13,1.5),(-63,-27,2,17),(17,36,20,6),(-18,14,24,5),(48,32,4,8),(-56,17,3,8),(14,-9,20,2)]:
        t.balls("Cotton",[((x+U(-rx,rx),y+U(-ry,ry),.21),(U(.67,2),U(.62,1.9),U(.48,1.22))) for _ in range(86)],snow,sides=9)
    for j in range(18):
        x=U(38,50)
        y=U(28,41)
        t.spruce(x,y,0,U(4,11),U(1.1,2.6),fir,snow,wood)
    t.light("Moving fill",(-60,-37,9),(-52,-27,2),1150,(1,.78,.57),8)
    t.light("Tunnel glow",(-5,26,17.8),(-6,26,16),76,(1,.55,.28),1.4)
    t.light("Mountain fill",(2,35,26),(1,25,16),4100,(1,.68,.41),12)
    # A little dock dog and the net hanging over the pallet.
    O("Dog",(23,-39.41,1.15),(.64,.245,.29),card)
    O("Head",(23.48,-39.4,1.57),(.32,)*3,wood)
    for k in [-1,1]:
        O("Ear",(23.42,-39.41+k*.265,1.67),(.171,.084,.241),card)
        for l in [-1,1]: B("Paws",(23+l*.4,-39.4+k*.141,.847),(.139,.13,.624),card,.056)
    O("Nose",(23.79,-39.4,1.56),(.112,)*3,black)
    T("Tail",[(22.49,-39.41,1.15),(22.14,-39.42,1.44),(22.21,-39.42,1.72)],.064,card)
    for j in range(9):
        B("Pallet",(17+j*.32,-36,.84),(.26,2,.2),wood,.02)
        T("Net",[(17+j*.32,-35,.974),(17+j*.32,-37,.98),(17+j*.32,-37.24,.54)],.024,fir)
        T("Net",[(17,-35-j*.25,.98),(19.57,-35-j*.25,.98)],.024,fir)
    for j in range(3):
        B("Chair leg",(62+j*3,14,10),(1.9,2,20),card,.18)
    B("Seat",(65,14,20),(12,14,2),green,.67)
    for j in range(14):
        B("Rug weave",(63+j*.58,-16,.055),(.57,28,.12),[brick,card,white,navy,navy,white,brick][j%7],.047)
    for j in range(22):
        x=U(-43,40)
        t.balls("Banks",[((x+U(-3,3),36+U(-4,4),.34),(U(1,2.5),U(.9,2),U(1,3))) for _ in range(11)],snow,sides=8)
    for j in range(18):
        a=pi*j/17
        x,y=42+17*sin(a),-8+17*cos(a)
        t.spruce(x,y,0,U(3.5,6.6),1.22,fir,snow,wood)
    t.world((.49,.62,.83),.43)
    for name,p,q,power,c,size in [
      ("Window",(-52,4,57),(0,0,2),43500,(.64,.8,1),48),
      ("Shelf",(-31,31,46),(-35,41,16),15600,(1,.56,.28),26),
      ("Fill",(32,-5,56),(26,0,0),31500,(1,.84,.67),36),
      ("Pier",(-26,-39,21),(-48,-32,1),6800,(1,.49,.214),14),
      ("Quay",(21,-56,22),(13,-42,2),6400,(1,.73,.52),15)]:
        t.light(name,p,q,power,c,size)
    sc.view_settings.look="AgX - Medium High Contrast"
    sc.cycles.max_bounces=3
