"""Scenery on the straight sections. Local X follows the rail, Y points uphill."""
from math import cos, sin, pi, sqrt
import random

import bpy
from mathutils import Vector
import mountain_line as line


def build(b):
    rng = random.Random(8283)
    box, rod, mat = b.box, b.rod, b.mat
    stone = [mat('Portal granite %d'%i,(v,v*.96,v*.88),4) for i,v in enumerate((.14,.185,.225,.265,.31))]
    cream = mat('Ivory trim',(.77,.68,.49),10)
    board = mat('Enamel sign',(.014,.031,.047),0,.22)

    def finish(name,r=.012):
        b.g.v = [line.point(origin+x,y,z) for x,y,z in b.g.v]
        obj = b.g.finish(name,r)
        b.g = b.Parts()
        return obj

    def solid(x1,x2,profile,m):
        b.prism([(x,y,z) for x in (x1,x2) for y,z in profile],m)

    def place(name,data,x,y,z):
        ob = b.obj(name,data)
        ob.location = line.point(origin+x,y,z)
        ob.rotation_euler.z = line.pose(origin)[2]
        return ob

    def label(name,x,y,z,size,material,angle=0):
        font = bpy.data.curves.new(name,'FONT')
        font.body, font.size = name,size
        font.align_x, font.align_y = 'CENTER','CENTER'
        font.extrude = .006
        font.materials.append(material)
        ob = place(name,font,x,y,z)
        ob.rotation_euler.x = pi/2
        ob.rotation_euler.z += angle

    def lantern(x,y,z,watts):
        lamp = bpy.data.lights.new('Warm pool','POINT')
        lamp.energy, lamp.color, lamp.shadow_soft_size = watts,(1,.48,.2),.32
        place('Platform light',lamp,x,y,z)

    origin = line.PORTAL
    b.group('07 | Skardli tunnel')
    b.g = b.Parts()
    # A continuous arched lining, open at both ends. Front ring and jambs
    # stand proud of the wall. Profile vertices are wound counterclockwise.
    def arch(a,r):
        return r*cos(a),3.25+r*sin(a)
    for side in (-1,1):
        box(-112,side*3.4,1.4,224,.94,3.8,b.soot)
        for i in range(7):
            box(.15,side*3.25,3.25-(i+.5)*.52,.92,.76,.505,rng.choice(stone[2:]))
    for i in range(29):
        a,c = pi*i/29,pi*(i+1)/29
        solid(-224,0,[arch(a,2.93),arch(a,3.94),arch(c,3.94),arch(c,2.93)],b.soot)
        a,c = a+.002,c-.002
        r = 3.84 if i==14 else 3.63
        solid(-.27,.74 if i==14 else rng.uniform(.58,.65),
              [arch(a,2.87),arch(a,r),arch(c,r),arch(c,2.87)],rng.choice(stone[2:]))
    finish('Sooted bore and keyed arch',.016)

    for side in (-1,1):
        box(-1.9,side*5.36,3.93,4.5,3.48,8.44,b.dark)
        for j in range(16):
            y = 3.64
            while y<7.07:
                end = min(7.08,y+rng.uniform(.66,1.41))
                if end>6.85:
                    end=7.08
                box(.34,side*(y+end)/2,j*.52-.032,.22+rng.uniform(0,.075),end-y-.015,.502,rng.choice(stone))
                y = end
        for j in range(12):
            box(.55,side*6.72,j*.57,.76-.021*j,.92,.552,rng.choice(stone))
        box(.58,side*6.72,6.62,.94,1.1,.27,stone[3])
        for j in range(14):
            y1,y2 = sorted((side*j*.26,side*(j+1)*.26))
            def top(y):
                return 3.25+sqrt(max(0,3.63**2-y*y))
            solid(-4,.36,[(y1,top(y1)),(y2,top(y2)),(y2,8.04),(y1,8.04)],b.dark)
    for j in range(2):
        for i in range(7):
            box(.39,(i-3)*1.04,7.28+.51*j,.16,1.025,.49,rng.choice(stone))
    for i in range(15):
        box(.16,(i-7)*.98,8.17,1.12,.966,.27,stone[3])
    box(.58,0,7.59,.25,2.06,.68,board)
    label('1 9 0 8',.717,0,7.59,.43,cream,pi/2)
    finish('Granite headwall and buttresses',.019)

    # Irregular rock cap closes the daylight above the lining.
    for i in range(113):
        x = -2*i-1.62
        h = 11+min(8,-x*.22)+2.8*b.fb(x*.08,.2)
        box(x,0,(h+7)/2,2.12,17,h-7,b.rock)
        for side in (-1,1):
            box(x,side*6.5,4,2.12,5.3,9,b.rock)
        if i%2==0 or i<10:
            for j in range(-4,5):
                y = j*2.3+rng.uniform(-.6,.6)
                z = h+rng.uniform(-1,3)
                rod((x,y,7.45),(x-1.8,y+.5,z),rng.uniform(1.6,3),b.rock,7,1.22)
                if rng.random()<.45:
                    b.plant(*line.point(origin+x-1.8,y+.5,z),rng.uniform(4,10))
    finish('Rock above the vault',0)
    for side in (-1,1):
        lamp = bpy.data.lights.new('Oil headlight','SPOT')
        lamp.energy, lamp.color = 1250,(1,.64,.32)
        lamp.spot_size, lamp.spot_blend = .71,.72
        lamp.shadow_soft_size = .115
        beam = b.obj('Rail beam',lamp)
        beam.parent = b.vehicles[0]
        beam.location = (5.69,side*1.06,2.047)
        beam.rotation_euler = Vector((1,-side*.035,-.16)).to_track_quat('-Z','Y').to_euler()

    origin = line.PLATFORM
    b.group('08 | Skardli halt')
    paint = [mat('Falun siding',(.29+i*.028,.034+i*.004,.017),6) for i in range(4)]
    roof = mat('Blue slate',(.052,.073,.088),6,.18)
    glow = [mat('Lamplit rooms',(1,.42,.13),0,0,v) for v in (.48,1.12,2.3)]
    # The platform edge follows the tangent. Its top is 48 cm above rail.
    box(0,6.4,.065,39,8.6,.8,b.dark)
    for i in range(39):
        box(i-19,2.17,.02,.988,.4,.68,rng.choice(stone))
        box(i-19,2.22,.419,.99,.55,.122,stone[4])
    for i in range(195):
        box((i-97)*.2,5.85,.433,.194,6.69,.093,b.wood)
    for side in (-1,1):
        for j in range(4):
            box(side*(19.66+j*.32),4.1,.335-j*.17,.32,3,.21,b.wood)
    finish('Granite platform and oak decking',.006)

    box(0,11,2.66,14,6,4.47,paint[0])
    for i in range(80):
        x = (i-39.5)*.175
        box(x,7.955,2.68,.171,.1,4.4,rng.choice(paint))
        box(x+.084,7.892,2.68,.03,.05,4.4,paint[2])
    for side in (-1,1):
        for i in range(34):
            y = 8.025+i*.18
            h = 4.38+2.33*(1-abs(y-11)/3)
            box(7.03*side,y,.48+h/2,.12,.176,h,rng.choice(paint))
        for y in (7.91,14.05):
            box(7*side,y,2.72,.22,.24,4.49,cream)
        box(side*7.11,11,4.71,.15,6.32,.17,cream)
    for z in (.65,4.69):
        box(0,7.85,z,14.22,.19,.2,cream)
    for side in (-1,1):
        def pitch(t,dz):
            return 11+side*t,7.33-.79*t+dz
        def plank(t,u,dz,h):
            p = [pitch(t,dz),pitch(u,dz),pitch(u,dz+h),pitch(t,dz+h)]
            return p if side>0 else p[::-1]
        solid(-7.66,7.66,plank(0,3.68,0,.14),roof)
        for i in range(16):
            solid(-7.67,7.67,plank(i*.23,(i+1)*.23,.14,.026),roof)
        for x in (-7.7,7.7):
            solid(x-.08,x+.08,plank(0,3.79,-.065,.22),cream)
        rod((-7.7,11+side*3.7,4.46),(7.7,11+side*3.7,4.46),.081,b.iron)
    box(-4,10.36,7.22,.79,.78,2.26,b.rust)
    box(-4,10.36,8.34,1,1,.17,b.dark)
    finish('Station house | timber and slate',.008)

    for i,x in enumerate((-5.55,-3.58,-1.59,1.59,3.58,5.55,0)):
        door = x==0
        if door:
            box(x,7.78,1.8,1.39,.16,2.65,b.velvet)
            box(.44,7.6,1.47,.12,.13,.06,b.brass)
        z,h = (2.31,1.23) if door else (2.11,1.79)
        box(x,7.67,z,1.15,.08,h,glow[(i*2)%3])
        for dx in (-.61,0,.61):
            box(x+dx,7.59,z,.111 if dx else .047,.12,h+.12,cream)
        for k in range(4):
            box(x,7.58,z+h*(k/3-.5),1.33,.14,.104 if k in (0,3) else .038,cream)
        if door:
            for dx in (-.655,.655):
                box(x+dx,7.59,1.11,.103,.12,1.28,cream)
            for dx in (-.28,.28):
                box(x+dx,7.68,1.02,.44,.065,.71,b.wood)
        else:
            box(x,7.54,z-h/2-.08,1.48,.31,.09,cream)
            box(x,7.615,z+h*.38,1.12,.034,.15+.13*(i%3),b.linen)
    for x in (-6.85,-2.56,2.56,6.85):
        box(x,5.29,2,.14,.14,3.12,cream)
        for side in (-1,1):
            rod((x,5.29,2.62),(x+side*.72,5.29,3.45),.079,cream,4)
        rod((x,5.29,2.47),(x,7.84,3.91),.08,b.wood,6)
    solid(-7.26,7.26,[(4.92,3.49),(7.89,4.06),(7.89,4.21),(4.92,3.64)],roof)
    box(0,4.92,3.5,14.6,.14,.18,cream)
    box(0,4.81,3.69,3.95,.18,.87,cream)
    box(0,4.699,3.69,3.84,.06,.77,board)
    label('S K A R D L I',0,4.65,3.69,.49,cream)
    for x in (-4.32,0,4.32):
        rod((x,5.85,3.71),(x,5.85,3.26),.026,b.iron)
        rod((x,5.85,3.19),(x,5.85,3.39),.28,b.iron,24,.07)
        rod((x,5.85,2.99),(x,5.85,3.19),.102,b.light,16)
        lantern(x,5.85,2.96,155)
    finish('Ticket office | lights, glazing and canopy',.008)

    for x in (-9.7,9.7):
        for k in range(4):
            box(x,5.58+k*.129,.96,2.65,.119,.068,b.wood)
            box(x,6.08,1.1+k*.125,2.65,.058,.111,b.wood)
        for dx in (-1,1):
            box(x+dx,5.83,.72,.1,.53,.48,b.iron)
            box(x+dx,6.14,1.2,.07,.07,.71,b.iron)
    for x in (-16,-8,8,16):
        rod((x,3.84,.46),(x,3.84,3.59),.093,b.iron,12,.049)
        rod((x,3.84,3.59),(x,3.84,4.06),.143,b.light,8,.192)
        rod((x,3.84,4.06),(x,3.84,4.31),.28,b.iron,8,.022)
        lantern(x,3.84,3.78,119)
    for i in range(39):
        x = i-19
        if abs(x)>7:
            box(x,7.85,1.05,.1,.1,1.17,cream)
            for z in (.83,1.4):
                box(x,7.85,z,1,.07,.085,cream)
    # Two worn leather cases with brass catches beside the near bench.
    for x,y,z,w,h in ((11.68,5.48,.71,1,.46),(11.56,5.48,1.09,.71,.30)):
        box(x,y,z,w,.42,h,b.wood)
        for sign in (-1,1):
            box(x+sign*.32*w,y,z,.044,.438,h+.012,b.rust)
            box(x+sign*.32*w,y-.227,z+.035,.066,.022,.067,b.brass)
            rod((x+sign*.1,y,z+h/2),(x+sign*.1,y,z+h/2+.052),.014,b.brass)
        rod((x-.1,y,z+h/2+.052),(x+.1,y,z+h/2+.052),.017,b.iron)
    finish('Waiting benches, lamps and fence',.009)
