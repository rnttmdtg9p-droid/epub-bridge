# platecrop2.py IN OUT [thr] -- crop pale/coloured plate: smoothed ink-fraction runs
import sys,numpy as np
from PIL import Image
def uniform_filter1d(v,n): return np.convolve(v,np.ones(n)/n,mode="same")
im=Image.open(sys.argv[1]).convert('RGB'); a=np.asarray(im).astype(int)
thr=int(sys.argv[3]) if len(sys.argv)>3 else 35
H,W=a.shape[:2]
paper=np.median(np.concatenate([a[:40,W//4:3*W//4].reshape(-1,3),a[-40:,W//4:3*W//4].reshape(-1,3)]),axis=0)
ink=(np.abs(a-paper).sum(2)>thr)
def run(v,th):
    v=uniform_filter1d(v.astype(float),25)
    best=(0,0);s=None
    for i,x in enumerate(list(v>th)+[False]):
        if x and s is None: s=i
        if not x and s is not None:
            if i-s>best[1]-best[0]: best=(s,i)
            s=None
    return best
c0,c1=run(ink[int(H*.05):int(H*.95)].mean(0),0.25)
r0,r1=run(ink[:,c0:c1].mean(1),0.4)
c0,c1=run(ink[r0:r1].mean(0),0.4)
pad=14; box=(c0+pad,r0+pad,c1-pad,r1-pad)
im.crop(box).save(sys.argv[2],quality=92); print(sys.argv[1],box)
