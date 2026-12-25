"""crop an engraved plate on a scanned page to its ruled frame: python3 framecrop.py IN OUT [maxw]
frame rules = rows/cols whose longest contiguous dark run >= 30% of page extent, away from the scan edges."""
import sys
from PIL import Image
import numpy as np
im=Image.open(sys.argv[1]).convert('RGB'); g=np.asarray(im.convert('L')).astype(float)
H,W=g.shape
def longest(b):
    # longest run of True per row of 2D bool array
    b=b.astype(np.int8); best=np.zeros(b.shape[0],int); cur=np.zeros(b.shape[0],int)
    for j in range(b.shape[1]):
        cur=(cur+1)*b[:,j]; best=np.maximum(best,cur)
    return best
mx,my=int(W*.07),int(H*.05)
sub=g[my:H-my,mx:W-mx]; thr=np.median(sub)-55; m=sub<thr
# allow tiny gaps: dilate horizontally/vertically by 2
mh=m|np.roll(m,1,1)|np.roll(m,-1,1)|np.roll(m,2,1)
mv=m|np.roll(m,1,0)|np.roll(m,-1,0)|np.roll(m,2,0)
rl=longest(mh); cl=longest(mv.T)
R=np.where(rl>=0.30*W)[0]
assert len(R),'no frame'
def span(y):
    r=mh[y]; best=(0,0,0); s=None
    for x,v in enumerate(list(r)+[False]):
        if v and s is None: s=x
        if not v and s is not None:
            if x-s>best[0]: best=(x-s,s,x-1)
            s=None
    return best[1],best[2]
a0,a1=span(R[0]); b0,b1=span(R[-1])
y0,y1=R[0]+my,R[-1]+my; x0,x1=min(a0,b0)+mx,max(a1,b1)+mx
ok=(y1-y0)>H*.3 and (x1-x0)>W*.3
out=im.crop((x0,y0,x1+1,y1+1))
mw=int(sys.argv[3]) if len(sys.argv)>3 else 0
if mw and out.width>mw: out=out.resize((mw,round(out.height*mw/out.width)),Image.LANCZOS)
out.save(sys.argv[2],quality=int(sys.argv[4]) if len(sys.argv)>4 else 84,optimize=True)
print(sys.argv[1],W,H,(x0,y0,x1,y1),out.size,'OK' if ok else 'SUSPECT')
