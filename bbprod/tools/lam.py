# Thiers, Histoire du Consulat et de l'Empire: PG html -> src (run in b/fr132-N)
import re,json,html,os,sys
from collections import Counter
s=open('dl/pg.html',encoding='utf-8').read()
st=s.find('*** START')
a=re.search(r'<h2[^>]*>(?:(?!</h2>).)*(?:ENTRETIEN|PRÉAMBULE)',s[st:],re.S).start()+st
front=s[st:a]
m_=re.search(r'<h2[^>]*>\s*(?:(?!</h2>).)*?(?:TABLE DES MATI|TABLE ALPHAB|Notes:?\s*</h2>)',s[a:],re.S)
b=(m_.start()+a) if m_ else s.find('*** END')
fa=re.search(r'<a (?:id|name)="footnote\d+"></a>',s[a:])
if fa and fa.start()+a<b:
    pos=fa.start()+a; c=s.rfind('<p',0,pos)
    for tg in ('<h2','<h3','<hr','<div class="footnote'):
        k=s.rfind(tg,0,pos)
        if k>0 and pos-k<600: c=min(c,k)
    b=c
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
        mr_=re.fullmatch(r'([IVXLC]+)(ER|E)',w)
        if mr_ and w!='VIE': out.append(mr_.group(1)+mr_.group(2).lower()); continue
        if re.fullmatch(r'[A-ZÀ-Ý]\.',w): out.append(w); continue
        if len(w)>1 and ROM.match(w.rstrip('.')) and w not in ('DE','LE','DU','MI','CL','DI','LI','IL','VI') or w in('VIII','XVIII'): out.append(w); continue
        l=w.lower(); c=l[:1].upper()+l[1:]; c0=c.rstrip('.'); l0=l.rstrip('.')
        if len(w)<3 and i>0: out.append(l); continue
        if W[c0]>W[l0]*2 and W[c0]>=1 or (W[c0]==0 and W[l0]==0 and len(l0)>5 and i>2 and False): out.append(c)
        else: out.append(l)
    r=''.join(out); r=r[:1].upper()+r[1:]
    r=re.sub(r'([.!?] |— )([a-zà-ÿ])',lambda m:m.group(1)+m.group(2).upper(),r)
    return r
# ---------- Lamartine sections ----------
body=re.sub(r'<h1[^>]*>.*?</h1>','',body,flags=re.S)
body=re.sub(r'<span class="pagenum">.*?</span>','',body,flags=re.S)
parts=re.split(r'(<h2[^>]*>.*?</h2>)',body,flags=re.S)
ROMW=r'(?:[IVXLC]+|Ier|[IVXLC]+e)'
def plain(x): return re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'</?(?:sup|span)[^>]*>','',x)))).strip()
secs=[]
for i in range(1,len(parts),2):
    h=plain(parts[i]); x=parts[i+1]; sub=None
    h=re.sub(r'\[\d+\]','',h).strip()
    m=re.match(r'^((?:[IVXLC]+(?:er|e)\s+)?ENTRETIEN(?:\s+[IVXLC]+(?=[\s.]|$))?)\.?\s*(.*)$',h)
    if m: hh,rest=m.group(1),m.group(2)
    else: hh,rest=h,''
    ise=bool(m)
    if not rest:
        mm=re.match(r'((?:\s*(?:<div[^>]*>|</div>|<p[^>]*center[^>]*>(?:(?!</p>).){0,200}</p>))*)\s*<h3[^>]*>(.*?)</h3>',x,re.S)
        if mm:
            t=plain(mm.group(2))
            t2=re.sub(r'\s+[IVXLC]+\.?$','',t)
            if not re.fullmatch(r'[IVXLC]+\.?',t):
                sub=t2; x=mm.group(1)+x[mm.end():]
                if t2!=t: x='<h3>I</h3>'+x
    else: sub=rest
    if ise and secs and secs[-1][3]:
        r1=re.search(r'\b([IVXLC]+)(?:er|e)?\b',hh); r0=re.search(r'\b([IVXLC]+)(?:er|e)?\b',secs[-1][0])
        if r1 and r0 and r1.group(1)==r0.group(1):
            secs[-1][2]+=(('<h3>%s</h3>'%html.escape(sub)) if sub else '')+x; continue
    secs.append([hh,sub,x,ise])
spine=[];toc=[];figs=[]
os.makedirs('src/text',exist_ok=True)
HD="""<?xml version="1.0" encoding="utf-8"?>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" lang="fr-FR" xml:lang="fr-FR">
<head><title>{t}</title></head>
<body epub:type="{bt}">
<section id="{id}" epub:type="{et}" role="{ro}">
"""
E='\n</section>\n</body>\n</html>\n'
LIM=int(os.environ.get('LIM','7000'))
unk=Counter()
def verse(t):
    t=re.sub(r'<span class="add(\d)em">(.*?)</span>',lambda m:' '*int(m.group(1))+m.group(2),t,flags=re.S)
    t=re.sub(r'<span class="(?:i\d+|indent\d*)">(.*?)</span>',r' \1',t,flags=re.S)
    lines=[clean(l) for l in re.split(r'<br\s*/?>',t)]
    return '<br/>'.join(l for l in lines if l)
SKIP=re.compile(r'^(PAR M\. A\. DE LAMARTINE|COURS FAMILIER|TOME [A-Z-]+|PARIS|Paris\.\s*—|.*Typographie|.*IMPRIMERIE|.*Imprimerie)',re.I)
def roman_ord(hh):
    m=re.search(r'\b([IVXLC]+)(?:er|e)?\b',hh)
    return m.group(1) if m else None
