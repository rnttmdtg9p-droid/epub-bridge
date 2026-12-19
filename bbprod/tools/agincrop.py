# agincrop.py IN OUT : picture on a tinted plate page in a black scan border; span from first to last tall ink run (drops plate number and caption lines)
import sys,numpy as np
from PIL import Image
im=Image.open(sys.argv[1]).convert('L'); W,H=im.size; s=4
a=np.asarray(im.resize((W//s,H//s))).astype(int); h,w=a.shape
pap=a>90
rows=np.where(pap.mean(1)>0.5)[0]; cols=np.where(pap.mean(0)>0.5)[0]
py0,py1,px0,px1=rows[0],rows[-1],cols[0],cols[-1]
m=w//40; py0+=m;py1-=m;px0+=m;px1-=m
sub=a[py0:py1,px0:px1]; paper=np.median(sub)
ink=(paper-sub)>40
r=ink.mean(1)>0.004
out=[];st=None
for i,x in enumerate(list(r)+[False]):
  if x and st is None: st=i
  if not x and st is not None: out.append([st,i]); st=None
mg=[]
for q in out:
  if mg and q[0]-mg[-1][1]<2: mg[-1][1]=q[1]
  else: mg.append(q)
HH=sub.shape[0]
tall=[q for q in mg if q[1]-q[0]>0.08*HH]
y0=tall[0][0]; y1=tall[-1][1]
c=ink[y0:y1].mean(0)>0.02; xs=np.where(c)[0]; x0,x1=xs[0],xs[-1]
box=((px0+x0)*s-10,(py0+y0)*s-10,(px0+x1)*s+10,(py0+y1)*s+10)
Image.open(sys.argv[1]).convert('RGB').crop(box).save(sys.argv[2],quality=90); print(sys.argv[1],box,len(tall))
