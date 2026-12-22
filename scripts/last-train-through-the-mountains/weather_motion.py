"""Time-dependent water and air for the mountain line. Units are metres and seconds."""
from math import cos, exp, sin, pi
import bpy
import mountain_line as line

FPS = 24
PERIOD = 96
INTERVAL = 3


def drift(material, velocity):
    """Advect the noise inside a volume without moving its boundary mask."""
    tree = material.node_tree
    noise = next(n for n in tree.nodes if n.type=='TEX_NOISE')
    add = tree.nodes.new('ShaderNodeVectorMath')
    add.operation = 'ADD'
    add.location = (-1450,370)
    tree.links.new(noise.inputs[0].links[0].from_socket,add.inputs[0])
    tree.links.new(add.outputs[0],noise.inputs[0])
    for i,v in enumerate(velocity):
        if v:
            add.inputs[1].driver_add('default_value',i).driver.expression = f'{-v/FPS}*(frame-577)'


def water_material(m):
    """Surface patterns propagate down the ballistics in flight-time space."""
    tree = m.node_tree
    noise = next(n for n in tree.nodes if n.type=='TEX_NOISE')
    attr = tree.nodes.new('ShaderNodeAttribute')
    attr.attribute_name = 'Flow coordinates'
    attr.location = (-1360,400)
    add = tree.nodes.new('ShaderNodeVectorMath')
    add.operation = 'ADD'
    add.location = (-1110,400)
    tree.links.new(attr.outputs['Vector'],add.inputs[0])
    add.inputs[1].driver_add('default_value',2).driver.expression = '(577-frame)/24'
    tree.links.new(add.outputs[0],noise.inputs[0])


