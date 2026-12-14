# Christmas Eve
rng=Random(1224)
def grow(obj,a,b):
    key(obj,"scale",a,(.0001,)*3)
    key(obj,"scale",b,(1,)*3)
def ball(label,pos,r,m,parent=None):
    return t.oval(label,pos,(r,r,r),m,parent,sides=10)
def line(label,pts,r,m,parent=None):
    return t.tube(label,pts,r,m,parent)
def move(obj,f,pos):
    key(obj,"location",f,pos)
def turn(obj,f,a):
    key(obj,"rotation_euler",f,(0,0,a))
def shot(obj,f,pos,aim):
    move(obj,f,pos)
    key(obj,"rotation_euler",f,(Vector(aim)-Vector(pos)).to_track_quat("-Z","Y").to_euler())

t.group("09 Christmas Eve")
cream=t.mat("Parchment",(.97,.759,.463))
skin=t.mat("Beech",(.83,.46,.237))
fox=t.mat("Copper",(.92,.18,.028))
coal=t.mat("Liquorice",(.009,.004,.003))
mint=t.mat("Mint",(.037,.54,.38))
cocoa=t.mat("Chocolate",(.073,.015,.004),.23)
steam=t.mat("Tracing paper",(.68,.78,.91),.85,0,.17)
rose=t.mat("Velvet red",(.66,.009,.022),.23,.4)
# A porcelain mug with a rolled rim and a looping handle.
cx,cy=2.93,-.65
t.lathe("Enamel mug",(cx,cy,-.08),[(.32,0),(.37,.04),(.404,.72),(.39,.74),(.367,.73),(.334,.12)],red,56)
t.lathe("Drinking chocolate",(cx,cy,.596),[(.371,0),(.371,.006)],cocoa,52)
for z in [.048,.5,.64]:
    t.lathe("Gilt band",(cx,cy,z),[(.377+.05*z,0),(.377+.05*z,.013)],gold,50)
line("Handle",[(cx+.34+.285*sin(i*pi/20),cy,.292+.232*cos(i*pi/20)) for i in range(21)],.054,red)
for j in range(6):
    a=j*2.4
    t.box("Marshmallow",(cx+.182*cos(a),cy+.163*sin(a),.619),(.119,.116,.09),snow,.029,rot=(.16,.22,a))
for j in range(9):
    a=j*2*pi/9
    ball("Polka dot",(cx+.392*cos(a),cy+.392*sin(a),.297),.028,cream)
for x,y in [(-2.94,-1.39),(-2.27,-1.69)]:
    pts=[(sin(i*pi/32)**3*.284,(13*cos(i*pi/32)-5*cos(i*pi/16)-2*cos(3*i*pi/32)-cos(i*pi/8))*.017) for i in range(64)]
    cake=shape("Gingerbread",pts,0,ochre,None,.063)
    cake.location=(x,y,-.006)
    cake.rotation_euler.x=-pi/2
    line("Icing",[(x+u*.81,y+v*.81,.006) for u,v in pts+[pts[0]]],.012,snow)
for x,y in [(-2.84,-.072),(2.34,-1.578)]:
    t.lathe("Dried orange",(x,y,-.077),[(.29,0),(.29,.038)],fox,48)
    for j in range(10):
        a=j*pi/5
        line("Pith",[(x,y,-.034),(x+.263*cos(a),y+.263*sin(a),-.034)],.008,cream)
for i in range(3):
    line("Cinnamon",[(2.37+i*.076,-1.99,-.027),(3.15+i*.072,-1.52,-.027)],.038,oak)
