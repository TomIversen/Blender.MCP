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
    p=(p+[102,50])/pitch
    lo=np.ceil(p[:,:,1].min(axis=1)).astype(int)
    n=np.ceil(p[:,:,1].max(axis=1)).astype(int)-lo
    i=np.repeat(np.arange(len(p)),n)
    y=np.repeat(lo-n.cumsum()+n,n)+np.arange(n.sum())
    a,b=p[i,0],p[i,1]
    x=np.ceil(a[:,0]+(b[:,0]-a[:,0])*(y-a[:,1])/(b[:,1]-a[:,1])).astype(int)
    out=np.zeros((840,1710),np.uint8)
    np.add.at(out,(y,x),1)
    return np.bitwise_xor.accumulate(out&1,axis=1).astype(bool)
for tag in ('hall','roof'):
    data=np.fromfile(str(base)+'-'+tag+'.stl',dtype='<3f4,(3,3)f4,u2',offset=84)['f1']
    zmin=data[:,:,2].min(axis=1)
    zmax=data[:,:,2].max(axis=1)
    spans=[]
    for i,z in enumerate(np.arange(.08017,zmax.max(),.16)):
        mask=section(data[(zmin<z)&(zmax>=z)],z)
        if i:
            pad=prev.copy()
            for axis in (0,1):
                pad=pad|np.roll(pad,2,axis)|np.roll(pad,-2,axis)|np.roll(pad,1,axis)|np.roll(pad,-1,axis)
            y,x=np.nonzero(mask&~pad)
            if len(x):
                spans.append((round(len(x)*pitch**2,2),round(float(z),2),round(float(x.min()*pitch-102),1),round(float(x.max()*pitch-102),1),round(float(y.min()*pitch-50),1),round(float(y.max()*pitch-50),1)))
        prev=mask
    print(tag,i+1,'layers. Largest extensions (area, Z, X bounds, Y bounds)',sorted(spans,reverse=True)[:8],flush=True)
