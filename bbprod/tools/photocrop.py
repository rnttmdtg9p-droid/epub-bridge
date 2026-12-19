# photocrop.py IN OUT [thr=35] [frac=0.30] -- halftone photo on a page with a small caption:
# rows/cols whose non-paper fraction > frac, merged across gaps < 4% of the page, largest block wins.
import sys,numpy as np
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB'); a=np.asarray(im).astype(int); H,W=a.shape[:2]
thr=int(sys.argv[3]) if len(sys.argv)>3 else 35; fr=float(sys.argv[4]) if len(sys.argv)>4 else 0.30
paper=np.median(np.concatenate([a[:30].reshape(-1,3),a[-30:].reshape(-1,3),a[:,:30].reshape(-1,3),a[:,-30:].reshape(-1,3)]),axis=0)
ink=(np.abs(a-paper).sum(2)>thr)
def block(v,gap):
    on=v>fr; runs=[];s=None
    for i,x in enumerate(list(on)+[False]):
        if x and s is None: s=i
        if not x and s is not None: runs.append([s,i]); s=None
    m=[]
    for r in runs:
        if m and r[0]-m[-1][1]<gap: m[-1][1]=r[1]
        else: m.append(r)
    return max(m,key=lambda r:r[1]-r[0])
c0,c1=block(ink[int(H*.08):int(H*.92)].mean(0),int(W*.04))
r0,r1=block(ink[:,c0:c1].mean(1),int(H*.03))
c0,c1=block(ink[r0:r1].mean(0),int(W*.04))
p=4; box=(c0+p,r0+p,c1-p,r1-p)
im.crop(box).save(sys.argv[2],quality=92); print(sys.argv[1],box,(box[2]-box[0],box[3]-box[1]))
