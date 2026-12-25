"""crop the largest dense dark block (an engraving) from a scanned page, output grayscale.
usage: python3 blockcrop.py IN OUT [maxw] [q]"""
import sys
from PIL import Image
import numpy as np
im=Image.open(sys.argv[1]).convert('L'); g=np.asarray(im).astype(float)
H,W=g.shape; d=g<150
def run(prof,th,gap):
    on=prof>th; best=(0,0); s=None; last=None
    for i,v in enumerate(on):
        if v:
            if s is None or (last is not None and i-last>gap): s=i
            last=i
            if last-s>best[1]-best[0]: best=(s,last)
    return best
y0,y1=run(d.mean(1),0.12,6)
rp=(g<215).mean(1)
k=y0
while k>0 and (rp[k-1]>0.03 or any(rp[max(0,k-12):k-1]>0.03)): k-=1
y0=k
k=y1
while k<H-1 and (rp[k+1]>0.03 or any(rp[k+2:k+12]>0.03)): k+=1
y1=k
x0,x1=run(d[y0:y1+1].mean(0),0.12,6)
cp=(g[y0:y1+1]<215).mean(0)
while x0>0 and cp[x0-1]>0.05: x0-=1
while x1<W-1 and cp[x1+1]>0.05: x1+=1
pad=4
box=(max(0,x0-pad),max(0,y0-pad),min(W,x1+pad+1),min(H,y1+pad+1))
out=im.crop(box)
mw=int(sys.argv[3]) if len(sys.argv)>3 else 1100
if out.width>mw: out=out.resize((mw,round(out.height*mw/out.width)),Image.LANCZOS)
out.save(sys.argv[2],quality=int(sys.argv[4]) if len(sys.argv)>4 else 88)
print(sys.argv[1],box,out.size)
