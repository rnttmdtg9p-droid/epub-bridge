"""pgnov_it.py DIR  -- PG Italian novel HTML (one or more volumes) -> DIR/src + notes.json
cfg DIR/cfg.json: {"vols":["pg/v1/x.html",...], "chap_re":"^(CAPITOLO|EPILOGO|PROLOGO)", "cont_re":"^CONTINUAZIONE",
  "front": [["re","file","Title","typ"]], "skip_re": "...", "fix": {"cap-01.xhtml":[["a","b"]]}, "plates":[...], "keep_imgs":false}"""
import sys,re,json,html,os,shutil,collections
from lxml import html as LH, etree
D=sys.argv[1]; os.chdir(D)
C=json.load(open('cfg.json'))
exec(open('/home/user/W/tools/hdr.py').read()); HDR=HDR.replace('en-GB','it-IT')
def rom(n):
    v=[(1000,'M'),(900,'CM'),(500,'D'),(400,'CD'),(100,'C'),(90,'XC'),(50,'L'),(40,'XL'),(10,'X'),(9,'IX'),(5,'V'),(4,'IV'),(1,'I')];r=''
    for a,b in v:
        while n>=a: r+=b;n-=a
    return r
V=0
def txt(s): return html.escape(s.replace("'",'’'),False)
def inner(e):
    o=txt(e.text or '')
    for c in e:
        cl=c.get('class') or ''
        if c.tag=='span' and 'pagenum' in cl: pass
        elif c.tag=='a' and ('tag' in cl or 'fnanchor' in cl):
            n=re.search(r'(?:note|Footnote_)([\w]+)',c.get('href')).group(1); o+='@@Nv%d_%s@@'%(V,n)
        elif c.tag in ('i','em'): o+='<i>'+inner(c)+'</i>'
        elif c.tag in ('b','strong'): o+='<b>'+inner(c)+'</b>'
        elif c.tag=='br': o+='<br/>'
        elif c.tag=='sup': o+='<sup>'+inner(c)+'</sup>'
        elif c.tag=='span' and ('smcap' in cl or 'scp' in cl):
            s=inner(c); o+= s.title() if s.isupper() else s
        elif c.tag=='img': pass
        else: o+=inner(c)
        o+=txt(c.tail or '')
    return o
def norm(s):
    s=re.sub(r'\s+',' ',s).strip(); s=re.sub(r'\s*<br/>\s*','<br/>',s); s=re.sub(r'^(<br/>)+|(<br/>)+$','',s)
    s=s.replace('<i></i>','')
    return s
CH=re.compile(C.get('chap_re',r'^(CAPITOLO|EPILOGO|PROLOGO|CONCLUSIONE)'))
CONT=re.compile(C.get('cont_re',r'^CONTINUAZIONE'))
SKIP=re.compile(C.get('skip_re',r'^FINE DEL (PRIMO|SECONDO|TERZO|QUARTO|QUINTO|SESTO) VOLUME|^FINE DEL VOL'))
units=[]; cur=None; notes={}; words=collections.Counter()
def poem(e):
    st=e.xpath('.//div[contains(@class,"stanza")]') or [e]
    out=[]
    for s in st:
        L=[norm(inner(p)) for p in s.iter('p')]; L=[l for l in L if l]
        if L: out.append('<p>%s</p>'%'<br/>'.join(L))
    return '<blockquote class="bb-verse-q">%s</blockquote>'%''.join(out) if out else ''
