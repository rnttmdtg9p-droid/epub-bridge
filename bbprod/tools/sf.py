# sf.py TOME : La San-Felice PG html -> src (run inside b/fr098-TOME)
import re,html,json,sys,os
T=int(sys.argv[1]); OFF=77 if T>=7 else 0
H=open('dl/pg.html',encoding='utf-8').read()
H=H[H.find('<body'):]
H=re.sub(r'<div class="pg_body_wrapper">.*?</div>','',H)
H=re.sub(r'<span class="pagenum">.*?</span>','',H,flags=re.S)
# note anchors
H=re.sub(r'<a id="footnotetag(\d+)"></a>\s*<a href="#footnote\1"[^>]*>.*?</a>',r'@@N\1@@',H,flags=re.S)
H=re.sub(r'<a class="fnanchor[^"]*" href="#Footnote_(\d+)"[^>]*>.*?</a>',r'@@N\1@@',H,flags=re.S)
N={}
def cl(s):
    s=re.sub(r'<br\s*/?>',' ',s)
    s=re.sub(r'<span class="sc">(.*?)</span>',lambda m:m.group(1).title() if m.group(1).isupper() else m.group(1),s,flags=re.S)
    s=re.sub(r'<(?!/?i\b)[^>]+>','',s)
    s=re.sub(r'<i\s[^>]*>','<i>',s)
    s=html.unescape(s); s=re.sub(r'\s*--+\s*',' — ',s); s=re.sub(r'\s+',' ',s).strip().replace("'",'’')
    s=s.replace('&','&amp;'); s=re.sub(r'<(?!/?i>)','&lt;',s); s=re.sub(r'(?<!</i)(?<!<i)>','&gt;',s)
    return s
def notes(m):
    k=m.group(1); body=m.group(2)
    ps=[cl(p) for p in re.findall(r'<p[^>]*>(.*?)</p>',body,re.S)]
    if not ps: ps=[cl(re.sub(r'^.*?</a>','',body,flags=re.S))]
    N[k]='<p>'+'</p><p>'.join(x for x in ps if x); return ''
H=re.sub(r'<blockquote class="footnote"><div><a id="footnote(\d+)"></a>(.*?)</div></blockquote>',lambda m:notes(type('x',(),{'group':lambda s,i:[None,m.group(1),re.sub(r'^\s*<b>.*?</b>\s*<a[^>]*>.*?</a>','',m.group(2),flags=re.S)][i]})()),H,flags=re.S)
def balanced(H,start):
    i=start;d=0
    for m in re.finditer(r'<div\b|</div>',H[start:]):
        d+= 1 if m.group(0)=='<div' else -1
        if d==0: return start+m.end()
    return len(H)
while True:
    i=H.find('<div class="footnote">')
    if i<0: break
    j=balanced(H,i); blk=H[i:j]
    k=re.search(r'id="Footnote_(\d+)"',blk).group(1)
    blk=re.sub(r'<a href="#FNanchor[^>]*>.*?</a>','',blk,flags=re.S)
    vs=[cl(v) for v in re.findall(r'<div class="verse[^"]*">(.*?)</div>',blk,re.S)]
    ps=[cl(p) for p in re.findall(r'<p[^>]*>(.*?)</p>',blk,re.S)]
    ps=[p for p in ps if p]
    if vs: ps.append('<br/>'.join(vs))
    N[k]='<p>'+'</p><p>'.join(ps)
    H=H[:i]+H[j:]
end=min([i for i in [H.find('>TABLE</h'),H.find('<footer'),H.find('*** END OF')] if i>0])
H=H[:end]
H=H[:H.rfind('<h')] if H.rstrip().endswith('<h3') else H
tok=re.compile(r'<h([1-4])[^>]*>(.*?)</h\1>|<div class="poem">(.*?)</div>\s*</div>|<p([^>]*)>(.*?)</p>|<div class="poetry">((?:\s*<div class="verse[^"]*">.*?</div>)+)\s*</div>|<div class="(sign|ind|date)">(.*?)</div>',re.S)
ROM=re.compile(r'^([IVXLC]+)\.?$')
def rom2int(r):
    v={'I':1,'V':5,'X':10,'L':50,'C':100};t=0
    for i,c in enumerate(r):
        n=v[c]; t+= -n if i+1<len(r) and v[r[i+1]]>n else n
    return t
def int2rom(n):
    out=''
    for v,s in [(100,'C'),(90,'XC'),(50,'L'),(40,'XL'),(10,'X'),(9,'IX'),(5,'V'),(4,'IV'),(1,'I')]:
        while n>=v: out+=s;n-=v
    return out
