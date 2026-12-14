"""Shared extension for the fan-equipped house, run by the builder and live script."""
home=scene.collection.children["Compact Home 70"]
assert "19   Raised floor" not in bpy.data.collections
assert "18   Dining fan" in home.children
old_camera=scene.camera
garden=home.children["13   Garden and sun"]
terrace=home.children["11   Terrace"]
mats=bpy.data.materials
teak=mats["Thermowood"]
oakwood=mats["Larch 0"]
dark=mats["Graphite"]
gold=mats["Brass"]
ivory=mats["Sand canvas"]
red=mats["Terracotta"]
jade=mats["Spruce velvet"]
lit=mats["Opal lights"]
granite=mats["Granite"]
rng=Random(781)
t.group("19   Raised floor")
# Keep the floor datum used by all room measurements. Lower the site.
grade=-1.234
for item in list(garden.objects):
    if item.type in ("MESH","CURVE") and item.name!="Distant sky":
        item.location.z-=.821
        if item.name.startswith("Stepping stone"):
            item.location.y-=1.52
            item.location.z-=.034
        if item.name.startswith(("Distant fir","Garden tree","Branch","Canopy")):
            item.hide_render=item.hide_viewport=True
for item in list(terrace.objects):
    if item.name.startswith(("Garden step","Tread")):
        item.hide_render=item.hide_viewport=True
for x in [.08,2.66,5.04,7.74,9.91]:
    for y in [-3.24,-.08,3.46,6.99]:
        if y< -3 and x>8:
            continue
        t.box("Concrete pier",(x,y,-.80),(.29,.29,.9),granite,.018)
        t.box("Foot",(x,y,-1.16),(.46,.46,.17),granite,.018)
        t.box("Pier collar",(x,y,-.465),(.36,.36,.13),dark,.009)
for i in range(7):
    y=-3.6-i*.32
    z=-.034-.15*(i+1)
    t.box("Stair tread",(3.9,y,z-.032),(2.08,.32,.064),oakwood,.009)
    t.box("Riser",(3.9,y+.129,z+.044),(2.044,.044,.093),teak,.004)
    for side in [-1,1]:
        x=3.9+side*1.009
        t.box("Stair picket",(x,y,z+.355),(.053,.053,.79),dark,.006)
        if i in (0,3,6):
            t.box("Newel",(x,y,(z+.75+grade)/2),(.092,.092,z+.75-grade),teak,.008)
for x in [2.891,4.909]:
    for z,h,mat in [(-.762,.155,dark),(.115,.077,oakwood)]:
        t.box("Stair rail" if z>0 else "Stringer",(x,-4.56,z),(.102,2.493,h),mat,.016,rot=(atan(.15/.32),0,0))

t.group("20   Climbing garden")
leafy=[mats["Foliage "+str(i)] for i in range(4)]
flower=t.mat("Bougainvillea",(.86,.055,.195),.58)
for y in [-3.18,-1.86,-.54]:
    t.box("Trellis post",(-.036,y,1.067),(.083,.076,2.19),teak,.006)
for i in range(12):
    t.box("Trellis horizontal",(-.044,-1.86,.234+i*.17),(.036,2.66,.035),oakwood,.004)
for i in range(15):
    t.box("Trellis vertical",(-.068,-3.12+i*.18,1.16),(.028,.028,1.96),oakwood,.004)
for j in range(5):
    y=-3.04+j*.58
    points=[]
    height=[2.15,1.64,1.18,1.96,2.1][j]
    for i in range(26):
        z=grade+.06+(height-grade)*i/25
        yy=y+.104*sin(6*z+j)
        points.append((-.15,yy,z))
        for k in [-1,1]:
            pos_y=yy+.091*k
            leaf=t.oval("Vine leaf",(-.146,pos_y,z),(.052,.119,.046),rng.choice(leafy),sides=9)
            leaf.rotation_euler.x=k*rng.uniform(.25,1.1)
            if i>17 and rng.random()<.36:
                t.oval("Bract",(-.205,pos_y,z+.05),(.054,.068,.063),flower,sides=8)
    t.tube("Climber",points,.014,leafy[2])
