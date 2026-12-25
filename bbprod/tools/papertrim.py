# papertrim.py IN OUT : remove a plain paper margin around a generated picture
import sys,numpy as np
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB'); a=np.asarray(im).astype(int); H,W,_=a.shape
c=np.median(np.concatenate([a[:6,:6].reshape(-1,3),a[-6:,-6:].reshape(-1,3)]),0)
d=np.abs(a-c).sum(2)>45
rows=d.mean(1); cols=d.mean(0)
def edge(v,n):
    for i in range(int(n*0.12)):
        if v[i]>0.5: return i
    return 0
t=edge(rows,H); b=H-edge(rows[::-1],H); l=edge(cols,W); r=W-edge(cols[::-1],W)
pad=6 if (t or l) else 0
box=(l+pad if l else 0,t+pad if t else 0,r-pad if r<W else W,b-pad if b<H else H)
im.crop(box).save(sys.argv[2],quality=89); print(sys.argv[1],(W,H),box)
