"""crop a scanned plate page to the drawing, dropping caption lines: python3 platecrop.py IN OUT [thr]"""
import sys
from PIL import Image
import numpy as np
im=Image.open(sys.argv[1]).convert('L'); a=np.asarray(im).astype(float)
thr=float(sys.argv[3]) if len(sys.argv)>3 else float(np.median(a))-45
H,W=a.shape; m=a<thr
# ignore outer 2% (scan edges)
mx,my=int(W*.03),int(H*.02); m[:my]=0; m[-my:]=0; m[:,:mx]=0; m[:,-mx:]=0
rows=m.mean(1)>0.004
# blocks of rows with gaps <= 25
blocks=[];s=None;gap=0
for y,r in enumerate(rows):
    if r:
        if s is None: s=y
        e=y; gap=0
    elif s is not None:
        gap+=1
        if gap>25: blocks.append((s,e)); s=None
if s is not None: blocks.append((s,e))
y0,y1=max(blocks,key=lambda b:b[1]-b[0])
cols=m[y0:y1+1].mean(0)>0.004
xs=np.where(cols)[0]; x0,x1=xs[0],xs[-1]
p=8; box=(max(0,x0-p),max(0,y0-p),min(W,x1+p),min(H,y1+p))
im2=Image.open(sys.argv[1]).convert('RGB').crop(box); im2.save(sys.argv[2],quality=90)
print(sys.argv[1],box,blocks)