def walk(e):
    global cur
    cl=e.get('class') or ''
    if e.tag in ('header','footer') or cl in ('tnote','somm','footnotes','booktitle','titlepage','verso','transnote') or 'footnotes' in cl: return
    if e.tag=='table' : return
    h=e.find('h2') if e.tag=='div' else (e if e.tag=='h2' else None)
    if e.tag=='div' and 'chapter' in cl or e.tag=='h2':
        if h is None:
            for c in e: walk(c)
            return
        sm=h.find('.//span[@class="smaller"]'); title=''
        if sm is not None: title=norm(inner(sm)); sm.getparent().remove(sm)
        head=re.sub(r'\s+',' ',h.text_content()).strip()
        if CONT.search(head): pass
        elif CH.search(head) or C.get('any_h2'):
            if not title and '<br' not in head:
                m=re.match(r'^((?:CAPITOLO|CAP\.)\s+[IVXLC]+\.?)\s*(.*)$',head)
                if m and m.group(2): head,title=m.group(1),m.group(2)
            cur={'head':head,'title':title,'body':[]}; units.append(cur)
        elif re.search(r'INDICE|NOTE', head): cur=None; return
        else:
            cur={'head':head,'title':title,'body':[],'front':True}; units.append(cur)
        if e.tag=='div':
            for c in e:
                if c is not h: walk(c)
        return
    if cur is None: return
    if e.tag=='div' and ('poem' in cl):
        x=poem(e)
        if x: cur['body'].append(x)
        return
    if e.tag=='div' and ('blockquote' in cl or 'letter' in cl) or e.tag=='blockquote':
        ps=[norm(inner(p)) for p in e.iter('p')]; ps=[p for p in ps if p]
        if ps: cur['body'].append('<blockquote class="bb-letter">%s</blockquote>'%''.join('<p>%s</p>'%p for p in ps))
        return
    if e.tag=='div' and ('figcenter' in cl or 'figure' in cl): return
    if e.tag=='p':
        t=norm(inner(e))
        if not t or SKIP.search(re.sub('<[^>]+>','',t)): return
        k={'indl':' class="bb-salute"','indr':' class="bb-sign"','center':' class="bb-center"'}.get(cl.split(' ')[0] if cl else '', '')
        if 'center' in cl and not k: k=' class="bb-center"'
        cur['body'].append('<p%s>%s</p>'%(k,t))
        for w in re.findall(r'\b\w+\b',re.sub('<[^>]+>','',t)): words[w]+=1
        return
    if e.tag=='div':
        for c in e: walk(c)
for V,f in enumerate(C['vols'],1):
    d=LH.fromstring(open(f,encoding='utf-8').read()); cur=None
    for e in d.find('body'): walk(e)
    for fn in d.xpath('//div[contains(@class,"footnote")][@id]'):
        n=re.search(r'(?:note|Footnote_)([\w]+)',fn.get('id')).group(1)
        for s in fn.xpath('.//span[@class="label"]'):
            tl=s.tail or ''; p=s.getparent(); prev=s.getprevious()
            if prev is not None: prev.tail=(prev.tail or '')+tl
            else: p.text=(p.text or '')+tl
            p.remove(s)
        for a in fn.xpath('.//a[contains(@href,"#tag") or contains(@href,"FNanchor")]'):
            tl=a.tail or ''; p=a.getparent(); prev=a.getprevious()
            if prev is not None: prev.tail=(prev.tail or '')+tl
            else: p.text=(p.text or '')+tl
            p.remove(a)
        ps=[norm(inner(p)) for p in fn.iter('p')] or [norm(inner(fn))]
        notes['v%d_%s'%(V,n)]='</p><p>'.join(p for p in ps if p)
def sent(t):
    t=html.unescape(re.sub('<[^>]+>','',t)).strip().rstrip('.')
    if not t.isupper(): return t
    out=[]
    for i,w in enumerate(re.split(r'(\W+)',t.lower())):
        if not re.match(r'\w',w): out.append(w); continue
        cap=w[:1].upper()+w[1:]
        if words[cap]>words[w] or (i==0): out.append(cap)
        else: out.append(w)
    s=''.join(out); s=re.sub(r'([’\'])(\w)',lambda m:m.group(1)+m.group(2).upper() if words[m.group(2).upper()+'x'] else m.group(0),s)
    for a,b in C.get('title_fix',{}).items(): s=s.replace(a,b)
    return s[:1].upper()+s[1:]