# Split coconut fronds and broad banana leaves.
t.group("21   Village")
for x,y,h in [(-3.3,2.48,6.7),(-3.6,6.6,5.6),(13.55,3.1,6.55),(13.1,.58,5.3),
              (2,10,7.6),(6.5,12,6.3),(10,11,7.2),(-7,12,8),(16,8,8),(-6,-6,6.8),
              (11.35,-5.2,3.4),(-1.15,-3.25,2.45),(9.8,-2.45,2.86),(12.7,5.44,3.5),
              (4,10,4),(-3,0,3.3),(13,-4,6.85),(6,-12,6.45),(-9,-10,5.8)]:
    palm=h>4
    t.lathe("Palm trunk",(x,y,grade),[(.21,0),(.138,.68*h),(.088,h)],teak,12,.12)
    for j in range(14):
        a=j*2.4
        length=(2.45 if palm else 1.52)*rng.uniform(.72,1.18)
        verts=[]
        faces=[]
        spine=[]
        for i in range(21):
            u=i/20
            r=u*length
            z=grade+h+length*((1.28-.082*j)*u-.98*u*u)
            cx,cy=x+r*cos(a),y+r*sin(a)
            spine.append((cx,cy,z))
            w=(.36 if palm else .32)*sin(pi*u)**.72+.005
            if palm and i%2:
                w*=.48
            for k in [-1,0,1]:
                verts.append((cx-k*w*sin(a)+abs(k)*w*.31*cos(a),cy+k*w*cos(a)+abs(k)*w*.31*sin(a),z-abs(k)*w*.61))
            if i:
                for n in [3*i-3,3*i-2]:
                    faces.append((n,n+3,n+4,n+1))
        t.mesh("Palm frond",verts,faces,rng.choice(leafy[:3]))
        t.tube("Midrib",spine,.016,leafy[3])
for x,y in [(-12,5),(15,12),(0,18),(8,20),(21,-3),(1,-22)]:
    t.box("Neighbour",(x,y,1.15),(5,4,2.76),rng.choice([oakwood,ivory,teak]))
    for k in [-1,1]:
        t.box("Village roof",(x,y+1.31*k,3.02),(6,3.1,.14),red,.013,rot=(-k*.5,0,0))
        for off in [-1,1]:
            t.box("Shutter",(x+off*1.25,y+k*2.03,1.46),(1,.09,1.1),jade)
            t.box("Stilt",(x+off*2.1,y+k*1.71,-.72),(.23,.23,1.1),granite)
# Woven porch lamps.
for x in [1.61,6.03]:
    t.tube("Pendant cord",[(x,-1.89,2.37),(x,-1.89,2.145)],.01,dark)
    t.oval("Warm bulb",(x,-1.89,2.013),(.068,.068,.094),lit)
    for i in range(18):
        a=i*2*pi/18
        t.tube("Rattan rib",[(x+r*cos(a),-1.89+r*sin(a),z) for r,z in [(.039,2.15),(.152,2.05),(.188,1.956),(.136,1.877)]],.008,oakwood)
    for r,z in [(.15,2.05),(.187,1.956),(.136,1.877)]:
        t.tube("Woven rim",[(x+r*cos(i*pi/16),-1.89+r*sin(i*pi/16),z) for i in range(33)],.009,teak)

t.group("22   Kitchen extractor")
# Retain the retired window components hidden for reversible live edits.
for ob in list(home.all_objects):
    x,y,z=ob.location
    if 7.87<x<9.43 and -.38<y<0 and ob.name.startswith(("Window","Mullion","Frame","Reveal","Drip flashing")):
        ob.hide_render=ob.hide_viewport=True
    if ob.name=="Curtains | Kitchen front" or (ob.parent and ob.parent.name=="Curtains | Kitchen front"):
        ob.hide_render=ob.hide_viewport=True
t.box("Kitchen infill",(8.65,-.12,1.785),(1.54,.24,.77),ivory,.002)
for i in range(11):
    x=7.88+(i+.5)*.14
    t.box("Infill cladding",(x,-.262,1.785),(.136,.044,.77),oakwood,.003)
    t.box("Infill batten",(x-.052,-.288,1.785),(.029,.029,.77),oakwood,.003)
celadon=[t.mat("Celadon "+str(i),(.18*c,.395*c,.339*c),.22) for i,c in enumerate([.89,1,1.09])]
t.box("Grout",(8.76,.005,1.55),(2.475,.009,1.22),ivory)
for i in range(22):
    for j in range(6):
        t.box("Glazed tile",(7.58+i*.1125,.016,1.039+j*.203),(.11,.014,.2),rng.choice(celadon),.003)
steelcoat=t.mat("Brushed pewter",(.29,.34,.34),.29,.74)
t.box("Range hood",(8.449,.332,1.754),(.778,.528,.087),dark,.022)
t.box("Extractor lip",(8.449,.332,1.801),(.786,.535,.017),steelcoat,.006)
t.box("Chimney",(8.449,.332,2.285),(.296,.266,.97),steelcoat,.011)
t.box("Flue collar",(8.449,.332,2.744),(.339,.314,.067),dark,.008,rot=(atan(.46),0,0))
for k in [-1,1]:
    t.box("Hood light",(8.449+.325*k,.332,1.71),(.023,.331,.009),lit)
for i in range(22):
    t.box("Grease filter",(8.18+.025*i,.332,1.709),(.011,.399,.009),steelcoat,.002)
for i in range(4):
    t.box("Hood control",(8.616+.048*i,.598,1.753),(.023,.009,.012),gold,.002)
