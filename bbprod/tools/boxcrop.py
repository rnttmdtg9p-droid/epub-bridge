# boxcrop.py IN OUT -- halftone plate rectangle: longest run of rows/cols with high non-paper fraction
import sys,numpy as np
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB'); g=np.asarray(im.convert('L')).astype(int); H,W=g.shape
paper=np.percentile(g,97)
d=(paper-g)>40
def run(v,t):
    on=v>t; best=(0,0);s=None
    for i,x in enumerate(list(on)+[False]):
        if x and s is None: s=i
        if not x and s is not None:
            if i-s>best[1]-best[0]: best=(s,i)
            s=None
    return best
r0,r1=run(d.mean(1),0.30); c0,c1=run(d[r0:r1].mean(0),0.30)
r0b,r1b=run(d[:,c0:c1].mean(1),0.30)
p=4; out=im.crop((c0+p,r0b+p,c1-p,r1b-p)); out.save(sys.argv[2],quality=93); print(sys.argv[1],(c0,r0b,c1,r1b),out.size)
