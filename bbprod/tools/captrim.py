# captrim.py IN OUT -- remove a thin engraved caption strip at the bottom (and top) of a plate crop.
import sys,numpy as np
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB'); a=np.asarray(im.convert('L')).astype(int); H,W=a.shape
paper=np.median(np.concatenate([a[:3].ravel(),a[-3:].ravel()]))
ink=(paper-a>45).mean(1)
on=ink>0.01; runs=[];s=None
for i,x in enumerate(list(on)+[False]):
    if x and s is None: s=i
    if not x and s is not None: runs.append([s,i]); s=None
# merge runs separated by <2px
m=[]
for r in runs:
    if m and r[0]-m[-1][1]<2: m[-1][1]=r[1]
    else: m.append(r)
y0,y1=0,H
if len(m)>1 and m[-1][1]-m[-1][0]<0.07*H and m[-1][0]>0.8*H: y1=min(H,m[-2][1]+2); m=m[:-1]
if len(m)>1 and m[0][1]-m[0][0]<0.07*H and m[0][1]<0.2*H: y0=max(0,m[1][0]-2)
im.crop((0,y0,W,y1)).save(sys.argv[2],quality=92); print(sys.argv[1],(y0,y1),H)