t.box("Envelope",(-2.92,1.944,-.048),(1.64,.81,.024),cream,.01,rot=(0,0,.13))
t.lathe("Wax seal",(-2.91,1.89,-.033),[(.148,0),(.14,.046)],berry,30,.05)
line("Pen",[(-3.88,1.23,-.021),(-2.36,1.655,-.021)],.043,pine)
line("Nib",[(-2.36,1.655,-.021),(-2.186,1.7,-.021)],.026,gold)
for side in [-1,1]:
    for j in range(3):
        x=side*(2.12+j*.45)
        y=2.02+j*.17
        line("Twig",[(x,y,.02),(x+side*.76,y-.9,.062)],.024,oak)
        for i in range(18):
            u=i/18
            for k in [-1,1]:
                line("Needle",[(x+side*.76*u,y-.9*u,.037),(x+side*(.76*u+.14+.115*k),y-.9*u-.15+.12*k,.09)],.016,pine)
        for k in range(4):
            ball("Holly",(x+side*(.41+.068*cos(k*1.57)),y-.48+.064*sin(k*1.57),.122),.062,rose)
# Fireside and out-of-focus tree.
t.box("Hearth surround",(-3.43,4.49,1.2),(3.58,.43,2.7),berry,.08)
t.box("Firebox",(-3.43,4.236,.893),(2.88,.13,1.84),coal,.05)
t.box("Mantel",(-3.43,4.41,2.61),(3.91,.7,.16),oak,.034)
for i in range(16):
    x=-4.65+i*.16
    flame=t.lathe("Ember",(x,4.107,.09),[(.127,0),(.154,.28),(.017,rng.uniform(.49,1.27))],warm,10)
    for f in range(1,722,24):
        key(flame,"scale",f,(1,1,.86+.17*sin(i+f*pi/48)))
for j in range(6):
    t.lathe("Parlour fir",(3.96,3.51,j*.477),[(1.52-j*.184,0),(.06,1.53)],pine,28,.083)
    for i in range(22):
        a=i*pi/11
        ball("Parlour lights",(3.96+(1.46-j*.184)*cos(a),3.51+(1.46-j*.184)*sin(a),j*.477+.1),.046,warm)
# A roll of cut paper light behind the mountains.
t.group("10 Polar sky")
aurora=t.obj("Northern lights",parent=lid,location=(0,-.063,2.327))
grow(aurora,505,548)
for j,col in enumerate([(.042,.61,.454),(.071,.423,.522),(.123,.21,.452),(.203,.109,.368)]):
    mat=t.mat("Polar silk",col,.54,0,1.05-j*.16)
    verts=[]
    for i in range(91):
        u=i/90
        z=.119*sin(11*u)+.103*cos(6*u)+.043*sin(19*u)+.245*u**3
        for k in [j,j+1]:
            verts.append(((u-.5)*3.56,0,z+sin(u*pi)*(.055*k+.024*k*k)-.21))
    t.mesh("Aurora ribbon",verts,[(i,i+1,i+3,i+2) for i in range(0,180,2)],mat,aurora)
for f in [510,550,590,630,670,710,750]:
    move(aurora,f,(.074*sin(f*pi/80),-.063,2.356+.046*cos(f*pi/80)))
for i in range(95):
    x=rng.uniform(-1.84,1.84)
    ball("Distant star",(x,-.026,rng.uniform(1.2,2.89)),rng.uniform(.002,.009),star,lid)
# Snow layers repeat at 96 frames.
flakes=t.obj("First snow",location=(0,0,1.43))
grow(flakes,310,345)
for j in range(24):
    group=[]
    for i in range(13):
        r=rng.uniform(.004,.014)
        group.append(((rng.uniform(-1.89,1.89),rng.uniform(-.88,1.13),rng.uniform(-.058,.058)),(r,r,r)))
    fl=t.balls("Snowfall",group,snow,flakes,6)
    for f in range(290+j*4-96,820,96):
        for step in range(5):
            move(fl,f+step*23,(.047*sin(j+step*1.7),0,1.345-.65*step))
        for a,b in [(0,.0001),(14,1),(74,1),(92,.0001)]:
            key(fl,"scale",f+a,(b,b,b))
