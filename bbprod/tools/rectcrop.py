# rectcrop.py IN OUT mode(col|line): tipped-in colour plate or ruled line drawing on a clean scan
import sys,numpy as np
from PIL import Image,ImageFilter
im=Image.open(sys.argv[1]).convert('RGB'); mode=sys.argv[3]; H,W=im.size[1],im.size[0]
if mode=='line':
    g=np.asarray(im.convert('L')).astype(int); d=g<160
    rr=np.where(d.mean(1)>0.30)[0]; cc=np.where(d.mean(0)>0.20)[0]
    rr=rr[(rr>H*.02)&(rr<H*.98)]; cc=cc[(cc>W*.02)&(cc<W*.98)]
    r0,r1,c0,c1=rr.min(),rr.max(),cc.min(),cc.max(); p=-2
else:
    sm=np.asarray(im.filter(ImageFilter.BoxBlur(5))).astype(int)
    sd=sm.std(1).sum(1); quiet=sm[sd<np.percentile(sd,15)].reshape(-1,3); paper=np.median(quiet,axis=0)
    ink=np.abs(sm-paper).sum(2)>float(sys.argv[4]) if len(sys.argv)>4 else np.abs(sm-paper).sum(2)>14
    def run(v,fr=0.55):
        on=v>fr; best=(0,0);s=None
        for i,x in enumerate(list(on)+[False]):
            if x and s is None: s=i
            if not x and s is not None:
                if i-s>best[1]-best[0]: best=(s,i)
                s=None
        return best
    r0,r1=run(ink.mean(1)); c0,c1=run(ink[r0:r1].mean(0)); r0,r1=run(ink[:,c0:c1].mean(1)); p=6
im.crop((c0+p,r0+p,c1-p,r1-p)).save(sys.argv[2],quality=92); print(sys.argv[1],(c0,r0,c1,r1),W,H)
