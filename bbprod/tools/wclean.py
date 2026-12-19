# wclean.py ID LEAF PAGE.jpg x0 y0 x1 y1 OUT  (fractions of page) : crop and white out OCR'd text words
import sys,urllib.request,time,os,re,statistics
from lxml import etree
from PIL import Image,ImageDraw
id_,leaf,pg=sys.argv[1],int(sys.argv[2]),sys.argv[3]; fx=[float(v) for v in sys.argv[4:8]]; out=sys.argv[8]
cache=f'{id_}_djvu.xml'
if not os.path.exists(cache):
    for i in range(5):
        try: open(cache,'wb').write(urllib.request.urlopen(urllib.request.Request(f'https://archive.org/download/{id_}/{id_}_djvu.xml',headers={'User-Agent':'BBClassicsBuild/1.0 (book production)'}),timeout=180).read()); break
        except Exception: time.sleep(10)
o=list(etree.parse(cache).iter('OBJECT'))[leaf]
OW,OH=int(o.get('width')),int(o.get('height'))
im=Image.open(pg).convert('L'); W,H=im.size; sx,sy=W/OW,H/OH
ws=[]
for w in o.iter('WORD'):
    l,b,r,t=[int(v) for v in w.get('coords').split(',')[:4]]
    ws.append((w.text or '',l*sx,t*sy,r*sx,b*sy))
hs=[b-t for s,l,t,r,b in ws if re.fullmatch(r"[A-Za-z’'“”\",.;:!?—-]{3,}",s)]
mh=statistics.median(hs)
d=ImageDraw.Draw(im); n=0
for s,l,t,r,b in ws:
    h=b-t; letters=sum(c.isalpha() for c in s)
    small=(r-l)<2.5*mh and 0.3*mh<=h<=1.4*mh
    if 0.3*mh<=h<=2.0*mh and (r-l)<W*0.45:
        p=mh*0.18; d.rectangle([l-p,t-p,r+p,b+p],fill=255); n+=1
x0,y0,x1,y1=fx[0]*W,fx[1]*H,fx[2]*W,fx[3]*H
c=im.crop((int(x0),int(y0),int(x1),int(y1)))
c=c.point(lambda v: 0 if v<=15 else 255 if v>=212 else int((v-15)*255/197))
import numpy as np
a=np.array(c)
import cv2
dk0=(a<160).astype(np.uint8)
n,lab,st,_=cv2.connectedComponentsWithStats(dk0,8)
big=np.isin(lab,[i for i in range(1,n) if st[i,4]>=2500])
near=cv2.dilate(big.astype(np.uint8),np.ones((121,121),np.uint8))>0
for i in range(1,n):
    if st[i,4]<2500:
        x,y,w,h=st[i,:4]
        if not near[lab==i].any(): a[lab==i]=255
c=Image.fromarray(a); dk=(a<128)
rows=np.where(dk.sum(1)>=4)[0]; cols=np.where(dk.sum(0)>=4)[0]
m=20
c=c.crop((max(0,cols[0]-m),max(0,rows[0]-m),min(a.shape[1],cols[-1]+m),min(a.shape[0],rows[-1]+m)))
c.save(out,quality=92); print(out,n,'words whitened',int(mh))
