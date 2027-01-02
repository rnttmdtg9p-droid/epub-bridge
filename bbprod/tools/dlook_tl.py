# dlook_tl.py DIR OUT "N:word word" ... : crop djvu lines of page N that contain any of the words (fuzzy), stacked into OUT.jpg
import sys,os,re,difflib,unicodedata
from lxml import etree
from PIL import Image,ImageDraw,ImageFont
D,OUT=sys.argv[1],sys.argv[2]; os.chdir(D)
OBJ=list(etree.parse('ia/djvu.xml').getroot().iter('OBJECT'))
def norm(s): return re.sub(r'[^a-z]','',re.sub(r'[\u0300-\u036f]','',unicodedata.normalize('NFD',s)).lower())
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',24); parts=[]
for q in sys.argv[3:]:
    if '@' in q: n,ws=q.split('@',1); n=int(n); lines_want={int(x) for x in ws.split(',')}
    else: n,ws=q.split(':',1); n=int(n); lines_want=None
    o=OBJ[n]; W,H=int(o.get('width')),int(o.get('height')); o=OBJ[n]; W,H=int(o.get('width')),int(o.get('height'))
    im=Image.open(f'img/{n}.jpg').convert('L'); sx,sy=im.width/W,im.height/H
    want=[norm(w) for w in ws.split()]
    for li,l in enumerate(o.iter('LINE')):
        wl=[(norm(w.text or ''),[int(c) for c in w.get('coords').split(',')[:4]]) for w in l.iter('WORD')]
        if not wl: continue
        if (li in lines_want) if lines_want is not None else sum(any(difflib.SequenceMatcher(None,x,t).ratio()>0.75 for t,_ in wl) for x in want if len(x)>2)>=max(1,min(2,len([x for x in want if len(x)>2]))):
            x1=min(c[0] for _,c in wl); x2=max(c[2] for _,c in wl); yb=max(c[1] for _,c in wl); yt=min(c[3] for _,c in wl); h=yb-yt
            cr=im.crop((max(0,int((x1-30)*sx)),max(0,int((yt-h*.45)*sy)),min(im.width,int((x2+30)*sx)),min(im.height,int((yb+h*.3)*sy))))
            cr=cr.resize((1400,max(30,int(cr.height*1400/cr.width)))); parts.append((q,cr))
Hh=sum(34+c.height for _,c in parts) or 40; img=Image.new('L',(1400,Hh),255); d=ImageDraw.Draw(img); y=0
for q,c in parts: d.rectangle((0,y,1400,y+32),fill=225); d.text((6,y+3),q,font=F,fill=0); y+=34; img.paste(c,(0,y)); y+=c.height
img.save(OUT,quality=82); print(len(parts),'lines')
