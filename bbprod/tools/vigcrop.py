"""find the main picture on a page that also holds text: vigcrop.py IN OUT [x0,y0,x1,y1 fraction hint]"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage
im=Image.open(sys.argv[1]).convert('RGB'); W,H=im.size
g=np.asarray(im.convert('L')).astype(float)
s=np.asarray(im.convert('HSV'))[...,1].astype(float)
m=(g<205)|((s>60)&(g<240))
# exclude dark scan border
m[:, :int(W*.01)]=0; m[:, int(W*.985):]=0; m[:int(H*.01)]=0; m[int(H*.985):]=0
d=ndimage.uniform_filter(m.astype(float),size=41)
core=d>0.42            # text blocks average lower ink density than engraved pictures
core=ndimage.binary_opening(core,iterations=8)
lab,n=ndimage.label(core)
sz=ndimage.sum(core,lab,range(1,n+1)); k=int(np.argmax(sz))+1
ys,xs=np.where(lab==k); x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max()
# grow to the picture's real edge: extend while border rows/cols still carry picture ink density
def grow(x0,x1,y0,y1):
    ch=True
    while ch:
        ch=False
        if y0>0 and m[y0-12:y0,x0:x1].mean()>0.25: y0-=12; ch=True
        if y1<H-1 and m[y1:y1+12,x0:x1].mean()>0.25: y1+=12; ch=True
        if x0>0 and m[y0:y1,x0-12:x0].mean()>0.25: x0-=12; ch=True
        if x1<W-1 and m[y0:y1,x1:x1+12].mean()>0.25: x1+=12; ch=True
    return x0,x1,y0,y1
x0,x1,y0,y1=grow(x0,x1,y0,y1)
out=im.crop((max(0,x0-4),max(0,y0-4),min(W,x1+4),min(H,y1+4)))
if out.width>1400: out=out.resize((1400,round(out.height*1400/out.width)),Image.LANCZOS)
out.save(sys.argv[2],quality=88); print(sys.argv[1],(x0,y0,x1,y1),out.size)
