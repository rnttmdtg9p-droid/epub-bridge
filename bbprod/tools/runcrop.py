"""runcrop.py IN OUT : crop the largest block of ink rows (drawing) on a photographed book page, dropping caption/running lines."""
import sys,numpy as np
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB'); g=np.asarray(im.convert('L')).astype(int); H,W=g.shape
x0,x1=int(W*.15),int(W*.75)
ink=(g[:,x0:x1]<110).mean(1)
def runs(v,thr,gap):
    on=v>thr; R=[];s=None;last=None
    for i,o in enumerate(on):
        if o:
            if s is None: s=i
            last=i
        elif s is not None and i-last>gap: R.append((s,last)); s=None
    if s is not None: R.append((s,last))
    return R
R=runs(ink,0.03,12); R=[r for r in R if r[0]>H*0.03 and r[1]<H*0.97] or R
y0,y1=max(R,key=lambda r:r[1]-r[0])
colink=(g[y0:y1,:]<110).mean(0)
C=runs(colink,0.03,10); C=[c for c in C if c[0]>W*0.01 and c[1]<W*0.99] or C
cx0,cx1=max(C,key=lambda r:r[1]-r[0])
p=6; box=(max(0,cx0-p),max(0,y0-p),min(W,cx1+p),min(H,y1+p))
im.crop(box).save(sys.argv[2],quality=92); print(sys.argv[1],box)