t.group("11 Christmas market")
square=t.obj("Village life")
grow(square,237,273)
def present(x,y,size,m,parent):
    t.box("Parcel",(x,y,size/2),(size,size,size),m,.004,parent)
    for w,d in [(size+.004,.018),(.018,size+.004)]:
        t.box("Ribbon",(x,y,size/2),(w,d,size+.005),gold,.001,parent)
    ball("Bow",(x,y,size+.017),.019,gold,parent)
for j in range(7):
    present(-.247+j*.099,.019,.071+.023*(j%3),[red,mint,blue][j%3],square)
for j in range(3):
    x=[-.787,.593,1.379][j]
    y=[.435,.406,.411][j]
    t.box("Market counter",(x,y,.103),(.363,.132,.203),oak,.006,square)
    for k in [-1,1]:
        t.box("Stall post",(x+.161*k,y,.239),(.017,.024,.32),gold,.003,square)
    for i in range(9):
        xx=x-.176+i*.044
        m=snow if i%2 else [red,pine,blue][j]
        t.box("Awning",(xx,y,.399),(.044,.234,.018),m,.003,square,(.23,0,0))
        ball("Valance",(xx,y-.11,.364),.023,m,square)
        ball("Market goods",(xx,y-.01,.224),.022,[ochre,red,mint][j],square)
for x in [-1.025,.882]:
    t.lathe("Lamp post",(x,-.066,0),[(.042,0),(.021,.077),(.012,.45),(.054,.482)],pine,parent=square)
    t.box("Lantern",(x,-.066,.544),(.087,.087,.129),star,.009,square)
    t.lathe("Lamp hood",(x,-.066,.61),[(.078,0),(.006,.084)],pine,6,parent=square)
def person(x,y,s,m,kind):
    p=t.obj(kind,parent=square,location=(x,y,.013))
    p.scale=(s,)*3
    for k in [-1,1]:
        t.box("Boot",(k*.033,-.018,.035),(.045,.088,.064),coal,.009,p)
        line("Sleeve",[(k*.05,0,.177),(k*.092,-.013,.12)],.022,m,p)
        ball("Mitten",(k*.094,-.014,.118),.022,cream,p)
        ball("Eye",(k*.021,-.055,.241),.008,coal,p)
    t.lathe("Coat",(0,0,.052),[(.077,0),(.062,.118),(.037,.149)],m,14,parent=p)
    ball("Face",(0,0,.235),.061,skin,p)
    t.lathe("Cap",(0,0,.267),[(.071,0),(.049,.044),(.009,.086)],m,14,parent=p)
    ball("Pompom",(0,0,.355),.019,snow,p)
    t.lathe("Wool scarf",(0,0,.175),[(.062,0),(.062,.029)],gold,parent=p)
    return p
for i,(x,y) in enumerate([(-1.66,-.169),(-.61,.075),(-.496,.062),(.395,.059),(.545,.065),(1.09,-.751),(1.51,-.691),(-1.23,-.69),(-.675,.589)]):
    person(x,y,.62+.134*(i%3),[red,blue,mint,berry,ochre][i%5],"Villager")
for i in range(2):
    p=person(0,0,.61,[rose,blue][i],"Skater")
    for j in range(37):
        a=j*pi/4+i*pi
        # Leave room for the mittens beyond the end of the wooden bridge.
        move(p,289+j*12,(-.14+.434*cos(a),-.686+.143*sin(a),.017))
        turn(p,289+j*12,.43*sin(a))
line("Broom",[(1.55,-.77,.01),(1.409,-.77,.549)],.009,oak,square)
for i in range(7):
    line("Straw",[(1.53,-.77,.112),(1.49+.019*i,-.77,.017)],.009,ochre,square)