for idx,(hh,sub,x,ise) in enumerate(secs):
    blocks=[]
    for mm in re.finditer(r'<(h[3-6])[^>]*>(.*?)</\1>|<blockquote[^>]*>(.*?)</blockquote>|<p(?: class="([^"]*)")?[^>]*>(.*?)</p>|<table[^>]*>(.*?)</table>|<img[^>]*src="images/([^"]+)"',x,re.S):
        if mm.group(1):
            t=plain(mm.group(2)).rstrip('.')
            if not t: continue
            mr=re.match(r'^([IVXLC]+)\.?\s*(.*)$',t)
            if mr and (not mr.group(2) or mr.group(2)[:1].isupper() or mr.group(2)[:1] in '«—'):
                r=mr.group(1); rest=mr.group(2).strip(' .—')
                blocks.append(('h','<h3 class="bb-sub">%s</h3>'%(r+('. '+tcase(rest) if rest else ''))))
            else: blocks.append(('h','<h3 class="bb-sub">%s</h3>'%tcase(t)))
            continue
        if mm.group(3) is not None:
            inner=[]
            for pm in re.finditer(r'<p(?: class="([^"]*)")?[^>]*>(.*?)</p>',mm.group(3),re.S):
                c=pm.group(1) or ''
                t=verse(pm.group(2)) if 'poem' in c else clean(pm.group(2))
                if t: inner.append('<p%s>%s</p>'%(' class="bb-verse"' if 'poem' in c else '',t))
            if not inner:
                t=clean(mm.group(3))
                if t: inner.append('<p>%s</p>'%t)
            if inner: blocks.append(('p','<blockquote class="bb-quote">%s</blockquote>'%''.join(inner)))
            continue
        if mm.group(5) is not None:
            c=mm.group(4) or ''; t=mm.group(5)
            if 'poem' in c:
                t=verse(t)
                if t: blocks.append(('p','<p class="bb-verse">%s</p>'%t))
                continue
            if 'acteur' in c:
                t=clean(re.sub(r'<span class="smaller">(.*?)</span>',r'<i>\1</i>',t,flags=re.S))
                if t: blocks.append(('p','<p class="bb-speaker">%s</p>'%t))
                continue
            t=re.sub(r'<span class="direction">(.*?)</span>',r'<i>\1</i>',t,flags=re.S)
            t=clean(t)
            if not t or SKIP.match(plain(t)) and len(t)<120: continue
            if re.fullmatch(r'[*\s.·]+',t): blocks.append(('p','<hr class="bb-break"/>')); continue
            if 'date' in c: blocks.append(('p','<p class="bb-dateline">%s</p>'%t))
            elif 'right' in c or 'sign' in c or 'author' in c: blocks.append(('p','<p class="bb-end">%s</p>'%t))
            else: blocks.append(('p','<p>%s</p>'%t))
            continue
        if mm.group(6) is not None:
            for td in re.findall(r'<td[^>]*>(.*?)</td>',mm.group(6),re.S):
                t=clean(td)
                if t: blocks.append(('p','<p>%s</p>'%t))
            continue
        unk['img']+=1
    # drop leading section heading "I" before first prose (keeps drop cap): keep it but ensure prose follows
    chunks=[[]];wc=0
    for k,t in blocks:
        if k=='h' and wc>LIM: chunks.append([]);wc=0
        chunks[-1].append(t); wc+=len(t.split())
    isent=ise
    r=roman_ord(hh) if isent else None
    if isent and r:
        disp='Entretien %s'%r; base='entretien-%03d'%(idx+1)
        title=tcase(sub) if sub else ''
        title=re.sub(r'\s*\((?:suite|Suite)[^)]*\)\.?','',title).strip(' .')
        if title:
            hd0='<hgroup>\n<h2>%s</h2>\n<p epub:type="title">%s</p>\n</hgroup>\n'%(disp,title); tt0='%s : %s'%(disp,title)
        else: hd0='<h2>%s</h2>\n'%disp; tt0=disp
        bt,et,ro='bodymatter','chapter','doc-chapter'
    else:
        full=tcase(hh)+((' : '+tcase(sub)) if sub else ''); full=full.strip(' ,.')
        base='piece-%03d'%(idx+1); hd0='<h2>%s</h2>\n'%full; tt0=full; title=full
        bt,et,ro='bodymatter','chapter','doc-chapter'
    for ci,ch in enumerate(chunks):
        fn=base+('' if ci==0 else '-'+'bcdefghijklmnopqrstuvwxyz'[ci-1])+'.xhtml'
        if ci==0: hd=hd0; tt=tt0
        else: hd=''; tt='%s (suite)'%(tt0.split(' : ')[0])
        open('src/text/'+fn,'w').write(HD.format(t=html.escape(tt,False),id=fn[:-6],bt=bt,et=et,ro=ro)+hd+'\n'.join(ch)+E)
        spine.append(fn)
        if ci==0: toc.append({'t':html.unescape(tt),'h':'text/'+fn,'c':[]})
if unk: print('UNHANDLED',dict(unk))
json.dump(spine,open('src/spine.json','w')); json.dump(toc,open('src/toc.json','w'),ensure_ascii=False,indent=1)
json.dump(notes,open('notes.json','w'),ensure_ascii=False,indent=1)
print('secs',len(secs),'files',len(spine),'notes',len(notes),'words',sum(len(open('src/text/'+f).read().split()) for f in spine))
for t in toc: print(' ',t['t'][:110])