shutil.rmtree('src',ignore_errors=True); os.makedirs('src/text'); os.makedirs('src/css'); os.makedirs('src/images')
spine=[];toc=[]; cn=0; PL=C.get('plates',[]); nf=0
def W(fn,t,body,typ,role,tt):
    x=HDR.format(t=html.escape(tt,False),b='<section id="%s" epub:type="%s" role="%s">\n%s\n</section>'%(fn[:-6],typ,role,body))
    etree.fromstring(x.encode()); open('src/text/'+fn,'w').write(x); spine.append(fn); toc.append({'t':tt,'h':'text/'+fn,'c':[]})
for u in units:
    body=u['body']
    if not body: continue
    for pl in PL:
        if pl['key'] in '\n'.join(body):
            idx=next(i for i,b in enumerate(body) if pl['key'] in b)
            body.insert(idx+1,'<figure class="bb-orig"><img src="../images/%s.jpg" alt="%s"/></figure>'%(pl['img'],html.escape(pl['alt']))); nf+=1
    hd=u['head']
    if u.get('front'):
        t=sent(hd); fn=re.sub(r'\W+','-',t.lower()).strip('-')[:30]+'.xhtml'
        W(fn,t,'<h2>%s</h2>\n%s'%(html.escape(t,False),'\n'.join(body)),'preface','doc-preface',t); continue
    m=re.match(r'^(?:CAPITOLO|CAP\.)\s+([IVXLC]+|PRIMO|UNICO)',hd) or (C.get('bare_roman') and re.match(r'^([IVXLC]+)\.?$',hd))
    if m:
        cn+=1; R=rom(cn); title=sent(u['title']) if u['title'] else ''
        h='<hgroup>\n<h2 epub:type="ordinal z3998:roman">%s</h2>\n<p epub:type="title">%s</p>\n</hgroup>'%(R,html.escape(title,False)) if title else '<h2 epub:type="ordinal z3998:roman">%s</h2>'%R
        W('cap-%03d.xhtml'%cn,R,h+'\n'+'\n'.join(body),'chapter','doc-chapter','%s. %s'%(R,title) if title else 'Capitolo '+R)
    else:
        t=sent(hd); title=sent(u['title']) if u['title'] else ''
        fn=re.sub(r'\W+','-',t.lower()).strip('-')[:30]+'.xhtml'
        h='<hgroup>\n<h2>%s</h2>\n<p epub:type="title">%s</p>\n</hgroup>'%(t,html.escape(title,False)) if title else '<h2>%s</h2>'%t
        W(fn,t,h+'\n'+'\n'.join(body),'epilogue' if 'pilog' in t else 'chapter','doc-epilogue' if 'pilog' in t else 'doc-chapter',t+('. '+title if title else ''))
for f,L in C.get('fix',{}).items():
    p='src/text/'+f; x=open(p).read()
    for a,b in L:
        assert a in x,(f,a); x=x.replace(a,b)
    open(p,'w').write(x)
json.dump(notes,open('notes.json','w'),ensure_ascii=False,indent=1)
json.dump(spine,open('src/spine.json','w'),indent=1); json.dump(toc,open('src/toc.json','w'),indent=1,ensure_ascii=False)
open('src/lang','w').write('it-IT'); shutil.copy('/home/user/W/tools/core.css','src/css/core.css')
open('src/css/local.css','w').write('''figure.bb-orig{margin:1.25em auto;text-align:center;page-break-inside:avoid;break-inside:avoid;text-indent:0}
figure.bb-orig img{max-width:100%;max-height:80vh;height:auto}
blockquote.bb-verse-q{margin:1em 0 1em 10%}
blockquote.bb-verse-q p{text-indent:0;margin:0 0 .6em}
blockquote.bb-letter{margin:1em 5%}
blockquote.bb-letter p{text-indent:0;margin:0 0 .5em}
p.bb-salute{text-indent:0}
p.bb-sign{text-align:right;text-indent:0}
p.bb-center{text-align:center;text-indent:0}
''')
print(len(spine),'files',cn,'chapters',len(notes),'notes',nf,'figs')
