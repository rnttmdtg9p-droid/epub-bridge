# Thiers, Histoire du Consulat et de l'Empire: PG html -> src (run in b/fr132-N)
import re,json,html,os,sys
from collections import Counter
s=open('dl/pg.html',encoding='utf-8').read()
a=re.search(r'<h2[^>]*>(?:(?!</h2>).)*(?:LIVRE|AVERTISSEMENT)',s,re.S).start()
a0=re.search(r'<h2[^>]*>(?:(?!</h2>).)*LIVRE',s,re.S).start()
front=s[s.find('*** START'):a]
b=re.search(r'<h2[^>]*>(?:(?!</h2>).)*(?:TABLE DES MATI|>\s*Notes)',s[a:],re.S).start()+a
body=s[a:b]; tail=s[b:]
# notes
notes={}
anc=list(re.finditer(r'<a (?:id|name)="footnote(\d+)"></a>',tail))
for i,m in enumerate(anc):
    e=anc[i+1].start() if i+1<len(anc) else len(tail)
    seg=tail[m.end():e]
    seg=re.split(r'</div>|<h2|<hr',seg)[0]
    seg=re.sub(r'^\s*(?:<strong>Note \d+:</strong>|<b>(?:<a[^>]*>)?\d+(?:</a>)?</b>\s*:)\s*','',seg)
    seg=re.sub(r'<a href="#footnotetag[^>]*>.*?</a>','',seg,flags=re.S)
    seg=re.sub(r'\s*</p>\s*(<p[^>]*>\s*)?$','',seg.strip())
    notes[m.group(1)]=seg
def clean(x):
    x=re.sub(r'<span class="pagenum">.*?</span>','',x,flags=re.S)
    x=re.sub(r'<a id="footnotetag\d+"></a><a href="#footnote(\d+)"[^>]*>.*?</a>',r'@@N\1@@',x,flags=re.S)
    x=re.sub(r'<a href="#toc".*?</a>','',x,flags=re.S)
    x=re.sub(r'<span class="smcap">(.*?)</span>',r'\1',x,flags=re.S)
    x=re.sub(r'<sup>(.*?)</sup>',r'<sup>\1</sup>',x)
    x=re.sub(r'<(?!/?(?:i|em|sup|br)\b)[^>]+>','',x)
    x=re.sub(r'<em\b[^>]*>','<i>',x); x=x.replace('</em>','</i>'); x=re.sub(r'<i\s[^>]*>','<i>',x)
    x=html.unescape(x).replace('&','&amp;').replace("'",'’')
    x=re.sub(r'<br\s*/?>','<br/>',x)
    x=re.sub(r'\s+',' ',x).strip()
    x=x.replace('—',' — ').replace('  ',' ').replace('( — ','(— ')
    x=re.sub(r' — ([,.;:)])',r' —\1',x)
    return x.strip()
def cleann(t):
    ps=[clean(x) for x in re.split(r'</p>\s*<p[^>]*>',t)]
    return '</p><p>'.join(x for x in ps if x)
for k in notes: notes[k]='<p>'+cleann(notes[k])
plain=re.sub(r'<[^>]+>',' ',html.unescape(body))
W=Counter(re.findall(r"[A-Za-zÀ-ÿ]+",plain))
ROM=re.compile(r'^(?=[MDCLXVI])M*(C[MD]|D?C{0,3})(X[CL]|L?X{0,3})(I[XV]|V?I{0,3})$')
def tcase(t):
    t=clean(t).rstrip('.')
    out=[]
    for i,w in enumerate(re.split(r'(\s+|[-’,;:()])',t)):
        if not w or not w.strip() or w in '-’,;:()': out.append(w); continue
        if len(w)>1 and ROM.match(w.rstrip('.')) and w not in ('DE','LE','DU','MI','CL','DI','LI','IL','VI') or w in('VIII','XVIII'): out.append(w); continue
        l=w.lower(); c=l[:1].upper()+l[1:]; c0=c.rstrip('.'); l0=l.rstrip('.')
        if len(w)<3 and i>0: out.append(l); continue
        if W[c0]>W[l0]*2 and W[c0]>=1 or (W[c0]==0 and W[l0]==0 and len(l0)>5 and i>2 and False): out.append(c)
        else: out.append(l)
    r=''.join(out); r=r[:1].upper()+r[1:]
    return r
