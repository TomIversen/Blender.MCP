"""Motion-compensated temporal denoising of the phase 8.6 PNG sequence.

Use the original renders, never the H.264 export. No launch across a camera cut.
Each neighbour is sampled once at the composed motion coordinates.
"""
from pathlib import Path
from functools import lru_cache
import sys
import cv2 as cv
import numpy as np

ROOT = Path(__file__).resolve().parents[2]/'renders'/Path(__file__).parent.name/'phase-8.6'
DEST = ROOT/'stabilized'
STARTS = (1,145,289,481,673,817,961,1081)
cv.setNumThreads(4)
grid = np.dstack(np.meshgrid(np.arange(512),np.arange(288))).astype(np.float32)


def load(folder,f):
    path = folder/f'train-{f:04}.png'
    data = cv.imread(str(path))
    assert data is not None and data.shape==(288,512,3),path
    return data


@lru_cache(14)
def source(f):
    return load(ROOT/'frames',f).astype(np.float32)


@lru_cache(14)
def guide(f):
    y = cv.cvtColor(source(f),cv.COLOR_BGR2GRAY)
    return cv.GaussianBlur(y,(5,5),.95).astype(np.uint8)


@lru_cache(30)
def motion(f,g):
    dis = cv.DISOpticalFlow_create(cv.DISOPTICAL_FLOW_PRESET_MEDIUM)
    dis.setFinestScale(0)
    return dis.calc(guide(f),guide(g),None)


def sample(data,xy):
    return cv.remap(data,xy,None,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)


def inside(xy):
    x,y = cv.split(xy)
    return (x>=0)&(x<=511)&(y>=0)&(y<=287)


def stabilize(f,lo,hi):
    base = source(f)
    # Give the exact central sample priority at railings, spokes and windows.
    wheels = lo==673
    radius = 2 if wheels else 3
    sigma = 11 if wheels else 18
    total = np.full(base.shape[:2],1.35 if wheels else 1.04,np.float32)
    result = base*total[:,:,None]
    for direction in (-1,1):
        coords = grid
        confidence = np.ones_like(total)
        for k in range(1,radius+1):
            g = f+direction*k
            if not lo<=g<hi:
                break
            flow = motion(g-direction,g)
            step = flow if k==1 else sample(flow,coords)
            coords = coords+step
            # Inconsistent reverse motion marks occlusions or a bad match.
            reverse = sample(motion(g,g-direction),coords)
            error = cv.split(step+reverse)
            back = cv.magnitude(*error)
            confidence *= inside(coords)/(1+(back/1.6)**2)
            other = sample(source(g),coords)
            delta = cv.absdiff(other,base)
            peak = np.max(delta,axis=2)
            local = cv.boxFilter(peak,-1,(5,5))
            # Reject colour outliers and hard edges that disagree after warping.
            photo = 1/(1+(peak/(sigma*1.65))**4)
            window = 1/(1+(local/sigma)**4)
            weight = confidence*photo*window*(1-.125*(k-1))
            total += weight
            result += other*weight[:,:,None]
    return np.clip(np.rint(result/total[:,:,None]),0,255).astype(np.uint8)


def render():
    folder = DEST/'frames'
    folder.mkdir(parents=True,exist_ok=True)
    for lo,hi in zip(STARTS,STARTS[1:]):
        for f in range(lo,hi):
            path = folder/f'train-{f:04}.png'
            if path.exists():
                load(folder,f)
                continue
            image = stabilize(f,lo,hi)
            scratch = path.with_suffix('.tmp.png')
            assert cv.imwrite(str(scratch),image,[cv.IMWRITE_PNG_COMPRESSION,2])
            scratch.replace(path)
        print(f'{lo}-{hi-1} complete',flush=True)


if __name__=='__main__':
    render()
