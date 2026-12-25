# agincrop2.py DJVUXML IDX IN OUT : use OCR text lines to bound the picture (number above, caption below), then ink bbox
import sys,re,numpy as np
from PIL import Image
objs=open(sys.argv[1],encoding='utf8',errors='ignore').read().split('<OBJECT')[1:]
o=objs[int(sys.argv[2])]
im=Image.open(sys.argv[3]).convert('RGB'); W,H=im.size
lines=[]
for l in re.findall(r'<LINE>(.*?)</LINE>',o,re.S):
  ws=re.findall(r'<WORD coords="(\d+),(\d+),(\d+),(\d+)"[^>]*>([^<]*)',l)
  good=[w for w in ws if len(re.findall(r'[А-Яа-яЁё]',w[4]))>=3 and int(w[1])-int(w[3])<90]
  if len(good)>=2 or any('Рис' in w[4] for w in ws):
    top=min(int(w[3]) for w in ws); bot=max(int(w[1]) for w in ws); lines.append((top,bot,' '.join(w[4] for w in ws)))
g=np.asarray(im.convert('L')).astype(int)
y0=int(H*0.12); y1=int(H*0.92)
for t,b,txt in lines:
  if b<H*0.3: y0=max(y0,b+25)
  elif t>H*0.45: y1=min(y1,t-25)
sub=g[y0:y1]; 
# paper bounds horizontally
cols=np.where((g[int(H*.4):int(H*.6)]>90).mean(0)>0.5)[0]; x0p,x1p=cols[0]+60,cols[-1]-60
sub=sub[:,x0p:x1p]; paper=np.median(sub)
ink=(paper-sub)>50
rr=np.where(ink.mean(1)>0.02)[0]; cc=np.where(ink.mean(0)>0.02)[0]
box=(x0p+cc[0]-12,y0+rr[0]-12,x0p+cc[-1]+12,y0+rr[-1]+12)
im.crop(box).save(sys.argv[4],quality=90); print(sys.argv[3],box)
