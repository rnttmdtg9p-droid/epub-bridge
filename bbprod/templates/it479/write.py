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
SKIP={'ill-front.jpg','ill-056b2.jpg'}
def txt(s): return H.escape(re.sub(r'\s+',' ',s),quote=False).replace("'",'’')
def inner(e):
    out=[txt(e.text or '')]
    for c in e:
        cl=c.get('class') or ''
        if c.tag=='a' and 'tag' in cl.split():
            out.append('@@N'+c.get('href').lstrip('#note')+'@@')
        elif c.tag=='a' and 'tagtitle' in cl: pass
        elif c.tag in ('i','em'): out.append('<i>'+inner(c)+'</i>')
        elif c.tag=='span' and 'smcap' in cl: out.append('<span class="bb-sc">'+inner(c)+'</span>')
        elif c.tag=='br': out.append('<br/>')
        elif c.tag in ('a','span','b','sup'): out.append(inner(c))
        else: raise Exception(c.tag)
        out.append(txt(c.tail or ''))
    return ''.join(out)
def clean(s):
    s=re.sub(r'\s*—\s*',' — ',s); s=re.sub(r'\s+',' ',s).strip(); s=re.sub(r'^— ','— ',s); s=re.sub(r'(«|\(|“) — ',r'\1— ',s)
    return s.replace('„','”')
notes={}
for fn in body.xpath('.//div[@class="footnote"]'):
    p=fn.find('p'); lab=p.find('span'); k=fn.get('id')[4:]
    tail=lab.tail or ''; p.remove(lab); p.text=(p.text or '')+tail
    notes[k]='<p>'+clean(inner(p))+'</p>'
parts=[]; part=None; cur=None; ded=None; pend=[]; on=False; prologue=None; extra_note=None
def newch(title):
    global cur, pend, extra_note
    cur={'t':title,'b':[]}
    cur['b'].extend(pend); pend.clear()
    return cur
def fig(e):
    img=e.find('.//img'); fn=img.get('src').split('/')[-1]
    if fn in SKIP: return None
    cap=e.find('figcaption'); alt=clean(re.sub('<[^>]+>','',inner(cap))) if cap is not None else 'Illustrazione dell’edizione del 1911'
    return f'<figure class="bb-orig"><img src="../images/{fn}" alt="{H.escape(alt.replace("<br/>"," "),quote=True)}"/></figure>'
def block(e, dest):
    cl=e.get('class') or ''
    if e.tag=='p':
        s=clean(inner(e))
        if not s: return
        if 'indr' in cl: dest.append(f'<p class="bb-signature">{s}</p>')
        elif 'indl' in cl: dest.append(f'<p class="bb-noindent">{s}</p>')
        else: dest.append(f'<p>{s}</p>')
    elif e.tag=='hr': dest.append('<hr class="bb-break"/>')
    elif e.tag=='figure':
        f=fig(e)
        if f: dest.append(f)
    elif e.tag=='div' and 'poem' in cl:
        L=[clean(inner(x)) for x in e.iter('p')]
        dest.append('<div class="bb-poem"><p class="bb-verse">'+'<br/>'.join(L)+'</p></div>')
    elif e.tag=='div' and 'blockquote' in cl:
        sub=[]; [block(x,sub) for x in e]
        dest.append('<blockquote class="bb-quote">'+''.join(sub)+'</blockquote>')
    elif e.tag=='div' and 'blockr' in cl:
        sub=[]; [block(x,sub) for x in e]
        dest.append('<div class="bb-epigraph" epub:type="epigraph">'+''.join(sub)+'</div>')
    else: raise Exception(e.tag+' '+cl)
B=[]
def walk(e):
    for c in e:
        cl=c.get('class') or ''
        if c.tag in ('h1','h2','h3','p','hr','figure'): B.append(c); continue
        if c.tag=='div' and any(k in cl for k in ('poem','blockquote','blockr','blockded')): B.append(c); continue
        if c.tag=='div' and any(k in cl for k in ('pg-boilerplate','titlepage','verso','somm','booktitle','footnote','opere','indice','tnote')): continue
        if c.tag in ('div','section'): walk(c)
