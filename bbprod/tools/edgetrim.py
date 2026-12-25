# edgetrim.py IN OUT : cut a small isolated text strip at top (plate number) and caption lines at bottom of a crop
import sys,numpy as np
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB'); g=np.asarray(im.convert('L')).astype(int); H,W=g.shape
paper=np.median(g); r=((paper-g)>50).mean(1)>0.006
runs=[];st=None
for i,x in enumerate(list(r)+[False]):
  if x and st is None: st=i
  if not x and st is not None: runs.append([st,i]); st=None
mg=[]
for q in runs:
  if mg and q[0]-mg[-1][1]<6: mg[-1][1]=q[1]
  else: mg.append(q)
y0,y1=0,H
ink2=(paper-g)>50
while len(mg)>1:
  a,b=mg[0]; cs=np.where(ink2[a:b].mean(0)>0.02)[0]
  if b-a<0.045*H and len(cs) and cs[-1]-cs[0]<0.2*W and mg[1][0]-b>=3: y0=mg[1][0]-6; mg=mg[1:]
  else: break
while len(mg)>1 and mg[0][1]-mg[0][0]<0.04*H and mg[1][0]-mg[0][1]>=14: y0=mg[1][0]-8; mg=mg[1:]
while len(mg)>1 and mg[-1][1]-mg[-1][0]<0.05*H and mg[-1][0]-mg[-2][1]>=10 and mg[-1][0]>0.6*H: y1=mg[-2][1]+8; mg=mg[:-1]
im.crop((0,y0,W,y1)).save(sys.argv[2],quality=90); print(sys.argv[1],y0,y1,H)
