"""Use one independent motion estimate for both versions of the preview."""
from functools import lru_cache
import cv2 as cv
import numpy as np
from stabilize_preview import ROOT, DEST, STARTS, grid, inside, load, sample


@lru_cache(5)
def pair(f):
    return np.dstack([cv.cvtColor(load(folder/'decoded',f),cv.COLOR_BGR2GRAY)
                      for folder in (ROOT,DEST)]).astype(np.float32)


def aligned(f,g):
    # Estimate flow from the unfiltered video only. Use Farneback here and
    # DIS for production so the test does not reuse the filter's motion maps.
    a,b = (np.ascontiguousarray(pair(k)[:,:,0]) for k in (f,g))
    flow = cv.calcOpticalFlowFarneback(a,b,None,.5,4,19,3,5,1.2,0)
    coords = grid+flow
    return sample(pair(g),coords),inside(coords)


def compare():
    sums = []
    for lo,hi in zip(STARTS,STARTS[1:]):
        totals = np.zeros(5)
        for f in range(lo,hi):
            y = pair(f)
            gradient = cv.magnitude(*[cv.Sobel(y[:,:,0],cv.CV_32F,i,1-i) for i in (0,1)])
            edges = gradient>100
            if edges.any():
                new = cv.magnitude(*[cv.Sobel(y[:,:,1],cv.CV_32F,i,1-i) for i in (0,1)])
                totals[3:] += gradient[edges].sum(),new[edges].sum()
            if f in (lo,hi-1):
                continue
            a,ma = aligned(f,f-1)
            b,mb = aligned(f,f+1)
            # Exclude disocclusions, strong gradients and rapidly moving detail.
            mask = ma & mb & (gradient<42) & (np.abs(a[:,:,0]-b[:,:,0])<12)
            residual = np.abs(y-(a+b)*.5)
            totals[:2] += residual[mask].sum(axis=0,dtype=np.float64)
            totals[2] += mask.sum()
        sums.append(totals)
        report(f'{lo}-{hi-1}',totals)
    report('Overall',np.sum(sums,axis=0))


def report(name,totals):
    old,new,count,edge_a,edge_b = totals
    print(f'{name}: residual {old/count:.3f} -> {new/count:.3f}, '
          f'reduction {100*(1-new/old):.1f}%, edge gradient retained {100*edge_b/edge_a:.1f}%',flush=True)


if __name__=='__main__':
    compare()
