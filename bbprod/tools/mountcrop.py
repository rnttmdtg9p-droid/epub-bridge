# crop a picture tipped onto a plain card mount: find the textured rectangle
import sys
from PIL import Image, ImageFilter
import numpy as np
inp,out=sys.argv[1],sys.argv[2]
im=Image.open(inp).convert('RGB');W,H=im.size
s=4
g=np.asarray(im.convert('L').resize((W//s,H//s)),dtype=float)
gy=np.abs(np.diff(g,axis=0))[:,:-1];gx=np.abs(np.diff(g,axis=1))[:-1,:]
e=(gx+gy)>12
rows=e.mean(1);cols=e.mean(0)
def ext(a):
    thr=max(0.08,0.35*np.percentile(a,90))
    idx=np.where(a>thr)[0]
    # longest run allowing small gaps
    best=(0,0,0);start=idx[0];prev=idx[0]
    for i in list(idx[1:])+[10**9]:
        if i-prev>6:
            if prev-start>best[0]: best=(prev-start,start,prev)
            start=i
        prev=i
    return best[1],best[2]
y0,y1=ext(rows);x0,x1=ext(cols)
inset=3
box=((x0+inset)*s,(y0+inset)*s,(x1-inset)*s,(y1-inset)*s)
im.crop(box).save(out,quality=92);print(inp,box)
