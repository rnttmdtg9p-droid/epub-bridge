"""txtcrop.py IN OUT: no-OCR crop: remove text-line blobs (short wide components), keep largest picture region, levels."""
import sys,numpy as np,cv2
from PIL import Image
a=np.asarray(Image.open(sys.argv[1]).convert('L')).astype(np.float32)
H,W=a.shape; paper=np.percentile(a,90); ink=((paper-a)>70).astype(np.uint8)
ink[:,:40]=0; ink[:,-40:]=0; ink[:40]=0; ink[-40:]=0
d=cv2.dilate(ink,np.ones((5,35),np.uint8))
n,lab,st,_=cv2.connectedComponentsWithStats(d)
txt=np.zeros_like(ink,bool)
for k in range(1,n):
    x,y,w,h,ar=st[k]
    if h<95 and (w>45 or h<60): txt[lab==k]=True
b=a.copy(); b[txt]=paper
ink2=ink.copy(); ink2[txt]=0
d2=cv2.dilate(ink2,np.ones((41,41),np.uint8))
n,lab,st,_=cv2.connectedComponentsWithStats(d2)
k=1+np.argmax(st[1:,4]); x,y,w,h=st[k,:4]
b[lab!=k]=paper
c=b[y:y+h,x:x+w]; lo,hi=np.percentile(c,0.5),np.percentile(c,96)
c=np.clip((c-lo)/(hi-lo)*255,0,255)
Image.fromarray(c.astype('uint8')).save(sys.argv[2]); print(sys.argv[1][-8:],(x,y,w,h))
