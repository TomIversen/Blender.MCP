"""Estimate unsupported regions from binary STL sections. Does not generate G-code."""
from pathlib import Path
import numpy as np
import bpy
base=Path(bpy.data.filepath).with_suffix('')
pitch=.12
def section(tri,z):
    # Rasterise each triangle's intersection segment by scanline crossings.
    t=tri[(tri[:,:,2].min(axis=1)<z)&(tri[:,:,2].max(axis=1)>=z)]
    u,v=np.roll(t,1,axis=1),t
    mask=(u[:,:,2]<z)!=(v[:,:,2]<z)
    a,b=u[mask],v[mask]
    p=(a[:,:2]+(b[:,:2]-a[:,:2])*((z-a[:,2])/(b[:,2]-a[:,2]))[:,None]).reshape(-1,2,2)
    # Accumulate intersections of horizontal scan lines with line segments.
    p=(p+[50,55])/pitch
    lo=np.ceil(p[:,:,1].min(axis=1)).astype(int)
    n=np.ceil(p[:,:,1].max(axis=1)).astype(int)-lo
    i=np.repeat(np.arange(len(p)),n)
    y=np.repeat(lo-n.cumsum()+n,n)+np.arange(n.sum())
    a,b=p[i,0],p[i,1]
    x=np.ceil(a[:,0]+(b[:,0]-a[:,0])*(y-a[:,1])/(b[:,1]-a[:,1])).astype(int)
    out=np.zeros((900,840),np.uint8)
    np.add.at(out,(y,x),1)
    return np.bitwise_xor.accumulate(out&1,axis=1).astype(bool)

# Sample the actual STL, with no generated support geometry.
data=np.fromfile(base.with_suffix('.stl'),dtype='<3f4,(3,3)f4,u2',offset=84)['f1']
zmin=data[:,:,2].min(axis=1)
zmax=data[:,:,2].max(axis=1)
spans=[]
height=.16
for i,z in enumerate(np.arange(.08017,zmax.max(),height)):
    mask=section(data[(zmin<z)&(zmax>=z)],z)
    if i:
        pad=prev.copy()
        for axis in (0,1):
            pad=pad|np.roll(pad,2,axis)|np.roll(pad,-2,axis)|np.roll(pad,1,axis)|np.roll(pad,-1,axis)
        y,x=np.nonzero(mask&~pad)
        if len(x):
            spans.append((len(x)*pitch**2,float(z),x.min()*pitch-50,x.max()*pitch-50,y.min()*pitch-55,y.max()*pitch-55))
    prev=mask
print(i+1,'sections. Largest extensions (area, Z, X bounds, Y bounds)')
for row in sorted(spans,reverse=True)[:8]:
    print([round(float(v),3) for v in row])
