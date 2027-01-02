# dsheet_tl.py DIR IAID A B : for pages without visf/, list the disputes between vis/ and vis2/ and crop each disputed line from the
# page image (located through the djvu word boxes) into contact sheets sheets/sNNN.jpg for a human-eye (Claude) reading.
# Writes sheets/index.json {"n.k": {...}}. Decisions go in sheets/dec.json {"n.k": "A"|"B"|"exact text"}; apply with dapply_tl.py.
import json,re,sys,os,difflib,unicodedata,urllib.request,time
from lxml import etree
from PIL import Image,ImageDraw,ImageFont
D,IAID,A,B=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); os.chdir(D); os.makedirs('sheets',exist_ok=True)
T=os.path.dirname(os.path.abspath(__file__)); src=open(T+'/adj_tl.py').read(); exec(src[src.index('TOK='):src.index('SYS=')])
if not os.path.exists('ia/djvu.xml'):
    for i in range(5):
        try: open('ia/djvu.xml','wb').write(urllib.request.urlopen(urllib.request.Request(f'https://archive.org/download/{IAID}/{IAID}_djvu.xml',headers={'User-Agent':'BBClassicsBuild/1.0'}),timeout=300).read()); break
        except Exception: time.sleep(10)
OBJ=list(etree.parse('ia/djvu.xml').getroot().iter('OBJECT'))
def norm(s): return re.sub(r'[^a-z]','',re.sub(r'[\u0300-\u036f]','',unicodedata.normalize('NFD',s)).lower())
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',25)
idx={}; rows=[]
DEC=json.load(open('sheets/dec.json')) if os.path.exists('sheets/dec.json') else {}
for n in range(A,B+1):
    if os.path.exists(f'visf/{n}.json') or not os.path.exists(f'vis2/{n}.json'): continue
    a=toks(json.load(open(f'vis/{n}.json'))['text']); b=toks(json.load(open(f'vis2/{n}.json'))['text'])
    sm=difflib.SequenceMatcher(None,[x[0] for x in a],[x[0] for x in b],autojunk=False)
    spots=[s for s in sm.get_opcodes() if s[0]!='equal']
    if not spots: continue
    o=OBJ[n]; W,H=int(o.get('width')),int(o.get('height'))
    lines=[]
    for l in o.iter('LINE'):
        ws=[(w.text or '',[int(c) for c in w.get('coords').split(',')[:4]]) for w in l.iter('WORD')]
        if ws: lines.append(ws)
    flat=[(li,norm(t)) for li,ws in enumerate(lines) for t,c in ws]
    am=difflib.SequenceMatcher(None,[norm(x[0]) for x in a],[t for li,t in flat],autojunk=False)
    amap={}
    for i,j,size in am.get_matching_blocks():
        for q in range(size): amap[i+q]=flat[j+q][0]
    # interpolate unmatched tokens from neighbours
    for ii in range(len(a)):
        if ii not in amap:
            lo=max([x for x in amap if x<ii],default=None); hi=min([x for x in amap if x>ii],default=None)
            if lo is not None and hi is not None and amap[lo]==amap[hi]: amap[ii]=amap[lo]
    im=Image.open(f'img/{n}.jpg').convert('L'); sx,sy=im.width/W,im.height/H
    for k,(op,i1,i2,j1,j2) in enumerate(spots,1):
        best=None; nxt2=False
        for ii in list(range(i1,i2)):
            if ii in amap: best=(1,amap[ii]); break
        if best is None:
            lo=amap.get(i1-1); hi=amap.get(i2)
            if lo is not None and hi is not None and hi==lo+1: best=(1,lo); nxt2=True
            else:
                for ii in [i1-1,i2,i1-2,i2+1]:
                    if 0<=ii<len(a) and ii in amap: best=(1,amap[ii]); break
        pre=' '.join(x[0] for x in a[max(0,i1-4):i1]); post=' '.join(x[0] for x in a[i2:i2+4])
        ea=' '.join(x[0] for x in a[i1:i2]) or '∅'; eb=' '.join(x[0] for x in b[j1:j2]) or '∅'
        key=f'{n}.{k}'
        if key in DEC and not os.environ.get('ALL'): continue
        idx[key]={'pre':pre,'A':ea,'B':eb,'post':post}
        if best is None: crop=None
        else:
            ws=lines[best[1]]; x1=min(c[0] for t,c in ws); x2=max(c[2] for t,c in ws); yb=max(c[1] for t,c in ws); yt=min(c[3] for t,c in ws)
            h=yb-yt; two=(nxt2 or ws[-1][0].rstrip().endswith(('-','¬'))) and best[1]+1<len(lines)
            if two: nx=lines[best[1]+1]; yb=max(yb,max(c[1] for t,c in nx)); x2=max(x2,max(c[2] for t,c in nx)); x1=min(x1,min(c[0] for t,c in nx))
            box=(max(0,int((x1-30)*sx)),max(0,int((yt-h*0.45)*sy)),min(im.width,int((x2+30)*sx)),min(im.height,int((yb+h*0.3)*sy)))
            crop=im.crop(box); f=min(1400/crop.width,(200 if two else 120)/max(1,crop.height)); crop=crop.resize((max(50,int(crop.width*f)),max(30,int(crop.height*f))))
        if os.environ.get('CROPS') and crop: os.makedirs('sheets/crops',exist_ok=True); crop.save(f'sheets/crops/{key}.jpg',quality=88)
        rows.append((key,'',crop,best[1] if best else -k))

# group rows by crop line (same page, same djvu line) -> one band with several labels
G={}
for key,lab,crop,li in rows: G.setdefault((key.split('.')[0],li),[]).append((key,crop))
bands=[]
for (pg,li),items in G.items():
    labs=[f"{k.split('.')[1]}) {idx[k]['A']}  |  {idx[k]['B']}" for k,_ in items]
    bands.append(([k for k,_ in items],f'p{pg}: '+'    '.join(labs),items[0][1]))
def wrap(t,w=88):
    out=[];
    while len(t)>w: cut=t.rfind(' ',0,w); cut=cut if cut>20 else w; out.append(t[:cut]); t=t[cut:].lstrip()
    return out+[t]
sheets=[]; cur=[]; hsum=0
for bd in bands:
    h=32*len(wrap(bd[1]))+(bd[2].height if bd[2] else 30)+8
    if cur and hsum+h>2200: sheets.append(cur); cur=[]; hsum=0
    cur.append((bd,h)); hsum+=h
if cur: sheets.append(cur)
if os.environ.get('CROPS'):
    json.dump(idx,open('sheets/cropindex.json','w'),ensure_ascii=False,indent=0); print(len(rows),'crops'); sys.exit()
for si,sh in enumerate(sheets):
    img=Image.new('L',(1400,sum(h for _,h in sh)),255); d=ImageDraw.Draw(img); y=0
    for (keys,lab,crop),h in sh:
        L=wrap(lab); d.rectangle((0,y,1400,y+32*len(L)),fill=225)
        for t in L: d.text((6,y+3),t,font=F,fill=0); y+=32
        if crop: img.paste(crop,(0,y)); y+=crop.height+8
        else: d.text((8,y),'(line not located)',font=F,fill=90); y+=38
        for k in keys: idx[k]['sheet']=si
    img.save(f'sheets/s{si:03d}.jpg',quality=82)
json.dump(idx,open('sheets/index.json','w'),ensure_ascii=False,indent=0)
print(len(rows),'disputes;',len(bands),'bands;',len(sheets),'sheets')
