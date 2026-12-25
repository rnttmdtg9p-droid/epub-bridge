# edgecrop.py IN OUT [pad]: crop to the strongest straight horizontal/vertical edges (plate or ruled frame)
import sys,numpy as np
from PIL import Image,ImageFilter
im=Image.open(sys.argv[1]).convert('RGB'); pad=int(sys.argv[3]) if len(sys.argv)>3 else 6
g=np.asarray(im.convert('L').filter(ImageFilter.GaussianBlur(2))).astype(float); H,W=g.shape
def peaks(prof,n,lo,hi):
    prof=prof.copy(); prof[:lo]=0; prof[hi:]=0
    a=int(np.argmax(prof[:n//2])); b=n//2+int(np.argmax(prof[n//2:])); return a,b
dy=np.abs(np.diff(g,axis=0)); dx=np.abs(np.diff(g,axis=1))
# row edge strength: longest-ish coverage: fraction of columns with gradient > 6
ry=(dy>5).mean(1); cx=(dx>5).mean(0)
m=int(min(H,W)*.03)
r0,r1=peaks(ry,len(ry),m,len(ry)-m); c0,c1=peaks(cx,len(cx),m,len(cx)-m)
# refine: recompute with band limits
ry2=(dy[:,c0:c1]>5).mean(1); r0,r1=peaks(ry2,len(ry2),m,len(ry2)-m)
cx2=(dx[r0:r1]>5).mean(0); c0,c1=peaks(cx2,len(cx2),m,len(cx2)-m)
im.crop((c0+pad,r0+pad,c1-pad,r1-pad)).save(sys.argv[2],quality=92); print(sys.argv[1],(c0,r0,c1,r1),W,H, round(ry2[r0],2),round(ry2[r1],2),round(cx2[c0],2),round(cx2[c1],2))