t.group("12 Forest and flight")
def animal(x,y,z,s,m,parent,antlers):
    deer=t.obj("Reindeer" if antlers else "Fox",parent=parent,location=(x,y,z))
    deer.scale=(s,)*3
    t.oval("Body",(0,0,.122),(.111,.045,.056),m,deer,sides=12)
    line("Neck",[(.065,0,.135),(.109,0,.225)],.026,m,deer)
    t.oval("Head",(.134,0,.226),(.056,.036,.036),m,deer,sides=10)
    ball("Nose",(.188,0,.221),.013,red if antlers else coal,deer)
    for k in [-1,1]:
        for f in [-1,1]:
            line("Leg",[(k*.061,f*.023,.108),(k*.09+f*.027,f*.028,.013)],.009,m,deer)
        line("Ear",[(.104,.021*k,.236),(.082,.031*k,.278)],.011,m,deer)
        if antlers:
            line("Antler",[(.13,.018*k,.242),(.093,.036*k,.31),(.031,.04*k,.339)],.007,m,deer)
            line("Point",[(.093,.036*k,.31),(.104,.034*k,.352)],.006,m,deer)
    if not antlers:
        line("Tail",[(-.07,0,.132),(-.18,0,.074),(-.235,0,.148)],.029,m,deer)
    return deer
animal(-1.61,-.619,.012,.82,oak,square,True)
animal(-1.42,-.726,.015,.51,skin,square,True)
cub=animal(0,0,0,.49,fox,square,False)
for f,x in [(300,-1.48),(450,-.981),(585,-.89)]:
    move(cub,f,(x,-.958,.014))
animal(.827,-.77,.015,.48,oak,square,False)
flight=t.obj("Christmas flight",parent=lid)
for j in range(3):
    animal(.291+j*.232,0,.028*j,.59,ink,flight,True)
line("Reins",[(0,0,.06),(.831,0,.127)],.006,gold,flight)
shape("Sleigh",[(-.18,.054),(-.24,.184),(-.103,.14),(.096,.118),(.188,.16),(.114,.037)],0,berry,flight)
line("Runner",[(-.215,0,0),(.14,0,0),(.2,0,.042)],.009,gold,flight)
t.oval("Santa coat",(-.034,0,.174),(.072,.05,.099),red,flight)
ball("Beard",(-.008,-.037,.226),.053,snow,flight)
ball("Rosy face",(-.016,-.041,.271),.043,skin,flight)
shape("Santa hat",[(-.073,.281),(.031,.286),(-.11,.374)],-.056,red,flight)
ball("Tassel",(-.11,-.053,.373),.015,snow,flight)
for i in range(37):
    ball("Gold trail",(-.23-rng.random()*.53,rng.uniform(-.02,.02),rng.uniform(-.034,.113)),rng.uniform(.003,.012),star,flight)
for f,x,z,r in [(545,-1.77,1.98,.001),(561,-1.11,2.04,.68),(600,.62,2.185,.68),(622,1.31,2.39,.63),(643,1.83,2.55,.001)]:
    move(flight,f,(x,-.122,z))
    key(flight,"scale",f,(r,r,r))
# Individual gables, tiny doors, lit signs and climbing steam.
t.group("13 Village details")
def puff(x,y,z,parent,phase):
    for j in range(4):
        o=ball("Steam",(x,y,z),.026,steam,parent)
        for f in range(191+phase+j*24,799,96):
            for step,r in [(0,.003),(19,.82),(42,1.35),(79,.003)]:
                u=step/79
                move(o,f+step,(x+.098*u+.021*sin(7*u),y,z+.294*u))
                key(o,"scale",f+step,(r,r,r))
for j,house_obj in enumerate([o for o in scene.objects if o.name.split(".")[0]=="House"]):
    elems=list(house_obj.children)
    chim=next(o for o in elems if o.name.startswith("Chimney"))
    w=chim.location.x/.32
    h=chim.location.z-w*.27
    if j in [0,1,4,6]:
        puff(chim.location.x,.024,chim.location.z+.087,house_obj,26)
    ball("Door knob",(.029,-.038,.092),.009,gold,house_obj)
    for k in [-1,1]:
        t.box("Gable trim",(k*(w/2-.018),-.022,h/2),(.022,.021,h),cream,.001,house_obj)
    if j!=2:
        ball("Attic light",(0,-.037,h+.036),.034,warm,house_obj)
    if j in [1,6,7]:
        t.box("Shop sign",(0,-.047,h*.599),(.298,.02,.079),pine,.006,house_obj)
        t.text("Sign",["BAKERI","POST","STASJON"][[1,6,7].index(j)],(0,-.061,h*.599),.045,cream,house_obj)
    for o in elems:
        if o.name.startswith("Light"):
            grow(o,242+j*8,251+j*8)
