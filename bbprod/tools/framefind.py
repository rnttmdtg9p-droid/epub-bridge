import sys
from PIL import Image, ImageOps
import numpy as np
f,x0,y0,x1,y1=sys.argv[1],*map(int,sys.argv[2:6])
a=np.array(ImageOps.autocontrast(Image.open(f).convert('L'),cutoff=1)).astype(float)
def best(lo,hi,axis,span):
    r=[]
    for v in range(max(lo,0),hi):
        line=a[span[0]:span[1],v] if axis=='x' else a[v,span[0]:span[1]]
        r.append(((line<90).mean(),v))
    return max(r)
m=60
L=best(x0-m,x0+m,'x',(y0+100,y1-100)); R=best(x1-m,x1+m,'x',(y0+100,y1-100))
T=best(y0-m,y0+m,'y',(x0+100,x1-100)); B=best(y1-m,y1+m,'y',(x0+100,x1-100))
print(L,R,T,B)
