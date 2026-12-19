import re,json,os,shutil,html as H
from lxml import etree, html as LH
exec(open('../../tools/hdr.py').read()); HDR=HDR.replace('en-GB','it-IT')
doc=LH.fromstring(open('dl/pg.html',encoding='utf-8').read())
body=doc.find('body')
for pn in body.xpath('.//span[@class="pagenum"]'):
    t=pn.tail; par=pn.getparent(); pr=pn.getprevious()
    if pr is not None: pr.tail=(pr.tail or '')+(t or '')
    else: par.text=(par.text or '')+(t or '')
    par.remove(pn)
def txt(s): return H.escape(re.sub(r'\s+',' ',s),quote=False).replace("'",'’')
def inner(e):
    out=[txt(e.text or '')]
    for c in e:
        cl=c.get('class') or ''
        if c.tag in ('i','em'): out.append('<i>'+inner(c)+'</i>')
        elif c.tag=='span' and 'smcap' in cl: out.append('<span class="bb-sc">'+inner(c)+'</span>')
        elif c.tag=='br': out.append('<br/>')
        elif c.tag in ('a','span','b','sup'): out.append(inner(c))
        else: raise Exception(c.tag)
        out.append(txt(c.tail or ''))
    return ''.join(out)
def clean(s):
    s=re.sub(r'\s*—\s*',' — ',s); s=re.sub(r'\s+',' ',s).strip(); s=re.sub(r'^— ','— ',s); s=re.sub(r'(«|\(|“) — ',r'\1— ',s); return s
B=[]
def walk(e):
    for c in e:
        cl=c.get('class') or ''
        if c.tag in ('h1','h2','h3','p','hr'): B.append(c); continue
        if c.tag=='div' and 'figcenter' in cl: B.append(c); continue
        if c.tag=='div' and ('pg-boilerplate' in cl or 'titlepage' in cl or 'verso' in cl or 'somm' in cl or 'booktitle' in cl): continue
        if c.tag in ('div','section'): walk(c)
walk(body)
TIT={'GLI AMICI DI COLLEGIO.':('Gli amici di collegio',None),'CAMILLA. RACCONTO.':('Camilla','Racconto'),'FURIO.':('Furio',None),'UN GRAN GIORNO.':('Un gran giorno',None),'ALBERTO.':('Alberto',None),'FORTEZZA.':('Fortezza',None),'LA CASA PATERNA. DALLE MEMORIE DI WILELM VAN MINDEN.':('La casa paterna','Dalle memorie di Wilelm van Minden')}
stories=[]; story=None; cur=None; ded=[]; on=False; pendfig=[]
for e in B:
    t=clean(e.text_content())
    cl=e.get('class') or ''
    if e.tag=='p' and 'title' in cl and t.startswith('A GONZALO'): on='ded'; ded.append(('t','A Gonzalo Segovia y Ardizone')); continue
    if not on: continue
    if e.tag=='h2':
        if t.startswith('INDICE'): break
        tt,sub=TIT[t]; story={'t':tt,'s':sub,'ch':[]}; stories.append(story); cur=None; on='story'; continue
    if on=='ded':
        if e.tag=='p':
            s=clean(inner(e))
            if 'indl' in cl or 'indr' in cl: ded.append(('s',s))
            elif s: ded.append(('p',s))
        continue
    if e.tag=='div':
        fn=e.find('.//img').get('src').split('/')[-1]; pendfig.append(fn); continue
    if e.tag=='h3':
        cur={'r':t.rstrip('.'),'b':[]}; story['ch'].append(cur)
        for fn in pendfig: cur['b'].append(f'<figure class="bb-orig"><img src="../images/{fn}" alt="Disegno di Vespasiano Bignami per l’edizione del 1884"/></figure>')
        pendfig=[]; continue
    if e.tag=='p' and not clean(inner(e)): continue
    if cur is None:
        cur={'r':None,'b':[]}; story['ch'].append(cur)
        for fn in pendfig: cur['b'].append(f'<figure class="bb-orig"><img src="../images/{fn}" alt="Disegno di Vespasiano Bignami per l’edizione del 1884"/></figure>')
        pendfig=[]
    if e.tag=='hr':
        if 'tbs' in cl: cur['b'].append('<hr class="bb-break"/>')
        continue
    if e.tag=='p':
        s=clean(inner(e))
        if not s: continue
        if 'indr' in cl or 'indl' in cl: cur['b'].append(f'<p class="bb-signature">{s}</p>'); continue
        cur['b'].append(f'<p>{s}</p>')