for o in list(scene.objects):
    if o.name.startswith("Light bulb"):
        start=479+int(57*o.location.z)
        grow(o,start,start+11)
    if o.name.startswith("Flame"):
        for f in range(1,722,8):
            key(o,"scale",f,(1,1,.91+.14*sin(f*pi/16)))
puff(.093,0,.33,train,4)
ball("Headlamp",(.148,-.068,.182),.032,star,train)
for i in range(4):
    for k in [-1,1]:
        pin=t.obj("Crank",parent=train,location=(-i*.351+k*.092,-.095,.091))
        ball("Pin",(.024,0,0),.008,cream,pin)
        for j in range(25):
            u=j/24
            key(pin,"rotation_euler",384+j*4,(0,1.721*(3*u*u-2*u*u*u)/.045,0))
for i in range(4):
    t.box("Stone pier",(-.651+.434*i,0,-.004),(.075,.091,.045),blue,.006,rail)
    if i<3:
        line("Arch",[(-.434+.434*i+.205*cos(a*pi/20),-.044,-.026+.046*sin(a*pi/20)) for a in range(21)],.012,blue,rail)
for i in range(6):
    t.box("Bridge board",(-1.011+i*.054,-.605,.031),(.051,.268,.029),oak,.004,square)
for k in [-1,1]:
    line("Bridge rail",[(-1.034,-.614+.13*k,.129),(-.704,-.614+.13*k,.129)],.008,gold,square)
    for xx in [-1.034,-.704]:
        line("Post",[(xx,-.614+.13*k,.018),(xx,-.614+.13*k,.136)],.012,oak,square)
# Stagger distant printed trees in the gaps between the folds.
for i in range(76):
    x=-1.86+3.72*i/75
    h=rng.uniform(.4,.84)
    shape("Forest silhouette",[(x-.081,.06),(x,h),(x+.081,.06)],1.005,pine,square)
t.group("14 Greetings and views")
greet=scene.objects["Greeting"]
greet.data.size=.19
greet.location.y=-1.186
grow(greet,151,182)
message_ink=t.mat("Parchment.001",(.97,.759,.463),emission=1.0)
subtitle=t.text("Personal message","Må julen bringe glede, varme og mange små magiske øyeblikk.",(0,-1.344,.021),.074,message_ink,angle=(0,0,0))
grow(subtitle,166,193)
for name,f,pos,target,lens in [
    ("02 Golden letters",124,(.11,-2.39,3.58),(0,-.119,.21),46),
    ("03 Village",603,(1.19,-4.45,2.41),(0,.09,.72),42),
    ("04 Tree",596,(-.187,-2.53,.777),(.057,.179,.64),38),
    ("05 Train",448,(.42,-1.65,.418),(-.16,-.25,.165),35),
    ("06 Ice",612,(-.96,-2.23,.431),(-.18,-.656,.17),33),
    ("07 Bakery",475,(-1.315,-.62,.945),(-1.014,.83,.355),50),
    ("08 Church",596,(-.847,-1.311,1.16),(-.43,.836,.974),42),
    ("09 Forest",538,(-1.882,-1.57,.362),(-1.387,-.72,.173),34),
    ("10 Moon",600,(.857,-.428,2.494),(.98,1.39,2.436),49),
    ("11 Candlelight",690,(3.808,-3.133,1.72),(2.82,-.46,.351),43),
    ("12 Greeting",706,(.05,-3.4,3.15),(0,-1.07,.04),33)]:
    photo=t.camera(pos,target,lens=lens)
    photo.name=name
    photo.data.clip_start=.008
    photo.data.display_size=.093
    photo["still"]=f
