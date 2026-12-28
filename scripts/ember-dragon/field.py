"""Millimetre signed-distance sculpting and a surface-nets mesh extractor."""
import numpy as np

step = .32
origin = np.array([-65., -55., -3.])
field = np.full((410, 350, 380), 99., np.float32)

def region(lo, hi, blend):
    margin = blend + 1.2
    a = np.floor((np.array(lo)-origin-margin)/step).astype(int)
    b = np.ceil((np.array(hi)-origin+margin)/step).astype(int)
    assert min(a)>=0 and np.all(b<=field.shape), (a,b)
    box = tuple(slice(i,j) for i,j in zip(a,b))
    return field[box], np.ix_(*(np.arange(i,j,dtype='f')*step+p for i,j,p in zip(a,b,origin.tolist())))

def fuse(grid,d,k,cut=False):
    sign = -1 if cut else 1
    a = sign*grid
    grid[:] = sign*(np.minimum(a,d)-np.maximum(k-np.abs(a-d),0)**2/(4*k))

def oval(pos,r,k=1,cut=False,tilt=0):
    x,y,z=pos
    a,b,c=r
    m=max(a,c) if tilt else a
    n=m if tilt else c
    g,(X,Y,Z)=region((x-m,y-b,z-n),(x+m,y+b,z+n),k)
    u,v,w=X-x,Y-y,Z-z
    if tilt:
        co,si=np.cos(tilt),np.sin(tilt)
        u,w=u*co+w*si,w*co-u*si
    fuse(g,(np.sqrt((u/a)**2+(v/b)**2+(w/c)**2)-1)*min(r),k,cut)

def stroke(points,k=.65,cut=False):
    for A,B in zip(points,points[1:]):
        a,b=np.array(A[:3]),np.array(B[:3])
        ra,rb=A[3],B[3]
        g,xyz=region(np.minimum(a-ra,b-rb),np.maximum(a+ra,b+rb),k)
        p=[v-u for v,u in zip(xyz,a.tolist())]
        vec=b-a
        t=np.clip(sum(v*d for v,d in zip(p,vec.tolist()))/float(vec@vec),0,1)
        d=np.sqrt(sum((v-t*w)**2 for v,w in zip(p,vec.tolist())))-ra-t*(rb-ra)
        fuse(g,d,k,cut)

def wing(side,outline):
    # Rounded membrane with a swept-back, slightly cupped span.
    g,(X,Y,Z)=region((min(9*side,56*side),6,19),(max(9*side,56*side),35,83),2)
    X=X*side
    inside=False
    dist=1e5
    for (x,z),(a,b) in zip(outline,outline[1:]+outline[:1]):
        u,v=a-x,b-z
        t=np.clip(((X-x)*u+(Z-z)*v)/(u*u+v*v),0,1)
        dist=np.minimum(dist,(X-x-u*t)**2+(Z-z-v*t)**2)
        if v:
            inside=inside^(((Z>z)!=(Z>b)) & (X<x+u*(Z-z)/v))
    d=np.where(inside,-1,1)*np.sqrt(dist)
    depth=abs(Y-(11+.34*X))-.65
    sdf=np.hypot(np.maximum(d,0),np.maximum(depth,0))+np.minimum(np.maximum(d,depth),0)
    fuse(g,sdf-1.45,1.3)

def pedestal():
    g,(x,y,z)=region((-48,-48,-1),(48,48,7),1.5)
    r=np.hypot(x,y)
    # Three turned bands and a shallow bevel around the bed.
    profile=np.interp(z.ravel(),[0,.9,2,2.8,3.5,4.3,5.3,6],[46,47,47,45.8,45.8,46.6,46.6,45.6]).reshape(z.shape)
    fuse(g,np.maximum(r-profile,z-6),1.4)
    np.maximum(g,-z,out=g)

def mesh():
    # Each cell straddling zero contributes one vertex. Each crossing
    # grid edge connects the four cells around it in outward winding.
    inside=field<0
    strides=np.array(field.strides)//field.itemsize
    faces=[]; samples=[]
    for i in range(3):
        idx=np.nonzero(np.diff(inside,axis=i))
        start=np.ravel_multi_index(idx,field.shape)
        a=field.ravel()[start]
        b=field.ravel()[start+strides[i]]
        p=np.array(idx).T.astype('f')
        p[:,i]+=a/(a-b)
        j,l=strides[(i+1)%3],strides[(i+2)%3]
        q=start[:,None]+[0,-j,-j-l,-l]
        q[a>=0]=q[a>=0,::-1]
        faces.append(q)
        samples.append(p)
    cells,inv=np.unique(np.concatenate(faces).ravel(),return_inverse=True)
    count=np.bincount(inv)
    pos=np.concatenate(samples)
    vertices=np.column_stack([np.bincount(inv,weights=np.repeat(x,4))/count for x in pos.T])
    vertices=vertices*step+origin
    vertices[vertices[:,2]<.001,2]=0
    return vertices,inv.reshape(-1,4)

