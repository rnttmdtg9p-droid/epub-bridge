# topnum.py IN OUT : cut the small centred plate number above a picture
import sys,numpy as np
from PIL import Image,ImageFilter
im=Image.open(sys.argv[1]).convert('RGB'); g=np.asarray(im.convert('L').filter(ImageFilter.MedianFilter(3))).astype(int); H,W=g.shape
paper=np.median(g); ink=(paper-g)>40
a,b=int(0.3*W),int(0.75*W); e=int(0.06*W)
last=-1
for y in range(int(H*0.12)):
  inside=ink[y,a:b].mean(); outside=np.concatenate([ink[y,e:a],ink[y,b:W-e]]).mean()
  if inside>0.008 and outside<0.002: last=y
y0=last+6 if last>=0 else 0
im.crop((0,y0,W,H)).save(sys.argv[2],quality=90); print(sys.argv[1],y0,H)
