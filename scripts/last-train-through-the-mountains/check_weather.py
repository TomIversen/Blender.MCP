"""Check evaluated weather motion after reopening the project."""
import bpy
from math import cos, pi
from mathutils import Vector
import mountain_line as line


def density(ob):
    return next(n for n in ob.active_material.node_tree.nodes if n.type=='MAP_RANGE'
                and n.location.y>0).inputs[4]


class Weather:
    def __init__(self,s):
        self.pulses = [(s.objects['Steam pulse %02d'%i],density(s.objects['Steam pulse %02d'%i]))
                       for i in range(32)]
        self.jets = [(density(o),o.location.y) for o in s.objects if o.name.startswith('Cylinder drain')]
        assert len(self.jets)==2
        self.drops = s.objects['Airborne droplets']
        self.age = self.drops.data.attributes['Launch'].data[0].vector.z
        self.origin = self.drops.data.vertices[0].co.z
        self.mist = s.objects['Mist above the river']
        self.previous = None
        self.position = {}
        self.peak = 0

    def check(self,f):
        visible = 0
        for i,(p,density) in enumerate(self.pulses):
            age = (f-577+3*i)%96
            birth = line.offset(f-age)+8.34
            value = density.default_value
            assert (value>0)==(birth>line.PORTAL and age<95), (f,i,age,value)
            if age==0:
                x,y,z = line.point(birth,.12,4.65)
                assert (p.location-Vector((x,y,z))).length<.0001
            if f>1 and age:
                assert (p.location-self.position[i]).length<.55, (f,p.name)
            self.position[i] = p.location.copy()
            visible += value>0
        if f>296:
            assert visible>0
        for jet,side in self.jets:
            angle = line.offset(f)/.81+(pi/2 if side>0 else 0)
            gate = max(0,min(1,(f-664)/10,(812-f)/10))
            assert abs(jet.default_value-gate*1.35*max(0,cos(angle))**3)<.0001
            self.peak = max(self.peak,jet.default_value)
        if f==1080:
            assert self.peak>1
        if f in (1,289,577,578,600,817,1080):
            graph = bpy.context.evaluated_depsgraph_get()
            v = self.drops.evaluated_get(graph).data.vertices[0]
            t = (self.age+(f-line.HERO)/24)%4
            assert abs(v.co.z-(self.origin-4.905*t*t))<.001,(f,t,v.co.z)
            if self.previous is not None:
                assert (self.previous-self.mist.location).length>.0001
            self.previous = self.mist.location.copy()
            for m in ('Aerated water 00','Churned water behind the spray','Cold valley floor','Backlit spindrift'):
                tree = bpy.data.materials[m].node_tree
                assert all(d.is_valid for d in tree.animation_data.drivers)
                n = next(n for n in tree.nodes if n.type=='VECT_MATH' and n.operation=='ADD')
                v = Vector(n.inputs[1].default_value)
                if m.startswith(('Aerated','Churned')):
                    assert abs(v.z-(577-f)/24)<.0001
                else:
                    assert (v.length>0)==(f!=577)
