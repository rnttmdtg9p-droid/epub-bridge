# blobcrop.py IN OUT [rot]: crop the illustration (largest non-text blob) from a page that may also carry text lines and a caption.
import sys,cv2,numpy as np
from PIL import Image
im=Image.open(sys.argv[1]).convert('L'); g=np.asarray(im)
H,W=g.shape
m=(g<150).astype(np.uint8)
# remove page-edge noise
m[:int(H*0.015)]=0; m[-int(H*0.015):]=0; m[:,:int(W*0.015)]=0; m[:,-int(W*0.015):]=0
k=cv2.getStructuringElement(cv2.MORPH_RECT,(9,9))
c=cv2.morphologyEx(m,cv2.MORPH_CLOSE,k)
n,lab,st,_=cv2.connectedComponentsWithStats(c,8)
# text-line height estimate: median height of wide short components
best=None
for i in range(1,n):
    x,y,w,h,a=st[i]
    if h<H*0.06 or w<W*0.12: continue
    score=a
    if best is None or score>best[0]: best=(score,x,y,w,h)
_,x,y,w,h=best
# grow to include nearby big blobs (fragmented engravings)
x0,y0,x1,y1=x,y,x+w,y+h
changed=True
while changed:
    changed=False
    for i in range(1,n):
        bx,by,bw,bh,a=st[i]
        if bh<H*0.04: continue
        if bx<x1+12 and bx+bw>x0-12 and by<y1+12 and by+bh>y0-12:
            nx0,ny0,nx1,ny1=min(x0,bx),min(y0,by),max(x1,bx+bw),max(y1,by+bh)
            if (nx0,ny0,nx1,ny1)!=(x0,y0,x1,y1): x0,y0,x1,y1=nx0,ny0,nx1,ny1; changed=True
p=6
out=Image.open(sys.argv[1]).convert('L').crop((max(0,x0-p),max(0,y0-p),min(W,x1+p),min(H,y1+p)))
if len(sys.argv)>3: out=out.rotate(int(sys.argv[3]),expand=True)
out.save(sys.argv[2],quality=92); print(sys.argv[1],(x0,y0,x1,y1),out.size)
