"""Measure the saved mesh in phone coordinates, including the insertion sweep."""
import bpy,numpy as np
s=bpy.context.scene
o=s.objects["Drake | print only"]
v=np.empty(len(o.data.vertices)*3,'f')
o.data.vertices.foreach_get("co",v)
v=v.reshape(-1,3)
x,y,z=v.T
a=np.deg2rad(65)
c,h=np.cos(a),np.sin(a)
t=(y+16)*c+(z-46)*h
n=-(y+16)*h+(z-46)*c
def check(label,depth):
    i=depth.argmax()
    print(label,round(float(depth[i]),3),v[i],t[i],n[i],flush=True)
    return depth[i]
results=[
check('phone swept',np.minimum.reduce([42-abs(x),t,n,13-n])),
check('camera swept',np.minimum.reduce([42-abs(x),t-108,n+2,13-n])),
check('screen',np.minimum.reduce([37-abs(x),t-5,n-13])),
check('plug',np.minimum.reduce([6.5-abs(x),t+22,-t,3.5-abs(n-6.5)]))]
for label,mask in [('back',(t>10)&(t<95)&(abs(x)<41)&(n<4)),('front',(t>1)&(t<5)&(abs(x)<40)&(n>10)),('side',(t>1)&(t<18)&(n>1)&(n<11))]:
    print(label,'mm',n[mask].max() if label=='back' else n[mask].min() if label=='front' else abs(x[mask]).min())
cord=s.objects['Charging cable'].data.splines[0].points
from mathutils.bvhtree import BVHTree
from mathutils import Vector
tree=BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get())
points=[Vector(p.co[:3]) for p in cord]
samples=[p.lerp(q,float(u)) for p,q in zip(points,points[1:])
         for u in np.linspace(0,1,1+int(np.ceil((q-p).length/.2)))]
clearance=min(tree.find_nearest(p)[3] for p in samples)-2
print('Cable surface clearance',clearance,'desk clearance',min(p.z for p in samples)-2)
assert clearance>.2 and min(p.z for p in samples)>=2
for y0 in np.arange(-8,73,.5):
    hit=tree.ray_cast((0,y0,-1),(0,0,1))[0]
    assert hit is None or hit.z>5.5
# Sample the vertical web through the groove, excluding the open end fillets.
web=[]
for y0 in np.arange(-6,71.01,.25):
    for x0 in np.arange(-3,3.01,.5):
        bottom=tree.ray_cast((x0,y0,-1),(0,0,1))[0]
        top=tree.ray_cast((x0,y0,16),(0,0,-1))[0]
        assert bottom and top
        web.append((top.z-bottom.z,x0,y0))
print('Minimum sampled roof mm, x, y',min(web))
assert min(web)[0]>5
# Quasi-static tipping, even density. Use a rectangle inside the foot hull.
idx=np.empty(len(o.data.loops),'i')
o.data.loops.foreach_get('vertex_index',idx)
A,B,D=v[idx.reshape(-1,3)].astype(float).transpose(1,0,2)
weights=(A*np.cross(B,D)).sum(axis=1)
com=np.average((A+B+D)/4,axis=0,weights=weights)
print('Solid centroid',com)
for mass in (.15,.25):
    phone=.249
    cy=(com[1]*mass+phone*(-16+84*c-6.5*h))/(mass+phone)
    force=(mass+phone)*9.81*(69-cy)/((46+168*h+13*c)*h-(69-(-16+168*c-13*h))*c)
    print('stand kg',mass,'rear tipping N',force)

    # Centre of pressure for a static 1 N push perpendicular to the glass.
    normal=(mass+phone)*9.81+c
    for side in (-1,1):
        px=(mass*9.81*com[0]+side*42*c)/normal
        py=((mass+phone)*9.81*cy+c*(-16+168*c-13*h)+h*(46+168*h+13*c))/normal
        print("Corner",side,"pressure centre",px,py)
        assert -58<px<80 and -43<py<69
assert max(results)<.1


