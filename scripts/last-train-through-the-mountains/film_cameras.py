"""Seven timed shots for the mountain crossing. All transforms use metres."""
from math import atan2, hypot, sin, cos, pi
import bpy
from mathutils import Vector
import mountain_line as line

CUTS = ((1,'River ascent',30),(145,'Portal lights',44),(289,'Into daylight',38),
        (481,'Viaduct tracking',42),(673,'Crank pins',32),
        (817,'Skardli platform',32),(961,'Last window',39))


def ease(t):
    t = min(1,max(0,t))
    return t*t*(3-2*t)


def pose(index,f,t):
    d = line.offset(f)
    p = line.point
    u = ease(t)
    if index==0:
        lift = ease((t-.09)/.91)
        pan = ease((t-.3)/.7)
        eye = (14-28*u,-26+10*u,-22.5+31*lift)
        aim = (1-56*pan,2+11*pan,-20+22*ease(t/.84))
    elif index==1:
        eye = p(line.PORTAL+27-4*ease(t/.85),-5.1+1.45*u,2.8-.68*u)
        aim = p(line.PORTAL,0,3.72-.28*u)
    elif index==2:
        # Travel with the engine, opening from a three-quarter view to broadside.
        eye = p(d+27-8*u,-7.3-23*u,2.7+4*u)
        aim = p(d+5-6*u,0,3.21-.92*u)
    elif index==3:
        # Exact approved 42 mm crossing at the midpoint of the camera move.
        eye = (34+.53*d,-54+.002*d*d,6+.0029*d*d)
        aim = (.865*d,.0027*d*d,-.7+.00145*d*d)
    elif index==4:
        eye = p(d+6.2-2.55*u,-5.65+.88*u,1.58-.39*u)
        aim = p(d+3.88+1.82*u,-.91,1.01)
    elif index==5:
        eye = p(116-2.8*u,-6.5,2.04+.24*u)
        aim = p(103.65-1.65*u,1.75,2.26)
    else:
        # Stop the crane before the tail vanishes to leave an empty-track hold.
        rise = ease(t/.77)
        eye = p(106+2*rise,-18-5*rise,4.1+10.2*rise)
        aim = p(114+6*rise,0,2.24-2.44*rise)
    return Vector(eye),Vector(aim)


