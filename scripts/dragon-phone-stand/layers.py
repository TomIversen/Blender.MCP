"""Estimate unsupported regions from binary STL sections. Does not generate G-code."""
from pathlib import Path
import sys
import numpy as np
import bpy
base=Path(bpy.data.filepath).with_suffix('')
pitch=.1
def section(tri,z):
    # Rasterise each triangle's intersection segment by scanline crossings.
    t=tri[(tri[:,:,2].min(axis=1)<z)&(tri[:,:,2].max(axis=1)>=z)]
    u,v=np.roll(t,1,axis=1),t
    mask=(u[:,:,2]<z)!=(v[:,:,2]<z)
    a,b=u[mask],v[mask]
    p=(a[:,:2]+(b[:,:2]-a[:,:2])*((z-a[:,2])/(b[:,2]-a[:,2]))[:,None]).reshape(-1,2,2)
    # Accumulate intersections of horizontal scan lines with line segments.
    p=(p+[75,60])/pitch
    lo=np.ceil(p[:,:,1].min(axis=1)).astype(int)
    n=np.ceil(p[:,:,1].max(axis=1)).astype(int)-lo
    i=np.repeat(np.arange(len(p)),n)
    y=np.repeat(lo-n.cumsum()+n,n)+np.arange(n.sum())
    a,b=p[i,0],p[i,1]
    x=np.ceil(a[:,0]+(b[:,0]-a[:,0])*(y-a[:,1])/(b[:,1]-a[:,1])).astype(int)
    out=np.zeros((1400,1750),np.uint8)
    np.add.at(out,(y,x),1)
    return np.bitwise_xor.accumulate(out&1,axis=1).astype(bool)

# Sample the actual STL, with no generated support geometry.
data=np.fromfile(base.with_suffix('.stl'),dtype='<3f4,(3,3)f4,u2',offset=84)['f1']
zmin=data[:,:,2].min(axis=1)
zmax=data[:,:,2].max(axis=1)
def analyse(first,height):
    events={}
    spans={}
    reach={}
    offsets={}
    # Sample each layer at its midpoint. Offset to avoid exact vertex hits.
    levels=np.r_[first/2,np.arange(first+height/2,zmax.max(),height)]+.00017
    for i,z in enumerate(levels):
        mask=section(data[(zmin<z)&(zmax>=z)],z)
        if i:
            pad=prev.copy()
            for axis in (0,1):
                pad=pad|np.roll(pad,2,axis)|np.roll(pad,-2,axis)|np.roll(pad,1,axis)|np.roll(pad,-1,axis)
            y,x=np.nonzero(mask&~pad)
            X=x*pitch-75
            Y=y*pitch-60
            zones=np.select([abs(X)<5,(X>50)&(Y<-20)&(z>55),X<-45,Y<-26,X>47],['slot','snout','tail','front','dragon'],'other')
            for zone in np.unique(zones):
                # Short gaps can bridge if anchored on both sides. Measure
                # the narrower span along X or Y on the previous section.
                rows,cols=y[zones==zone],x[zones==zone]
                # A short gap along one axis may still be supported from
                # the other direction. Measure nearest material separately.
                dist2=np.full(len(rows),np.inf)
                for dy in range(-15,16):
                    dx=np.arange(-15,16)
                    hits=prev[rows[:,None]+dy,cols[:,None]+dx]
                    dist2=np.minimum(dist2,np.where(hits,dy*dy+dx*dx,np.inf).min(axis=1))
                offsets[str(zone)]=max(offsets.get(str(zone),0),round(float(np.sqrt(dist2.max())*pitch),3))
                best=np.full(len(rows),999)
                nearest=best.copy()
                for dy,dx in [(0,1),(1,0)]:
                    sides=[]
                    for sign in [-1,1]:
                        steps=np.arange(1,41)
                        hits=prev[rows[:,None]+dy*sign*steps,cols[:,None]+dx*sign*steps]
                        sides.append(np.where(hits.any(axis=1),hits.argmax(axis=1)+1,999))
                        nearest=np.minimum(nearest,sides[-1])
                    best=np.minimum(best,sides[0]+sides[1]-1)
                short=best[best<40]
                if short.size:
                    spans[zone]=max(spans.get(zone,0),int(short.max()))
                open_edge=nearest[best>=40]
                if open_edge.size:
                    reach[zone]=max(reach.get(zone,0),int(open_edge.max()))
                a=X[zones==zone]
                b=Y[zones==zone]
                events.setdefault(zone,[]).append([z,len(a)*pitch**2,a.min(),a.max(),b.min(),b.max()])
        prev=mask
    print('first',first,'height',height,'sections',i+1)
    print('Max gap / open edge distance in 0.1 mm pixels',spans,reach)
    print('Max distance to previous section in mm',offsets)
    for k,rows in events.items():
        for r in np.split(np.array(rows),np.where(np.diff(np.array(rows)[:,0])>1.01)[0]+1):
            print(k, np.round([r[0,0],r[-1,0],r[:,1].max(),r[:,2].min(),r[:,3].max(),r[:,4].min(),r[:,5].max()],2).tolist())

if '--uniform' in sys.argv:
    analyse(.20,.20)
else:
    analyse(.14,.25)

