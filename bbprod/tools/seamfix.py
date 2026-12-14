import sys
from PIL import Image
import numpy as np
f=sys.argv[1];lo=int(sys.argv[2]);hi=int(sys.argv[3]);n=int(sys.argv[4]) if len(sys.argv)>4 else 150
a=np.array(Image.open(f).convert('RGB')).astype(float);h,w,_=a.shape
d=np.abs(np.diff(a[:,:,:],axis=0)).sum(2).mean(1)
i=max(range(lo,hi),key=lambda i:d[i]);print('seam',i,d[i])
y=i+1;c=a[y-40:y-3].mean(axis=0)
for k in range(n):
    al=(1-k/n)**1.3
    a[y+k]=a[y+k]*(1-al)+c*al
Image.fromarray(a.astype('uint8')).save(f)