# split body into sections
parts=re.split(r'(<h2[^>]*>.*?</h2>)',body,flags=re.S)
secs=[]
for i in range(1,len(parts),2):
    h=re.sub(r'<span class="pagenum">.*?</span>','',parts[i],flags=re.S)
    sm=re.search(r'<span class="smaller">(.*)</span>',h,re.S)
    h1=re.sub(r'<span class="smaller">.*</span>','',h,flags=re.S)
    h1=re.sub(r'\(\s*VOIR.*?\)','',h1,flags=re.S|re.I)
    h1=re.sub(r'<[^>]+>',' ',h1); h1=re.sub(r'\s+',' ',html.unescape(h1)); h1=re.sub(r'\(p\.[^)]*\)','',h1).strip().rstrip('.:').strip()
    x=parts[i+1]; title=None
    if sm: title=sm.group(1)
    else:
        m=re.match(r'\s*<h3[^>]*>(.*?)</h3>',x,re.S)
        if m: title=m.group(1); x=x[m.end():]
    if title is not None:
        title=re.sub(r'\(\s*(?:<[^>]+>)*\s*VOIR.*?\)','',title,flags=re.S|re.I)
        title=re.sub(r'<[^>]+>',' ',title).strip()
        title=re.sub(r'\s+',' ',title).strip()
        title={"S D'OÑORO.":"FUENTÈS D'OÑORO."}.get(title,title)
    secs.append([h1,title,x])
figs=[];spine=[];toc=[]
os.makedirs('src/text',exist_ok=True); os.makedirs('src/images',exist_ok=True)
HD="""<?xml version="1.0" encoding="utf-8"?>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" lang="fr-FR" xml:lang="fr-FR">
<head><title>{t}</title></head>
<body epub:type="{bt}">
<section id="{id}" epub:type="{et}" role="{ro}">
"""
E='\n</section>\n</body>\n</html>\n'
LIM=int(os.environ.get('LIM','7000'))
unk=Counter()
FRONT=[]
for m in re.finditer(r'<div class="[^"]*figcenter"[^>]*>(?:\s*<a id="[^"]*"></a>)?\s*<img[^>]*src="images/([^"]+)"[^>]*>(.*?)</div>',front,re.S):
    cap=re.sub(r'<[^>]+>',' ',m.group(2)); 
    if not cap.strip() or 'THIERS' in cap: continue
    fn='thiers-'+re.sub(r'^img','',m.group(1)); cap=re.sub(r'\.? ?\(([^)]*)\.?\)',r' \1',tcase(cap)).rstrip('.')
    figs.append((m.group(1),fn)); FRONT.append('<figure class="bb-orig"><img src="../images/%s" alt="%s"/></figure>'%(fn,cap.replace('"','')))
