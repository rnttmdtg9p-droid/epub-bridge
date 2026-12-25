# crop a light pen drawing on a plate page: bbox of ink, ignoring page edges
import sys
from PIL import Image, ImageFilter
import numpy as np
inp,out=sys.argv[1],sys.argv[2]; rot=int(sys.argv[3]) if len(sys.argv)>3 else 0
im=Image.open(inp).convert('RGB'); W,H=im.size
g=np.asarray(im.convert('L').filter(ImageFilter.MedianFilter(3)),dtype=float)
m=g<150
mx,my=int(W*0.04),int(H*0.03)
m[:my,:]=False;m[-my:,:]=False;m[:,:mx]=False;m[:,-mx:]=False
rows=m.sum(1);cols=m.sum(0)
def ext(a,thr):
    idx=np.where(a>thr)[0];return idx[0],idx[-1]
y0,y1=ext(rows,max(3,W*0.004));x0,x1=ext(cols,max(3,H*0.004))
pad=int(0.012*W)
box=(max(0,x0-pad),max(0,y0-pad),min(W,x1+pad),min(H,y1+pad))
c=im.crop(box)
if rot: c=c.rotate(rot,expand=True)
c.save(out,quality=90);print(box,c.size)