t.group("23   Home details")
sunset=t.mat("Persimmon",(.99,.36,.087))
mist=t.mat("Lagoon",(.19,.48,.46))
paper=t.mat("Rice paper",(.92,.82,.61))
# Local artwork faces toward negative Y.
def print_panel(x,y,z,angle,w,h,index):
    frame=t.obj("Landscape print",location=(x,y,z))
    frame.rotation_euler.z=angle
    t.box("Wood frame",(0,0,0),(w,.038,h),teak,.012,frame)
    t.box("Paper mat",(0,-.021,0),(w-.042,.009,h-.042),paper,.003,frame)
    t.box("Sky",(0,-.027,0),(.81*w,.006,.81*h),[ivory,mist,red][index],.002,frame)
    t.oval("Sun",(.12*w,-.035,.141*h),(.132*w,.006,.132*w),[sunset,paper,ivory][index],frame)
    for j in range(3):
        verts=[]
        for i in range(25):
            u=i/24
            top=.025-.109*j+.078*cos(u*7+index+j*2)+.042*sin(12*u+j)
            for level in [-.403,top]:
                verts.append(((u-.5)*.804*w,-.042-.004*j,level*h))
        t.mesh("Mountain silhouettes",verts,[(i,i+2,i+3,i+1) for i in range(0,48,2)],[red,jade,teak][(j+index)%3],frame)
for i in range(3):
    print_panel(.876+i*.564,3.624,1.922,0,.483,.712,i)
for i in range(2):
    print_panel(.025,5.21+i*.82,1.465,pi/2,.662,.904,i)
    print_panel(3.525,4.21+i*.62,1.54,pi/2,.516,.773,i+1)
    print_panel(6.225,4.52+i*.95,1.553,pi/2,.65,.935,i)
    print_panel(6.075,5.33+i*.76,1.48,-pi/2,.59,.816,2-i)
print_panel(7.12,6.967,1.556,0,.862,1.08,2)
for i in range(3):
    t.box("Floating shelf",(8.716,3.514,1.31+i*.388),(1.17,.256,.037),teak,.008)
    for j in range(4):
        x=8.288+j*.243
        t.lathe("Celadon jar",(x,3.48,1.329+i*.388),[(.055,0),(.076,.048),(.068,.126),(.04,.153),(.043,.18)], [mist,ivory,red,jade][(j+i)%4])
for x,y,h in [(1.765,1.88,.501),(2.135,3.448,.514)]:
    for i in range(3):
        t.box("Book",(x,y,h+.019+i*.034),(.24,.158,.031),[red,paper,jade][i],.005,rot=(0,0,.11*i))
mirror=t.mat("Mirror silver",(.76,.84,.86),.095,1)
t.box("Vanity frame",(9.963,4.232,1.56),(.057,.669,.81),teak,.024)
t.box("Mirror",(9.928,4.232,1.56),(.018,.602,.748),mirror,.009)
for x,y in [(1.65,5.46),(5.14,5.43),(7.08,5.5),(9.04,5.1)]:
    t.light("Room fill",(x,y,2.49),(x,y,0),58,(1,.831,.63),1.43)
t.group("24   Room cameras")
views=[
 ("garden",(-3.2,-17.7,5.32),(4.58,.69,1.02),42),
 ("steps",(8.89,-10.57,1.48),(3.98,-1.13,.77),29),
 ("porch",(5.04,-3.04,1.28),(.38,-1.87,1.06),28),
 ("sofa",(.43,-1.91,1.15),(4.7,-2.42,.91),19),
 ("lounge",(4.63,3.13,1.58),(1.19,1.52,1.28),27),
 ("media",(2.78,.46,1.28),(1.26,3.57,1.23),25),
 ("dining",(2.20,2.85,1.3),(5.81,1.52,1.62),26),
 ("table",(7.43,2.99,1.48),(5.18,1.38,1.26),23),
 ("kitchen",(5.75,3.37,1.67),(9.36,1.12,1.33),31),
 ("stove",(7.12,2.86,1.37),(8.63,.33,1.34),27),
 ("main",(2.85,3.98,1.45),(1.26,5.95,1.01),20),
 ("wardrobe",(.26,6.51,1.35),(2.74,5.18,1.06),21),
 ("single",(4.25,3.89,1.38),(5.04,6.14,1.06),19),
 ("guest",(5.78,6.65,1.41),(4.39,4.87,1.09),19),
 ("hall",(6.71,2.63,1.42),(7.01,6.99,1.42),25),
 ("passage",(6.6,6.38,1.53),(6.99,2.32,1.29),22),
 ("laundry",(8.34,4.02,1.44),(9.06,6.41,1.11),18),
 ("vanity",(8.23,5.87,1.53),(9.79,4.63,1.19),17)]
for label,eye_pos,aim,lens in views:
    viewcam=t.camera(eye_pos,aim,lens=lens)
    viewcam.name="Tour | "+label
    viewcam.data.name="Lens | "+label
    viewcam.data.clip_start=.032
    viewcam.data.display_size=.14
scene.camera=old_camera

