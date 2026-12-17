"""Die-cast chassis and trim adapted from scripts/winter-rally/build_scene.py."""
from kit import *
from race import *

def disc(name, parent, pos, r, thickness, mat, side=1):
    h = thickness/2
    ob = t.lathe(name,pos,[(r*.92,-h),(r,-.8*h),(r,.8*h),(r*.92,h)],mat,40,parent=parent)
    ob.rotation_euler.x = -side*Z
    return ob


def shell(parent, name, sections, material, edge):
    verts, faces = [], []
    for i,(x,w,b,h) in enumerate(sections):
        verts.extend([(x,-w,b),(x,w,b),(x,w,h),(x,-w,h)])
        if i:
            for j in range(4):
                a,b = 4*i+j,4*i+(j+1)%4
                faces.append((a-4,b-4,b,a))
    faces.extend([(3,2,1,0), tuple(range(len(verts)-4,len(verts)))])
    return t.bevel(t.mesh(name,verts,faces,material,parent),edge,4)


def build_car(i):
    n=IDS[i]
    suv=n in (24,31,55)
    name=f"{n} | "+("Rally GT","Alpine","Midge","Nord","Cargo","Sprint")[i]
    t.group(name)
    root=t.obj(f"Car {n}")
    body=t.obj("Suspension",parent=root)
    paint=[red,green,yellow,blue,copper,plum][i]
    r=.246 if suv else .211
    h=(.515,.685,.548,.602,.64,.49)[i]
    top=h+(.336,.434,.368,.39,.407,.284)[i]
    base = .245 if suv else .16
    rear,back,front,nose = (-.91,-.82,.24,.49) if suv else (-.83,-.48,.128,.55)
    if n==12: rear,back,front,nose=-.89,-.76,.10,.59
    if n==55: rear,back,front,nose=-.17,-.11,.33,.57
    if n==3: rear,back,front,nose=-.76,-.35,.04,.5
    B("Floor pan",(0,0,base), (1.87,.74,.089),black,.033,body)
    shell(body,"Die-cast body",[(-1,.446,base,h-.012),(-.79,.48,base,h),
          (.55,.48,base,h),(1,.446,base,h-.036)],paint,.06)
    shell(body,"Glasshouse",[(rear,.409,h-.04,h+.015),(back,.394,h-.04,top),
          (front,.394,h-.04,top),(nose,.409,h-.04,h+.015)],glass,.022)
    B("Roof",((front+back)/2,0,top), (front-back+.1,.82,.056),white if suv else paint,.027,body)
    if n==24:
        for y in [-.31,.31]:
            B("Roof rack",(-.24,y,top+.058),(.96,.041,.068),black,.012,body)
        spare = t.obj("Spare tire",parent=body,location=(-.25,0,top+.166))
        spare.rotation_euler.x=Z
        disc("Spare",spare,(0,0,0),r,.165,rubber)
        disc("Steel rim",spare,(0,.087,0),.142,.02,white)
        disc("Hub",spare,(0,.1,0),.067,.03,black)
    elif n==7:
        for x,l,z,angle in [(.747,.48,h-.013,.08),(-.174,.6,top+.029,0),(-.89,.173,h-.003,-.06)]:
            B("Ivory racing stripe",(x,0,z),(l,.186,.007),white,.002,body,(0,angle,0))
        B("Front stripe",(.999,0,.345),(.008,.186,.196),white,.002,body)
        B("Spoiler",(-.93,0,h+.109),(.15,1,.04),paint,.014,body,(0,.12,0))
    if n==12:
        B("Bonnet",(.79,0,h-.023),(.394,.796,.028),black,.01,body,(0,.08,0))
        for j in range(5):
            for k in range(4):
                B("Checks",(-.69+.161*j,-.291+.194*k,top+.031),(.162,.195,.008),black if (k+j)%2 else white,0,body)
        O("Corner chip",(.92,.459,h-.066),(.04,.009,.025),chrome,body)
    if n==31:
        for k in [-1,1]:
            B("Rails",(-.24,k*.29,top+.056),(1.12,.042,.065),chrome,.01,body)
            B("Ski",(-.26,k*.135,top+.122),(1.62,.109,.044),wood,.019,body)
            T("Curved tip",[(.54,k*.135,top+.12),(.61,k*.135,top+.13),(.69,k*.135,top+.21)],.032,wood,body)
            B("Tie",(-.24+k*.34,0,top+.15),(.038,.68,.031),red,.01,body)
    if n==55:
        for k in [-1,1]:
            B("Bed side",(-.58,k*.395,h+.057),(.8,.082,.157),copper,.02,body)
            B("Door",(.07,k*.488,.44),(.65,.012,.333),white,.009,body)
        for j in range(8): B("Ribs",(-.6,j*.09-.315,h),(.7,.05,.05),black,.005,body)
        B("Crate",(-.566,0,h+.17),(.535,.614,.32),wood,.015,body)
        for k in [-1,1]: B("Lashing",(-.56+.18*k,0,h+.337),(.035,.79,.024),black,.006,body)
    if n==3:
        for k in [-1,1]:
            B("Twin stripes",(-.155,k*.13,top+.03),(.45,.09,.012),white,.002,body)
            B("Twin stripes",(.745,k*.13,h-.016),(.45,.09,.017),white,.002,body,(0,.08,0))
            B("Exhaust",(-1.04,k*.31,.119),(.17,.093,.078),chrome,.017,body)
    if n==7: O("Stripe nick",(.72,.075,h),(.045,.016,.009),chrome,body)
    for k in [-1,1]:
        B("Bucket seat",(-.15,k*.193,h+.05),(.12,.26,.285),black,.05,body)
    disc_top=t.lathe("Roof roundel",((front+back)/2,0,top+.046),[(.183,0),(.183,.01)],white,24,parent=body)
    t.text("Roof number",str(n),((front+back)/2,0,top+.059),.225,black,body,(0,0,-Z))
    if n in (24,31):
        t.text("Bonnet number",str(n),(.735,0,h+.009),.24,white,body,(0,.08,-Z))
    # Windshield competition sticker, following the rake of the front glass.
    theta=atan2(top-h-.015,nose-front)
    badge=V(((nose+front)/2,-.243,(top+h+.015)/2))
    normal=V((sin(theta),0,cos(theta)))
    B("Windscreen sticker",badge+normal*.012,(.024,.232,.139),white,.008,body,(0,theta-Z,0))
    t.text("Screen number",str(n),badge+normal*.027,.123,black,body,(theta,0,Z))
    wheels = []
    for k in [-1,1]:
        for a,b in [(rear,back),(nose,front),(-.368 if suv else -.3,-.368 if suv else -.3)]:
            t.beam("Pillar",(a,k*.403,h-.013),(b,k*.392,top),.048,.033,paint,body)
        if n==7:
            B("Spoiler support",(-.92,.32*k,h+.04),(.063,.028,.118),black,.005,body)
        for z,thick,mat in [(h-.01,.024,chrome),(base+.072,.058,gold if suv else white),(base,.045,black)]:
            B("Side trim",(0,k*.482,z),(1.57,.014,thick),mat,.005,body)
        B("Door handle",(-.223,k*.494,h-.071),(.094,.028,.022),chrome,.009,body)
        B("Mirror",(.343,k*.51,h+.049),(.092,.138,.065),white if n==12 and k>0 else black if suv else paint,.026,body)
        disc("Roundel",body,(0,k*.493,(base+h)/2+.006),.158 if suv else .145,.008,white,k)
        label=t.text("Race number",str(n),(0,k*.501,(base+h)/2+.004),.209 if suv else .239,black,body,(Z,0,pi if k>0 else 0))
        label.data.offset=.005
        for x in [-.641,.641]:
            pivot=t.obj("Steering",parent=root,location=(x,k*.437,r))
            wheel=t.obj(f"Wheel {n} {len(wheels)}",parent=pivot)
            wheels.append(wheel)
            disc("Tire",wheel,(0,0,0),r,.182,rubber,k)
            disc("Wheel lip",wheel,(0,k*.093,0),r*.68,.017,chrome,k)
            disc("Wheel well",wheel,(0,k*.104,0),r*.568,.009,black,k)
            # Break rotational symmetry with one contrasting spoke and a tire stripe.
            for i in range(3):
                a=i*2*pi/3
                color = (gold if suv else white) if i==0 else (white if suv else gold)
                B("Spoke",(.32*r*cos(a),k*.11,.32*r*sin(a)),(.53*r,.019,.061),color,.006,wheel,(0,-a,0))
            B("Sidewall stripe",(.802*r,k*.092,0),(.197*r,.009,.057),gold if suv else white,.004,wheel)
            disc("Hub",wheel,(0,k*.121,0),.047,.026,chrome,k)
            if suv:
                for i in range(24):
                    a=i*pi/12
                    B("Tread",(r*cos(a),0,r*sin(a)),(.018,.179,.041),rubber,.005,wheel,(0,-a,0))
            arc=[(x+(r+.029)*cos(i*pi/30),k*.499,r+(r+.029)*sin(i*pi/30)) for i in range(31)]
            T("Wheel arch",arc,.034 if suv else .023,black if suv else paint,body)
            flecks=[]
            for i in range(55):
                a=U(0,pi)
                radius=r+U(.023,.05)
                flecks.append(((x+radius*cos(a),k*.523,r+radius*sin(a)),(U(.002,.008),.004,U(.002,.008))))
            t.balls("Dust on arch",flecks,dust,body,8)
        for i in range(9):
            O("Chipped enamel",(U(-.37,.37),k*.483,h-U(.027,.055)),(.011,.004,.005),chrome,body,sides=8)
        B("Bumper",(k*1.003,0,base+.039),(.106,.967,.099),black,.026,body)
        B("Tail lamp",(-1,k*.316,h-.119),(.037,.18,.094),gold,.014,body)
    B("Plate",(-1.008,0,h-.134),(.027,.309,.102),white,.009,body)
    t.text("Registration",f"NO {n:02}",(-1.024,0,h-.134),.076,black,body,(Z,0,-Z))
    for y in [-.31,.31]:
        B("Tail lens",(-1.023,y,h-.116),(.022,.159,.071),gold if n==3 else red,.009,body)
        B("Reverse light",(-1.036,y,h-.117),(.006,.065,.036),white,.002,body)
    B("Grille",(1.008,0,h-.154),(.04,.807,.173),black,.017,body)
    for i in range(-4,5):
        B("Intake",(1.032,i*.049,h-.155),(.008,.011,.12),chrome,.003,body)
    for y in [-.332,.332]+([] if suv else [-.182,.182]):
        for x,radius,mat in [(1.035,.085,chrome),(1.055,.066,lamp)]:
            light=disc("Lamp",body,(x,y,h-.153),radius,.034,mat)
            light.rotation_euler=(0,Z,0)
    return root,body,wheels,r