shutil.rmtree('src',ignore_errors=True); os.makedirs('src/text'); os.makedirs('src/css'); shutil.copytree('images','src/images')
PH='<?xml version="1.0" encoding="utf-8"?>\n<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" epub:prefix="z3998: http://www.daisy.org/z3998/2012/vocab/structure/" lang="it-IT" xml:lang="it-IT">\n<head><title>{t}</title></head>\n<body epub:type="bodymatter">\n<section id="part-{n}" epub:type="part" role="doc-part">\n{h}\n</section>\n</body>\n</html>\n'
spine=[];toc=[];cn=0;pn=0
# dedication
db='<section id="dedication" epub:type="dedication" role="doc-dedication">\n'+'\n'.join(f'<p class="bb-dedication">{s}</p>' if k=='t' else (f'<p class="bb-signature">{s}</p>' if k=='s' else f'<p class="bb-dedtext">{s}</p>') for k,s in ded)+'\n</section>'
x=HDR.format(t='Dedica',b=db); etree.fromstring(x.encode()); open('src/text/dedication.xhtml','w').write(x); spine.append('dedication.xhtml'); toc.append({'t':'Dedica','h':'text/dedication.xhtml','c':[]})
for st in stories:
    multi=len(st['ch'])>1
    if multi:
        pn+=1; pf=f'part-{pn}.xhtml'
        h=f'<hgroup>\n<h2>{st["t"]}</h2>\n<p class="bb-part-sub">{st["s"]}</p>\n</hgroup>' if st['s'] else f'<h2>{st["t"]}</h2>'
        open('src/text/'+pf,'w').write(PH.format(t=st['t'],n=pn,h=h)); spine.append(pf); ent={'t':st['t'],'h':'text/'+pf,'c':[]}; toc.append(ent)
        for c in st['ch']:
            cn+=1; ff=f'chapter-{cn:02d}.xhtml'
            b=f'<section id="chapter-{cn:02d}" epub:type="chapter" role="doc-chapter">\n<h2 epub:type="ordinal z3998:roman">{c["r"]}</h2>\n'+'\n'.join(c['b'])+'\n</section>'
            x=HDR.format(t=f'{st["t"]}, {c["r"]}',b=b); etree.fromstring(x.encode()); open('src/text/'+ff,'w').write(x); spine.append(ff); ent['c'].append({'t':c['r'],'h':'text/'+ff,'c':[]})
    else:
        cn+=1; ff=f'chapter-{cn:02d}.xhtml'; c=st['ch'][0]
        hh=f'<hgroup>\n<h2 epub:type="title">{st["t"]}</h2>\n<p epub:type="subtitle">{st["s"]}</p>\n</hgroup>' if st['s'] else f'<h2 epub:type="title">{st["t"]}</h2>'
        b=f'<section id="chapter-{cn:02d}" epub:type="chapter" role="doc-chapter">\n{hh}\n'+'\n'.join(c['b'])+'\n</section>'
        x=HDR.format(t=st['t'],b=b); etree.fromstring(x.encode()); open('src/text/'+ff,'w').write(x); spine.append(ff); toc.append({'t':st['t'],'h':'text/'+ff,'c':[]})
json.dump(spine,open('src/spine.json','w'),indent=1); json.dump(toc,open('src/toc.json','w'),indent=1,ensure_ascii=False)
open('src/lang','w').write('it-IT'); shutil.copy('../../tools/core.css','src/css/core.css')
open('src/css/local.css','w').write('figure.bb-orig{margin:1em auto;text-align:center;page-break-inside:avoid}\nfigure.bb-orig img{max-width:100%;height:auto}\np.bb-part-sub{text-indent:0;text-align:center;font-style:italic;margin-top:0.8em}\np.bb-signature{text-align:right;text-indent:0}\np.bb-dedication{text-align:center;text-indent:0;font-style:italic;margin-top:25%;margin-bottom:1.5em}\np.bb-dedtext{text-indent:0;text-align:center;font-style:italic}\nhr.bb-break{border:0;margin:1.2em auto;text-align:center;height:1.2em}\nhr.bb-break:after{content:"*";letter-spacing:.3em}\n')
print(len(spine),sum(len(re.sub('<[^>]+>',' ',' '.join(c['b'])).split()) for s in stories for c in s['ch']))
for t in toc: print(t['t'],len(t['c']))
print(ded)
