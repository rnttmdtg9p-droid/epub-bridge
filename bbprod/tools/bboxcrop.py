# bboxcrop.py IN OUT [rot] -- crop to ink bounding box (line art, no caption), optional rotation degrees
import sys,numpy as np
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB'); a=np.asarray(im).astype(int); H,W=a.shape[:2]
paper=np.median(a[H//2-50:H//2+50, 20:80].reshape(-1,3),axis=0)
ink=(np.abs(a-paper).sum(2)>90)
m=int(min(H,W)*0.03); ink[:m]=0; ink[-m:]=0; ink[:,:m]=0; ink[:,-m:]=0
def ext(v,n):
    v=np.convolve(v,np.ones(15)/15,mode='same'); idx=np.where(v>n)[0]; return idx[0],idx[-1]
r0,r1=ext(ink.sum(1),W*0.01); c0,c1=ext(ink.sum(0),H*0.01)
p=10; out=im.crop((max(0,c0-p),max(0,r0-p),min(W,c1+p),min(H,r1+p)))
if len(sys.argv)>3: out=out.rotate(float(sys.argv[3]),expand=True)
out.save(sys.argv[2],quality=92); print(sys.argv[1],(c0,r0,c1,r1),out.size)