for h,title,x in secs:
    isliv=h.startswith('LIVRE')
    x=re.sub(r'<p class="[^"]*">\s*FIN D[UE] .*?</p>','',x,flags=re.S)
    blocks=[]; arg=''
    for mm in re.finditer(r'<p class="resume">(.*?)</p>|<div class="[^"]*figcenter"[^>]*>(?:\s*<a id="[^"]*"></a>)?\s*<img[^>]*src="images/([^"]+)"[^>]*>(.*?)</div>|<p(?: class="([^"]*)")?[^>]*>(.*?)</p>|<span class="sidenote"[^>]*>(.*?)</span>|<table[^>]*>(.*?)</table>|<(blockquote|ul|ol|pre)\b',x,re.S):
        if mm.group(1) is not None: arg=clean(mm.group(1)); continue
        if mm.group(2):
            fn='thiers-'+re.sub(r'^img','',mm.group(2)); cap=re.sub(r'<[^>]+>',' ',mm.group(3) or '')
            if not cap.strip():
                ta=re.search(r'src="images/'+re.escape(mm.group(2))+r'"[^>]*',mm.group(0)); tt_=re.search(r'title="([^"]+)"',mm.group(0)); cap=tt_.group(1) if tt_ else ''
            if len(cap)>80: cap=re.split(r'\.\s',cap)[0]
            cap=' '.join(x for x in re.split(r'(?<=\.)\s+',cap) if not re.search(r'\b(del|sc|sculp)\b',x,re.I) and len(x.strip())>3)
            cap=re.sub(r'\.? ?\(([^)]*)\.?\)',r' \1',tcase(cap)).rstrip('.').replace('..','.')
            cap=re.sub(r'\s+',' ',re.sub(r'\s+([,.!])',r'\1',cap)).strip(' .').replace('Saint-cyr','Saint-Cyr').replace('de beauharnais','de Beauharnais') or 'Gravure de l’édition originale'
            figs.append((mm.group(2),fn)); blocks.append(('f','<figure class="bb-orig"><img src="../images/%s" alt="%s"/></figure>'%(fn,cap.replace('"','')))); continue
        if mm.group(5) is not None:
            c=mm.group(4) or ''; t=mm.group(5)
            for sn in re.findall(r'<span class="sidenote"[^>]*>(.*?)</span>',t,re.S): blocks.append(('m',clean(sn)))
            t=re.sub(r'<span class="sidenote"[^>]*>.*?</span>','',t,flags=re.S)
            t=re.sub(r'<span class="sidedate"[^>]*>.*?</span>','',t,flags=re.S)
            t=clean(t)
            if not t: continue
            if 'date' in c: blocks.append(('p','<p class="bb-dateline">%s</p>'%t))
            elif 'author' in c or 'right' in c: blocks.append(('p','<p class="bb-end">%s</p>'%t))
            else: blocks.append(('p','<p>%s</p>'%t))
            continue
        if mm.group(6) is not None: blocks.append(('m',clean(mm.group(6)))); continue
        if mm.group(7) is not None:
            for td in re.findall(r'<td[^>]*>(.*?)</td>',mm.group(7),re.S):
                for pp in re.split(r'</p>\s*<p[^>]*>|<br\s*/?>\s*<br\s*/?>',td):
                    t=clean(pp)
                    if t: blocks.append(('p','<p>%s</p>'%t))
            continue
        unk[mm.group(8)]+=1
    if FRONT and isliv:
        j=next(i for i,b_ in enumerate(blocks) if b_[0]=='p'); blocks[j+1:j+1]=[('f',f) for f in FRONT]; FRONT=[]
    lead=[]
    while blocks and blocks[0][0]=='m': lead.append(blocks.pop(0))
    if lead:
        j=next(i for i,b_ in enumerate(blocks) if b_[0]=='p'); blocks[j+1:j+1]=lead
    chunks=[[]];wc=0
    for k,t in blocks:
        if k in('m','p') and wc>LIM and (k=='m' or wc>LIM*1.6): chunks.append([]);wc=0
        chunks[-1].append('<p class="bb-marg">%s</p>'%t if k=='m' else t); wc+=len(t.split())
    if isliv:
        num=h.replace('LIVRE','').strip().lower(); disp='Livre '+num; title=tcase(title)
        title={'L’empire':'L’Empire','Le champ de mai':'Le Champ de mai','Gouvion-Saint-cyr':'Gouvion-Saint-Cyr'}.get(title,title)
        base='livre-%s'%re.sub(r'\W+','-',num); bt,et,ro='bodymatter','chapter','doc-chapter'
        hd0='<hgroup>\n<h2>%s</h2>\n<p epub:type="title">%s</p>\n</hgroup>\n'%(disp,title); tt0='%s : %s'%(disp,title)
    else:
        full=tcase(h)+((' : '+tcase(title)) if title else '')
        base=re.sub(r'\W+','-',full.lower())[:40].strip('-'); disp=full
        if h.startswith('CONCLUSION'): bt,et,ro='bodymatter','conclusion','doc-conclusion'
        elif h.startswith('AVERTISSEMENT'): bt,et,ro='frontmatter','preface','doc-preface'
        else: bt,et,ro='backmatter','appendix','doc-appendix'
        hd0='<h2>%s</h2>\n'%full; tt0=full; title=full
    for ci,ch in enumerate(chunks):
        fn=base+('' if ci==0 else '-'+'bcdefghijklmnopqrstuvwxyz'[ci-1])+'.xhtml'
        if ci==0: hd=hd0+('<p class="bb-chapter-argument">%s</p>\n'%arg if arg else ''); tt=tt0
        else: hd=''; tt='%s (suite)'%title
        open('src/text/'+fn,'w').write(HD.format(t=html.escape(tt,False),id=fn[:-6],bt=bt,et=et,ro=ro)+hd+'\n'.join(ch)+E)
        spine.append(fn)
        if ci==0: toc.append({'t':tt,'h':'text/'+fn,'c':[]})
if unk: print('UNHANDLED',dict(unk))
json.dump(spine,open('src/spine.json','w')); json.dump(toc,open('src/toc.json','w'),ensure_ascii=False,indent=1)
json.dump(notes,open('notes.json','w'),ensure_ascii=False,indent=1)
from PIL import Image
for src,fn in figs:
    im=Image.open('pgimg/'+src).convert('L'); im.save('src/images/'+fn,quality=88)
print('secs',len(secs),'files',len(spine),'notes',len(notes),'figs',len(figs))
for t in toc: print(' ',t['t'])