chaps=[];cur=None;pend=None;started=False
for m in tok.finditer(H):
    if m.group(1):
        t=re.sub(r'<br\s*/?>','|',m.group(2)); t=cl(t)
        parts=[x.strip() for x in t.split('|') if x.strip()]
        if not parts: continue
        first=parts[0].split(' ',1)
        if ROM.match(parts[0]) or (ROM.match(first[0]) and len(first)>1 and first[1].isupper()):
            r=ROM.match(first[0]).group(1) if not ROM.match(parts[0]) else ROM.match(parts[0]).group(1)
            title=' '.join(parts[1:]) if ROM.match(parts[0]) else first[1]+' '+' '.join(parts[1:])
            cur={'n':rom2int(r)+OFF,'t':title.strip(),'b':[]}; chaps.append(cur); started=True
            pend= None if title.strip() else cur
        elif pend is not None:
            pend['t']=t.replace('|',' '); pend=None
        elif t.upper().startswith('AVANT-PROPOS'):
            cur={'n':0,'t':'Avant-propos','b':[],'fm':1}; chaps.append(cur); started=True
        elif t.upper().startswith('NOTE') and started:
            cur={'n':-1,'t':'Note','b':[],'bm':1}; chaps.append(cur)
        continue
    if not started or cur is None: continue
    if m.group(6) is not None:
        vs=[cl(v) for v in re.findall(r'<div class="verse[^"]*">(.*?)</div>',m.group(6),re.S)]
        cur['b'].append('<p class="bb-verse">%s</p>'%'<br/>'.join(vs)); continue
    if m.group(7) is not None:
        ls=[cl(x) for x in re.split(r'<br\s*/?>',m.group(8))]
        cur['b'].append('<p class="%s">%s</p>'%('bb-dateline' if m.group(7)=='date' else 'bb-sign','<br/>'.join(x for x in ls if x))); continue
    if m.group(3) is not None:
        ls=[(a,cl(x)) for a,x in re.findall(r'<p([^>]*)>(.*?)</p>',m.group(3),re.S)]
        ls=[(a,x) for a,x in ls if x]
        if len(ls)==1:
            a,x=ls[0]
            cls='bb-dateline' if re.search(r'\d{3,4}',x) else 'bb-sign'
            cur['b'].append('<p class="%s">%s</p>'%(cls,x))
        elif ls: cur['b'].append('<p class="bb-verse">%s</p>'%'<br/>'.join(x for a,x in ls))
        continue
    a,x=m.group(4),cl(m.group(5))
    if not x: continue
    if 'mid' in a: cur['b'].append('<p class="bb-center">%s</p>'%x)
    elif re.search(r'class="i(1\d|2\d)"',a): cur['b'].append('<p class="bb-sign">%s</p>'%x)
    else: cur['b'].append('<p>%s</p>'%x)
for c in chaps:
    if c['t'].startswith('LA MARSEILLAISE'): c['n']=136
    c['t']=re.sub(r'\s+',' ',c['t'])
TT=json.load(open('/home/user/W/tools/sf_titles.json'))
# proper-noun set for sentence-casing titles
body=' '.join(' '.join(c['b']) for c in chaps)
STOP={'Le','La','Les','Un','Une','Des','De','Du','Et','Ou','Où','En','Au','Aux','Il','Elle','Ce','Ces','Son','Sa','Ses','Que','Qui','Mais','Pour','Par','Dans','Sur','Ne','Se','On','Nous','Vous','Ils','Je','Tu','Lui','Leur','Mon','Ma','Mes','Comme','Quand','Si','Plus','Tout','Toute','Tous','Cette','Cet','Est','Était','Avec','Sans','Après','Avant','Enfin','Alors','Puis','Oui','Non','Ah','Oh','Eh'}
caps=set(w for w in re.findall(r'(?<=[a-zà-ü,;] )([A-ZÀ-Ý][a-zà-ÿ’\-]+)',body))
def sc(t):
    if not t.isupper(): return t
    t=t.rstrip('.').lower(); ws=t.split(' ')
    out=[]
    for i,w in enumerate(ws):
        pre=''
        m2=re.match(r'^(l’|d’|qu’)(.*)$',w)
        if m2: pre,w=m2.group(1),m2.group(2)
        W=w[:1].upper()+w[1:]
        if W in caps and W not in STOP: w=W
        out.append(pre+w)
    s=' '.join(out); return s[:1].upper()+s[1:]
HD='''<?xml version="1.0" encoding="utf-8"?>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" lang="fr-FR" xml:lang="fr-FR">
<head><title>{t}</title></head>
<body epub:type="{bt}">
<section id="{id}" epub:type="{st}" role="{r}">
'''
E='\n</section>\n</body>\n</html>\n'
os.makedirs('src/text',exist_ok=True)
spine=[];toc=[]
for c in chaps:
    if c.get('fm'): fn='avant-propos.xhtml'; title='Avant-propos'; head='<h2>Avant-propos</h2>'; k=('frontmatter','preface','doc-preface')
    elif c.get('bm'): fn='note.xhtml'; title='Note'; head='<h2>Note</h2>'; k=('backmatter','appendix','doc-appendix')
    else:
        r=int2rom(c['n']); t=TT.get(str(c['n'])) or sc(c['t']); fn='chap-%03d.xhtml'%c['n']; title='%s. %s'%(r,t)
        head='<hgroup>\n<h2 epub:type="ordinal">%s</h2>\n<p epub:type="title">%s</p>\n</hgroup>'%(r,t); k=('bodymatter','chapter','doc-chapter')
    open('src/text/'+fn,'w').write(HD.format(t=re.sub(r"<[^>]+>","",title),id=fn[:-6],bt=k[0],st=k[1],r=k[2])+head+'\n'+'\n'.join(c['b'])+E)
    spine.append(fn); toc.append({'t':title,'h':'text/'+fn,'c':[]})
json.dump(N,open('notes.json','w'),ensure_ascii=False,indent=1)
json.dump(spine,open('src/spine.json','w')); json.dump(toc,open('src/toc.json','w'),ensure_ascii=False)
print(T,len(spine),'notes',len(N),toc[0]['t'],'…',toc[-1]['t'], sum(len(c['b']) for c in chaps))
