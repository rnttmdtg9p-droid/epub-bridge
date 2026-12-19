# platebox.py IN OUT : crop picture on a plate page (colour or line), then drop bottom caption line
import sys,numpy as np
from PIL import Image,ImageFilter
im=Image.open(sys.argv[1]).convert('RGB'); W,H=im.size
a=np.asarray(im.filter(ImageFilter.MedianFilter(5))).astype(int)
paper=np.median(a[int(H*.45):int(H*.55),int(W*.01):int(W*.03)].reshape(-1,3),0)
m=(np.abs(a-paper).max(2)>55)
mx,my=int(W*.03),int(H*.02); m[:my]=0;m[-my:]=0;m[:,:mx]=0;m[:,-mx:]=0
def ext(v,thr):
  idx=np.where(v>thr)[0]; return idx[0],idx[-1]
rows=m.sum(1); cols=m.sum(0)
y0,y1=ext(rows,W*0.004); x0,x1=ext(cols,H*0.004)
# caption: find last big gap in rows before y1
on=rows>W*0.004; 
runs=[];s=None
for i,x in enumerate(list(on)+[False]):
  if x and s is None: s=i
  if not x and s is not None: runs.append([s,i]); s=None
m2=[]
for r in runs:
  if m2 and r[0]-m2[-1][1]<12: m2[-1][1]=r[1]
  else: m2.append(r)
m2=[r for r in m2 if r[1]-r[0]>3]
if len(m2)>1 and m2[-1][1]-m2[-1][0]<0.04*H and m2[-1][0]>0.75*H: y1=m2[-2][1]
y0=m2[0][0] if m2 else y0
cols=m[y0:y1].sum(0); x0,x1=ext(cols,(y1-y0)*0.004)
p=8; box=(max(0,x0-p),max(0,y0-p),min(W,x1+p),min(H,y1+p))
im.crop(box).save(sys.argv[2],quality=92); print(sys.argv[1],box)