walk(body)
for e in B:
    cl=e.get('class') or ''
    if e.tag=='div' and 'blockded' in cl:
        ded=clean(inner(e.find('p'))); on=True; continue
    if not on: continue
    if e.tag in ('h1',): continue
    t=clean(e.text_content())
    if e.tag=='h2':
        if t.startswith('INDICE') or t.startswith('NOTE'): break
        if t=='IL VIANDANTE.': prologue=newch('Il viandante'); prologue['b'].append('<figure class="bb-orig"><img src="../images/ill-0-004.jpg" alt="El-Djem. L’Anfiteatro."/></figure>'); continue
        tt=t.rstrip('.'); tt=tt[0]+tt[1:].lower().replace('’oriente','’Oriente').replace('asia minore','Asia Minore').replace('ulissidi','Ulissidi').replace('minoica','minoica')
        part={'t':tt,'pre':[],'ch':[]}; parts.append(part); cur=None; continue
    if e.tag=='h3':
        raw=clean(re.sub('<[^>]+>','',inner(e)))
        raw=re.sub(r'^[A-ZÀÈÉÌÒÙ’ ]{6,}\.\s*','',raw).rstrip('.')
        part['ch'].append(newch(raw))
        if e.find('.//a[@class="tagtitle pginternal"]') is not None: cur['note']='3'
        continue
    if part is not None and cur is None:
        if e.tag=='div' and 'blockr' in cl: block(e,part['pre']); continue
        if e.tag=='figure':
            f=fig(e)
            if f: pend.append(f)
            continue
    if cur is None and part is not None and e.tag in ('p','div','hr') and clean(e.text_content()):
        part['ch'].append(newch(part['t']))
    if cur is None:
        print('SKIPPED',part and part['t'],len(part['ch']) if part else -1,e.tag,clean(e.text_content())[:80]); continue
    block(e,cur['b'])
    if cur.get('note') and e.tag=='p' and cur['b'] and cur['b'][-1].startswith('<p>'):
        cur['b'][-1]=cur['b'][-1][:-4]+'@@N3@@</p>'; cur['note']=None
shutil.rmtree('src',ignore_errors=True); os.makedirs('src/text'); os.makedirs('src/css'); os.makedirs('src/images')
for f in os.listdir('images'):
    if f not in SKIP: shutil.copy('images/'+f,'src/images/'+f)
PH='<?xml version="1.0" encoding="utf-8"?>\n<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" epub:prefix="z3998: http://www.daisy.org/z3998/2012/vocab/structure/" lang="it-IT" xml:lang="it-IT">\n<head><title>{t}</title></head>\n<body epub:type="bodymatter">\n<section id="part-{n}" epub:type="part" role="doc-part">\n<h2>{t}</h2>\n{e}\n</section>\n</body>\n</html>\n'
spine=[];toc=[];cn=0
db='<section id="dedication" epub:type="dedication" role="doc-dedication">\n'+f'<p class="bb-dedtext">{ded}</p>'+'\n</section>'
x=HDR.format(t='Dedica',b=db); etree.fromstring(x.encode()); open('src/text/dedication.xhtml','w').write(x); spine.append('dedication.xhtml'); toc.append({'t':'Dedica','h':'text/dedication.xhtml','c':[]})
def wch(c,ent):
    global cn
    cn+=1; ff=f'chapter-{cn:02d}.xhtml'
    b=f'<section id="chapter-{cn:02d}" epub:type="chapter" role="doc-chapter">\n<h2 epub:type="title">{c["t"]}</h2>\n'+'\n'.join(c['b'])+'\n</section>'
    x=HDR.format(t=re.sub('<[^>]+>','',c['t']),b=b); etree.fromstring(x.replace('@@','').encode()); open('src/text/'+ff,'w').write(x); spine.append(ff); ent.append({'t':re.sub('<[^>]+>','',c['t']),'h':'text/'+ff,'c':[]})
wch(prologue,toc)
for i,p in enumerate(parts,1):
    pf=f'part-{i}.xhtml'; x=PH.format(t=p['t'],n=i,e='\n'.join(p['pre'])); etree.fromstring(x.encode()); open('src/text/'+pf,'w').write(x); spine.append(pf)
    ent={'t':p['t'],'h':'text/'+pf,'c':[]}; toc.append(ent)
    for c in p['ch']: wch(c,ent['c'])
json.dump(spine,open('src/spine.json','w'),indent=1); json.dump(toc,open('src/toc.json','w'),indent=1,ensure_ascii=False)
json.dump(notes,open('notes.json','w'),ensure_ascii=False,indent=0)
open('src/lang','w').write('it-IT'); shutil.copy('../../tools/core.css','src/css/core.css')
open('src/css/local.css','w').write('figure.bb-orig{margin:1em auto;text-align:center;page-break-inside:avoid}\nfigure.bb-orig img{max-width:100%;height:auto}\np.bb-signature{text-align:right;text-indent:0}\np.bb-noindent{text-indent:0}\np.bb-dedtext{text-indent:0;text-align:center;font-style:italic;margin-top:25%}\nhr.bb-break{border:0;margin:1.2em auto;text-align:center;height:1.2em}\nhr.bb-break:after{content:"*";letter-spacing:.3em}\ndiv.bb-poem{margin:1em 0}\np.bb-verse{text-indent:0;margin:0 0 .6em 2em;text-align:left;font-style:italic}\nblockquote.bb-quote{margin:1em 5%}\ndiv.bb-epigraph{margin:2em 10% 1em 15%;font-style:italic}\ndiv.bb-epigraph p{text-indent:0;text-align:left}\ndiv.bb-epigraph p.bb-signature{text-align:right;font-style:normal}\n')
print(len(spine),len(notes),sum(x.count('bb-orig') for x in [open('src/text/'+f).read() for f in spine]))
for t in toc: print(t['t'],len(t['c']),[c['t'] for c in t['c']][:4])