cam["still"]=600
cam.data.lens=35
scene.camera=cam
for frame,pos,target in [
    (1,(4.72,-4.12,2.28),(2.71,-.41,.401)),
    (72,(1.61,-3.62,3.14),(.43,-.119,.182)),
    (126,(.196,-2.79,3.41),(0,-.124,.19)),
    (145,(.12,-3.977,3.97),(0,-.11,.248)),
    (212,(1.14,-8.86,4.93),(0,.1,1.23)),
    (230,(1.36,-8.93,4.54),(0,.12,1.24)),
    (315,(-.49,-5.28,2.59),(-.19,.28,.723)),
    (381,(-1.39,-2.424,1.14),(-.77,-.206,.37)),
    (456,(.131,-2.451,1.19),(.074,-.18,.399)),
    (485,(.301,-2.655,1.129),(.08,.04,.678)),
    (538,(.18,-3.33,1.23),(0,.147,.816)),
    (588,(.17,-2.923,1.98),(.174,1.146,2.13)),
    (617,(.736,-3.12,2.41),(.835,1.385,2.271)),
    (674,(.86,-8.46,4.63),(0,.17,1.24)),
    (720,(.82,-8.29,4.54),(0,.124,1.244))]:
    shot(cam,frame,pos,target)
# Still framing is independent of the moving camera.
hero=t.camera((.98,-8.18,4.48),(0,.12,1.235),lens=35)
hero.name="Postcard master"
scene.camera=cam
scene.render.engine="BLENDER_EEVEE"
scene.eevee.taa_render_samples=6
scene.render.fps=24
scene.render.resolution_x,scene.render.resolution_y=1920,1080
scene.render.resolution_percentage=100
scene.frame_end=720
scene.frame_set(697)

# Finishing details
for lamp in list(scene.objects):
    if lamp.type=="LIGHT":
        lamp.data.use_shadow=lamp.name=="Blue hour"
        if lamp.data.use_shadow:
            lamp.data.size=1.8
            lamp.data.use_shadow_jitter=False
for j in range(3):
    x=-.351*(j+1)
    box=t.obj("Freight",parent=train,location=(x,0,.224))
    if j==1:
        present(0,0,.083,red,box)
        present(.106,0,.067,mint,box)
    if j==2:
        for k in [-1,1]:
            t.lathe("Tree cargo",(k*.062,0,0),[(.062,0),(.004,.148)],pine,9,parent=box)
for i in range(3):
    x=-.35+i*.35
    t.box("Bridge parapet",(x,-.078,.03),(.348,.019,.054),blue,.005,rail)
    for j in range(6):
        t.box("Ashlar",(x-.145+j*.058,-.089,.03),(.054,.007,.042),snow,.002,rail)
for i in range(22):
    a=i*pi/11
    ball("Snow rim",(-.28+.813*cos(a),-.668+.316*sin(a),.009),.028,snow,square)
for i in range(14):
    a=i*.62
    t.oval("Footprint",(.694+.1*sin(a),-.981+.044*i,.004),(.017,.033,.006),blue,square,sides=8)
# Small printed accents on the hinged cover.
for sign in [-1,1]:
    for j in range(9):
        sparkle(sign*(1.25+.37*cos(j*2.4)),.062,.32+j*.282,.026+.022*(j%3),gold,lid,6)
for side in [-1,1]:
    for j in range(3):
        x=side*(.44+.236*j)
        shape("Foil fir",[(x-.106,2.42),(x,2.019+.047*j),(x+.106,2.42)],.061,gold,lid)
# Make the paper binding meet the base, including when viewed edge-on.
t.box("Hinged binding",(0,1.495,.051),(4,.06,.206),pine,.009)
scene.frame_set(697)

