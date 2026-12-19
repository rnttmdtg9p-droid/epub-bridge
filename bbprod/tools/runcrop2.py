"""runcrop2.py IN OUT : vignette drawing on a scanned page: largest row-run of ink (full width), then column bbox of ink inside it."""
import sys,numpy as np
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB'); g=np.asarray(im.convert('L')).astype(int); H,W=g.shape
m=int(W*.03); d=(g<140); d[:, :m]=False; d[:, W-m:]=False; d[:int(H*.02)]=False; d[int(H*.98):]=False
rows=d.sum(1)>2
R=[];s=None;last=None
for i,o in enumerate(rows):
    if o:
        if s is None: s=i
        last=i
    elif s is not None and i-last>30: R.append((s,last)); s=None
if s is not None: R.append((s,last))
y0,y1=max(R,key=lambda r:r[1]-r[0])
cols=np.convolve(d[y0:y1].sum(0),np.ones(9)/9,'same')>1.5
xs=np.where(cols)[0]; x0,x1=xs[0],xs[-1]
p=12; box=(max(0,x0-p),max(0,y0-p),min(W,x1+p),min(H,y1+p))
im.crop(box).save(sys.argv[2],quality=92); print(sys.argv[1],box)
