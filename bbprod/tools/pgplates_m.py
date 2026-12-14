"""Map public-domain illustrations from a Gutenberg HTML edition onto a Standard Ebooks text.
usage: python3 pgplates.py BOOKDIR PG_HTML PG_ID [--max N] [--min 350] [--skip-first K] [--nocrop]
Writes BOOKDIR/pgart/*.jpg and BOOKDIR/pgplates.json (list of plates for book.json) and a report.
"""
import sys,os,re,json,zipfile,subprocess,difflib,time
from lxml import etree, html as LH
from PIL import Image
import numpy as np
X='http://www.w3.org/1999/xhtml'
args=sys.argv[1:]; B,PGH,PID=args[:3]
def opt(k,d):
    return type(d)(args[args.index(k)+1]) if k in args else d
MAX=opt('--max',40); MIN=opt('--min',350); SKIP=opt('--skip-first',0); NOCROP='--nocrop' in args
def norm(s): return re.sub(r'[^a-z]','',s.lower().replace('’',"'"))
# SE paragraphs
z=zipfile.ZipFile(os.path.join(B,'se.epub'))
opf=z.read('epub/content.opf').decode()
docs=[h for h in re.findall(r'<itemref idref="([^"]+)"',opf)]
items=dict(re.findall(r'<item href="([^"]+)" id="([^"]+)"',opf)); items={v:k for k,v in items.items()}
SE=[]  # (doc, idx, normtext)
for d in docs:
    h=items[d]
    if not h.startswith('text/'): continue
    t=etree.fromstring(z.read('epub/'+h))
    paras=[q for q in t.iter('{%s}p'%X) if q.getparent().tag in ('{%s}section'%X,'{%s}article'%X,'{%s}div'%X) and q.getparent().get('class','').find('epigraph')<0]
    for i,p in enumerate(paras): SE.append((os.path.basename(h),i,norm(''.join(p.itertext()))))
byprefix={}
for k,(d,i,n) in enumerate(SE):
    if len(n)>=25: byprefix.setdefault(n[:25],[]).append(k)
# PG walk
doc=LH.parse(PGH).getroot()
seq=[]
for el in doc.iter():
    if not isinstance(el.tag,str): continue
    if el.tag=='img': seq.append(('img',el))
    elif el.tag=='p':
        if el.xpath('.//img'): continue
        s=el.text_content().strip()
        if len(norm(s))>=30: seq.append(('p',s))
def locate(s):
    n=norm(s)
    c=byprefix.get(n[:25],[])
    if len(c)==1: return c[0]
    if len(c)>1:
        best=max(c,key=lambda k: difflib.SequenceMatcher(None,SE[k][2][:200],n[:200]).ratio()); return best
    # fuzzy fallback on middle chunk
    mid=n[10:40]
    for k,(d,i,t) in enumerate(SE):
        if mid and mid in t: return k
    return None
cands=[]
for j,(kind,v) in enumerate(seq):
    if kind!='img': continue
    prev=next((seq[q][1] for q in range(j-1,-1,-1) if seq[q][0]=='p'),None)
    nxt=next((seq[q][1] for q in range(j+1,len(seq)) if seq[q][0]=='p'),None)
    alt=(v.get('alt') or '').strip()
    cands.append(dict(src=v.get('src'),alt=alt,prev=prev,nxt=nxt,order=j))
print('pg images',len(cands))
cands=cands[SKIP:]
UA='Mozilla/5.0 (compatible; bb-builder)'
os.makedirs(os.path.join(B,'pgart'),exist_ok=True)
def fetch(src,out):
    url=os.environ.get('PGBASE',f'https://www.gutenberg.org/cache/epub/{PID}/')+src
    for a in range(4):
        r=subprocess.run(['curl','-sL','-A',UA,'--max-time','60','-o',out,'-w','%{http_code}',url],capture_output=True,text=True)
        if r.stdout=='200': return True
        time.sleep(3*(a+1))
    return False
def capcrop(im):
    g=np.asarray(im.convert('L'),dtype=np.float32)
    h=g.shape[0]; dark=(g<170).mean(axis=1)
    rows=dark>0.015
    # scan from bottom: skip white margin, find a band, then a white gap >=1.2% h, then image
    y=h-1
    while y>0 and not rows[y]: y-=1
    band_bottom=y
    while y>0 and rows[y]: y-=1
    band_top=y
    gap=0
    while y>0 and not rows[y]: y-=1; gap+=1
    if band_bottom-band_top < 0.09*h and gap>=0.004*h and y>0.5*h:
        return im.crop((0,0,im.width,y+int(gap*0.4))), True
    return im, False
plates=[]; rep=[]
# size filter needs download; download all, keep big ones
ok=[]
for c in cands:
    fn=os.path.join(B,'pgart',os.path.basename(c['src']))
    if not os.path.exists(fn): fetch(c['src'],fn); time.sleep(0.3)
    try: im=Image.open(fn); w,h=im.size
    except Exception: continue
    if min(w,h)<MIN: continue
    c['file']=fn; c['size']=(w,h); ok.append(c)
print('big images',len(ok))
# locate
for c in ok:
    k=locate(c['prev']) if c['prev'] else None
    if k is None and c['nxt']:
        k2=locate(c['nxt'])
        if k2 is not None: c['k']=k2; c['before']=True
    elif k is not None: c['k']=k
loc=[c for c in ok if 'k' in c]
print('located',len(loc))
if len(loc)>MAX:
    step=len(loc)/MAX; loc=[loc[int(i*step)] for i in range(MAX)]
for n,c in enumerate(loc,1):
    im=Image.open(c['file']).convert('RGB'); cropped=False
    if not NOCROP: im,cropped=capcrop(im)
    out=os.path.join(B,'pgart',f'pl{n:02d}.jpg'); im.save(out,quality=88)
    d,i,_=SE[c['k']]
    after=i-1 if c.get('before') else i
    alt=re.sub(r'^\[?Illustration:?\s*','',c['alt']).rstrip(']').strip()
    if not alt or re.fullmatch(r'[\w.]+',alt) or re.match(r'^\d',alt): alt='Period illustration'
    plates.append(dict(file=f'pgart/pl{n:02d}.jpg',doc=d,after=after,alt=alt))
    rep.append((n,os.path.basename(c['file']),d,after,cropped,alt[:40]))
json.dump(plates,open(os.path.join(B,'pgplates.json'),'w'),indent=1,ensure_ascii=False)
for r in rep: print(*r)