def foreground(b):
    # Water level intersects the bottom masonry courses. Flow runs downstream.
    water = b.mat('River | cold current',(.019,.063,.079),1.48,.31)
    bsdf = water.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Roughness'].default_value = .21
    import weather_motion
    weather_motion.drift(water,(.41,-1.34,0))
    b.g = b.Parts()
    def point(i,j):
        y = -46+j*.64
        x = -30+i*.72-.63*min(0,y)
        return x,y,-24.72+.061*b.fb(x*.68,y*1.75)+.023*sin(6*x+12*y)
    b.surface(156,85,point,water)
    b.weathered_surface('River below the piers')
    b.g = b.Parts()
    for x in (-7.5,7.5):
        for i in range(12):
            a = i*2*pi/12
            x1,y1,_ = line.point(x+1.83*cos(a),3.06*sin(a))
            b.rod((x1,y1,-25.4),(x1+.1,y1,-24.64+.17*cos(i*8)),.63,b.rock,7,.43)
    # The westward view looks below the distant ridge at the edge of the
    # original still. Continue the gorge floor beneath the existing terrain.
    b.box(0,0,-46,640,540,3,b.rock)
    b.g.finish('Pier footings and canyon floor')
    # Short flagstone platform opposite the station keeps the viewing axis.
    b.g = b.Parts()
    for j in range(15):
        x = 104.5+j
        b.box(x,-4.8,-3.65,1,5.7,7.88,b.dark)
        for k in range(10):
            b.box(x+.21*(k%2),-7.67,.085-k*.42,.986,.18,.405,b.rock)
        b.box(x,-4.8,.365,.989,5.7,.15,b.wood)
        b.box(x,-2.19,.44,.988,.47,.08,b.dark)
        b.rod((x,-7.48,.4),(x,-7.48,1.47),.052,b.iron)
    for z in (.91,1.46):
        b.rod((104,-7.48,z),(119,-7.48,z),.049,b.iron)
    b.bend()
    b.g.finish('Valley platform',.009)
    # Double-sided name board set across the platform, facing the arrival.
    enamel = b.mat('Halt | enamel',(.016,.038,.051),0,.19)
    lettering = b.mat('Halt | lettering',(.92,.84,.68),0,0,.55)
    b.g = b.Parts()
    x,y = 106.4,-3.92
    for dy in (-1.07,1.07):
        b.rod((x,y+dy,.44),(x,y+dy,3.69),.045,b.iron)
    b.box(x,y,3.29,.112,2.46,.63,lettering)
    b.box(x,y,3.29,.124,2.401,.565,enamel)
    b.bend()
    b.g.finish('Platform name board',.007)
    for side in (-1,1):
        data = bpy.data.curves.new('Skardli lettering','FONT')
        data.body,data.size,data.extrude = 'SKARDLI',.403,.004
        data.align_x,data.align_y = 'CENTER','CENTER'
        data.materials.append(lettering)
        label = b.obj('Name board lettering',data)
        label.location = line.point(x+side*.067,y,3.29)
        label.rotation_euler = (pi/2,0,line.pose(x)[2]+side*pi/2)
    # Close the underside of the valley where the tracking shot sees past
    # the original bank. Keep all added rock below the crest.
    b.g = b.Parts()
    def bank(i,j):
        x = 14+i*.65
        y = 26+2.5*b.fb(.072*x,.12*j)
        return x,y,-46+(b.ground(x,y)+46)*j/44
    b.surface(45,102,bank,b.rock)
    b.weathered_surface('Deep gorge return')


def prune(scene):
    # Keep the locomotive visible between the trees. Reduce the height of
    # foreground saplings in the sightline, preserving their planting points.
    trees = [o for o in scene.objects if o.name.startswith(('Birch','Spruce'))
             and -73<o.location.x<66 and -45<o.location.y<13]
    for i in (2,3):
        start,end = CUTS[i][0],CUTS[i+1][0]-1
        for f in range(start,end+1,3):
            eye,_ = pose(i,f,(f-start)/(end-start))
            for station in (0,4,8):
                target = Vector(line.point(line.offset(f)+station,0,1.15))
                axis = target-eye
                for tree in trees:
                    base = tree.location
                    weight = (base.xy-eye.xy).dot(axis.xy)/axis.xy.length_squared
                    if not 0<weight<1:
                        continue
                    pos = eye+weight*axis
                    if (pos.xy-base.xy).length>tree.scale.z*.31+1.35:
                        continue
                    high = max(.55,pos.z-base.z-.48)
                    if high<tree.scale.z:
                        tree.scale *= high/tree.scale.z


def build(b):
    scene = b.s
    b.group('09 | Film cameras and foreground')
    foreground(b)
    prune(scene)
    scene.timeline_markers.clear()
    scene['cut_version'] = '8.5'
    for i,(start,name,lens) in enumerate(CUTS):
        end = CUTS[i+1][0]-1 if i+1<len(CUTS) else scene.frame_end
        cam = b.obj(name,bpy.data.cameras.new(name))
        cam.data.lens = lens
        cam.data.clip_end = 1500
        cam.data.clip_start = .06
        frames = range(start,end+1)
        rows = []
        for frame in frames:
            eye,aim = pose(i,frame,(frame-start)/(end-start))
            dx,dy,dz = aim-eye
            yaw = atan2(-dx,dy)
            if rows:
                yaw += 2*pi*round((rows[-1][-1]-yaw)/(2*pi))
            rows.append((*eye,atan2(hypot(dx,dy),-dz),yaw))
        line.bake(cam,[('location',i) for i in range(3)]+[('rotation_euler',0),('rotation_euler',2)],rows,frames)
        scene.timeline_markers.new(name,frame=start).camera = cam
    scene.frame_set(line.HERO)