def flow_coordinates(ob, columns, dt, first, material):
    data = ob.data.attributes.new('Flow coordinates','FLOAT_VECTOR','POINT')
    values = []
    for i,v in enumerate(ob.data.vertices):
        t = (i//columns if columns==13 else (i%308)//columns)+first
        values.extend((round(v.co.x,2),0,round(dt*t,4)))
    data.data.foreach_set('vector',values)
    for m in material:
        water_material(m)


def droplets(ob, starts):
    """One launch per quad. Wrap the shared age only below the gorge floor."""
    launch = ob.data.attributes.new('Launch','FLOAT_VECTOR','POINT')
    launch.data.foreach_set('vector',[x for v in starts for _ in range(4) for x in v])
    tree = bpy.data.node_groups.new('Spray | ballistic flight','GeometryNodeTree')
    for direction in ('INPUT','OUTPUT'):
        tree.interface.new_socket(name='Geometry',in_out=direction,socket_type='NodeSocketGeometry')
    link = tree.links.new
    def node(kind,x,y):
        n = tree.nodes.new(kind)
        n.location = (x,y)
        return n
    def math(op,a,b,x,y):
        n = node('ShaderNodeMath',x,y)
        n.operation = op
        link(a,n.inputs[0])
        if isinstance(b,(int,float)):
            n.inputs[1].default_value = b
        else:
            link(b,n.inputs[1])
        return n.outputs[0]

    inputs = node('NodeGroupInput',100,490)
    output = node('NodeGroupOutput',1090,490)
    attr = node('GeometryNodeInputNamedAttribute',-1170,40)
    attr.data_type = 'FLOAT_VECTOR'
    attr.inputs['Name'].default_value = 'Launch'
    parts = node('ShaderNodeSeparateXYZ',-935,50)
    link(attr.outputs['Attribute'],parts.inputs[0])
    vx,vy,age = parts.outputs
    clock = node('GeometryNodeInputSceneTime',-1160,-270)
    time = math('SUBTRACT',clock.outputs['Seconds'],line.HERO/FPS,-933,-300)
    t = math('ADD',age,time,-720,-220)
    t = math('FLOORED_MODULO',t,4,-520,-220)
    dx = math('MULTIPLY',vx,t,-310,240)
    dy = math('MULTIPLY',vy,t,-310,20)
    sq = math('MULTIPLY',t,t,-310,-225)
    x = math('SUBTRACT',dx,math('MULTIPLY',sq,.094,-105,165),110,210)
    drag = math('ADD',math('MULTIPLY',t,.096,-310,-445),1,-110,-430)
    y = math('DIVIDE',dy,drag,110,-20)
    z = math('MULTIPLY',sq,-4.905,110,-240)
    combine = node('ShaderNodeCombineXYZ',360,150)
    for i,value in enumerate((x,y,z)):
        link(value,combine.inputs[i])
    move = node('GeometryNodeSetPosition',795,490)
    link(combine.outputs[0],move.inputs['Offset'])
    link(inputs.outputs[0],move.inputs['Geometry'])
    link(move.outputs[0],output.inputs[0])
    ob.modifiers.new('Gravity and wind','NODES').node_group = tree


def atmosphere(b):
    drift(b.pool,(.004,.002,.003))
    drift(b.spray,(-.021,-.014,-.063))
    for ob in b.s.objects:
        name = ob.name.split('.')[0]
        if name not in ('Frayed margins','River inversion','Spray drifting below arches','Mist above the river'):
            continue
        fast = name in ('Frayed margins','Spray drifting below arches')
        x,y,z = ob.location
        rows = []
        frames = [*range(1,1081,6),1080]
        for f in frames:
            t = (f-line.HERO)/FPS
            wind = .18 if fast else .073
            sway = sin(t*(.91 if fast else .28)+z)-sin(z)
            rows.append((x-wind*t*(.1 if fast else 1)+.35*sway,
                         y+.23*sway,z+(.36 if fast else .17)*sway))
        line.bake(ob,[('location',i) for i in range(3)],rows,frames)


def exhaust(b):
    """Re-use expanding parcels every four seconds, fading before recycling."""
    for i in range(PERIOD//INTERVAL):
        m = b.cloud('Exhaust %02d'%i,(.972,.985,1),6,3.78,5,.185,.06)
        drift(m,(-.036,.014,.08))
        puff = b.puff('Steam pulse %02d'%i,m,(0,0,0),(1,1,1))
        # Fade the old pulse before the next launch.
        strength = next(n for n in m.node_tree.nodes if n.type=='MAP_RANGE'
                        and n.inputs[4].default_value>1).inputs[4]
        rows,ages,frames,holds = [],[],[],set()
        for f in range(1,1081):
            ticks = (f-line.HERO+i*INTERVAL)%PERIOD
            if ticks==PERIOD-1:
                holds.add(f)
            elif f not in (1,1080) and ticks>4 and ticks%6:
                continue
            frames.append(f)
            birth = f-ticks
            u = ticks/PERIOD
            t = ticks/FPS
            phase = birth*.169
            d = line.offset(birth)+8.34
            # One second of slipstream, then a slow headwind.
            trail = 1.38*(1-exp(-5*t))-.51*t
            side = .12+.59*t+.46*u*sin(phase+2*u)
            z = 4.65+5.26*(1-exp(-1.74*t))+u*(.58*sin(phase)+.39*cos(phase+5*u))
            r = (.54+4.62*u**.72)*(1+.105*sin(phase))
            x,y,_ = line.point(d+trail,side,z)
            rows.append((x,y,z,r*(.99+.73*u),r*.92,r*1.1,.38*sin(phase+2*u)))
            density = 7.2*exp(-3.35*u)*min(1,max(0,(.98-u)*8))
            ages.append((density if d>line.PORTAL else 0.,))
        line.bake(m.node_tree,[(strength.path_from_id('default_value'),0)],ages,frames,holds)
        line.bake(puff,[(p,i) for p in ('location','scale') for i in range(3)]+[('rotation_euler',1)],rows,frames,holds)
    # Short puffs from the cylinder drain cocks during the mechanical close-up.
    for side in (-1,1):
        m = b.cloud('Cylinder condensate',(.84,.91,1),1,3.1,4,.145)
        drift(m,(-.39,.12*side,.08))
        jet = b.puff('Cylinder drain',m,(3.81,side*1.43,.64),(1,.43,.38),-.24)
        jet.parent = b.vehicles[0]
        strength = next(n for n in m.node_tree.nodes if n.type=='MAP_RANGE'
                        and n.location.y>0).inputs[4]
        values = []
        for f in range(1,1081):
            angle = line.offset(f)/.81+(pi/2 if side>0 else 0)
            gate = max(0,min(1,(f-664)/10,(812-f)/10))
            values.append((gate*1.35*max(0,cos(angle))**3,))
        line.bake(m.node_tree,[(strength.path_from_id('default_value'),0)],values)
    b.s['effects_phase'] = '8.4'
