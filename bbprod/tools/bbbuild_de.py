"""Boundary Bay German (Deutsche Sammlung) EPUB builder, localised from bbbuild_it.py 2026-12-19.
extra book.json keys: rank (group-position), genre (Impressum line), author_heading ("Über die Autorin").
usage: python3 bbbuild_de.py BOOKDIR OUT.epub
BOOKDIR/book.json keys:
  title, subtitle?, author, author_file_as, isbn, isbn_provisional?, description, author_html, edition_html,
  credits_html, territory?, subjects?, translator?, illustrator?, cover (default cover/cover.jpg),
  source_epub (Standard Ebooks compatible epub)   OR   source_dir (prepared dir with text/*.xhtml, images/, toc.json, lang),
  plates? [{file, doc, after, alt}]  doc = xhtml file name, after = 0-based index of top-level <p> in the doc (-1 = start)
  drop_docs? extra xhtml names to drop; keep_source_images? (default True)
"""
import json,os,re,shutil,zipfile,hashlib,uuid,datetime,html,sys,unicodedata
from lxml import etree
from PIL import Image
T=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TPL=os.path.join(T,'tpl','OEBPS'); TEN=os.path.join(T,'tpl_de')
H=os.path.abspath(sys.argv[1]); OUT=os.path.abspath(sys.argv[2])
M=json.load(open(os.path.join(H,'book.json')))
X='http://www.w3.org/1999/xhtml'; EP='http://www.idpf.org/2007/ops'; NS={'x':X,'epub':EP}
B=os.path.join(H,'epub'); shutil.rmtree(B,ignore_errors=True)
SRC=os.path.join(H,'_src'); shutil.rmtree(SRC,ignore_errors=True)
O=os.path.join(B,'OEBPS')
for x in ['META-INF','OEBPS/text','OEBPS/images','OEBPS/fonts','OEBPS/css']: os.makedirs(os.path.join(B,x))
NOISBN=bool(M.get('no_isbn')) or not M.get('isbn')   # 2027-01-01: new books carry no ISBN; PRN (Mac AGENTS.md) or a PRN request
PRN=M.get('prn')
PY=str(M.get('pub_year','2026'))
ISBN=('' if NOISBN else M['isbn'].replace('-','')); ISBN_H=('' if NOISBN else (M.get('isbn_h') or M['isbn']))
PRN_LINE=(f'PRN prn:book:{PRN}' if PRN else 'Keine ISBN; PRN beantragt')
ISBN_NOTE=' (vorläufig, vor der Veröffentlichung zu ersetzen)' if M.get('isbn_provisional') else ''
BOOK_UUID=str(uuid.uuid5(uuid.NAMESPACE_URL,'boundarybay:es:'+M['title']+':'+M['author']))
NOW=datetime.datetime.now(datetime.UTC).strftime('%Y-%m-%dT%H:%M:%SZ')
TITLE=M['title']; AUTHOR=M['author']; E=lambda s: html.escape(s,quote=True)

# ---------- 1. source ----------
DROP_TYPES={'titlepage','imprint','halftitlepage','colophon','copyright-page','loi','toc'}
DROP_NAMES={'titlepage.xhtml','imprint.xhtml','halftitlepage.xhtml','colophon.xhtml','uncopyright.xhtml','loi.xhtml','toc.xhtml'}|set(M.get('drop_docs',[]))
src_docs=[]; toc_tree=[]; LANG=M.get('lang','de')
if M.get('source_epub'):
    zipfile.ZipFile(os.path.join(H,M['source_epub'])).extractall(SRC)
    S=os.path.join(SRC,'epub'); opf=etree.parse(os.path.join(S,'content.opf'))
    on={'o':'http://www.idpf.org/2007/opf','dc':'http://purl.org/dc/elements/1.1/'}
    LANG=M.get('lang') or opf.findtext('.//dc:language',namespaces=on) or 'en'
    items={i.get('id'):i.get('href') for i in opf.iterfind('.//o:item',on)}
    for ir in opf.iterfind('.//o:itemref',on):
        h=items[ir.get('idref')]
        if h.startswith('text/') and os.path.basename(h) not in DROP_NAMES: src_docs.append(os.path.basename(h))
    # toc
    t=etree.parse(os.path.join(S,'toc.xhtml'))
    nav=[n for n in t.iterfind('.//x:nav',NS) if 'toc' in (n.get('{%s}type'%EP) or '')][0]
    def walk(ol):
        out=[]
        for li in ol.findall('x:li',NS):
            a=li.find('x:a',NS); sub=li.find('x:ol',NS)
            kids=walk(sub) if sub is not None else []
            href=a.get('href') if a is not None else ''
            f=os.path.basename(href.split('#')[0])
            txt=re.sub(r'\s+',' ',''.join(a.itertext())).strip() if a is not None else ''
            if f in DROP_NAMES or (f and f not in src_docs):
                out.extend(kids); continue
            out.append({'t':txt,'h':'text/'+os.path.basename(href),'c':kids})
        return out
    toc_tree=walk(nav.find('x:ol',NS))
    SIMG=os.path.join(S,'images')
else:
    S=os.path.join(H,M['source_dir']); src_docs=json.load(open(os.path.join(S,'spine.json')))
    toc_tree=json.load(open(os.path.join(S,'toc.json'))); SIMG=os.path.join(S,'images')

man=[]; spine=[]
def add(i,h,mt,props=None): man.append((i,h,mt,props))
# fonts + css
for f in sorted(os.listdir(os.path.join(TPL,'fonts'))):
    shutil.copy(os.path.join(TPL,'fonts',f),os.path.join(O,'fonts',f)); add('f-'+re.sub(r'\W','',f.lower()),'fonts/'+f,'font/ttf')
css=open(os.path.join(TPL,'css/bb.css')).read()
css+='''
p.bb-territory { font-family: "Mulish", sans-serif; font-weight: 700; text-indent: 0; color: #8a2d1c; }
.bb-title-subtitle { font-style: italic; font-size: 1em; margin: -1.2em 0 2em; }
ol.bb-contents-list ol { list-style: none; margin: 0.2em 0 0.4em 1.2em; padding: 0; }
a[role="doc-noteref"], a.bb-noteref { font-size: 0.7em; vertical-align: super; line-height: 0; text-decoration: none; }
'''
open(os.path.join(O,'css/bb.css'),'w').write(css); add('css','css/bb.css','text/css')
shutil.copy(os.path.join(TPL,'css/discovery.css'),os.path.join(O,'css/discovery.css')); add('css-disc','css/discovery.css','text/css')
has_src_css=False
if M.get('source_epub') or (M.get('source_dir') and os.path.isdir(os.path.join(H,M['source_dir'],'css'))):
    if not M.get('source_epub'): S=os.path.join(H,M['source_dir'])   # source_dir with css/core.css, css/local.css (added 2026-11-17 for verse)
    for c in ['core.css','local.css']:
        p=os.path.join(S,'css',c)
        if os.path.exists(p):
            t=open(p).read()
            open(os.path.join(O,'css','src-'+c),'w').write(t); add('src-'+c.replace('.','-'),'css/src-'+c,'text/css')
    has_src_css=True
# body-text override so the literary text uses the BB face
open(os.path.join(O,'css/bb-text.css'),'w').write('''@font-face { font-family: "Spectral"; font-weight: 400; font-style: normal; src: url(../fonts/Spectral-Regular.ttf); }
@font-face { font-family: "Spectral"; font-weight: 400; font-style: italic; src: url(../fonts/Spectral-Italic.ttf); }
@font-face { font-family: "Spectral"; font-weight: 600; font-style: normal; src: url(../fonts/Spectral-SemiBold.ttf); }
@font-face { font-family: "Spectral"; font-weight: 300; font-style: normal; src: url(../fonts/Spectral-Light.ttf); }
@font-face { font-family: "Spectral SC"; font-weight: 400; font-style: normal; src: url(../fonts/SpectralSC-Regular.ttf); }
body { font-family: "Spectral", Georgia, serif; line-height: 1.5; }
h1, h2, h3, h4, h5, h6, hgroup p { font-family: "Spectral", Georgia, serif; font-weight: 400; }
figure.bb-figure { margin: 1.25em auto; text-align: center; page-break-inside: avoid; break-inside: avoid; text-indent: 0; }
figure.bb-figure img { max-width: 100%; max-height: 85vh; height: auto; }
h1.article-opening, h1.article-opening span.bb-chapter-title { font-variant: normal; text-transform: none; letter-spacing: normal; font-weight: 300; font-size: 2rem; line-height: 1; margin: 0 0 1rem; text-align: center; }
h1.article-opening span.bb-chapter-title { display: block; margin: 0; }
h1.article-opening.bb-numbered-opening > span.bb-chapter-title.bb-long-chapter-title { font-size: 1rem; line-height: 1.5; }
h1.article-opening > strong.bb-chapter-number { font-variant: normal; }
header.bb-opening-page + p, header.bb-opening-page + p.bb-chapter-argument + p { text-indent: 0; }
/* reflow: no horizontal overflow at 378–400 px and 200% text (QA overflow gate) */
table { max-width: 100%; } td, th { overflow-wrap: anywhere; word-break: break-word; } blockquote { margin-left: 1.5em; margin-right: 1.5em; margin-left: min(2.5em, 6vw); margin-right: min(2.5em, 6vw); } p, li, dd, dt, blockquote { overflow-wrap: break-word; }\n@media (max-width: 34em) { blockquote { display: block !important; margin-left: 1em !important; margin-right: 1em !important; } blockquote > p { display: block !important; white-space: normal !important; border-right: 0 !important; } } pre { white-space: pre-wrap; } img, svg { max-width: 100%; height: auto; }
@media (max-width: 34em) { p span[class^="i"] { padding-left: 2em !important; } figure, figure > div { display: block !important; min-height: 0 !important; } figure div > div { transform: none !important; white-space: normal !important; } figure > span { display: inline-block !important; flex: none !important; } footer { display: block !important; } footer, footer p { margin-left: 0 !important; padding-left: 0 !important; text-indent: 0 !important; max-width: 100%; white-space: normal !important; } table th, table td { padding: .15em .2em !important; } table { font-size: .8em; } blockquote { box-sizing: border-box; max-width: 100%; padding-left: .75em !important; padding-right: .75em !important; } }
/* verse lead: no hanging indent on the drop-cap line */
p.article-lead > span:first-child { text-indent: 0 !important; padding-left: 0 !important; }
''')
add('css-text','css/bb-text.css','text/css')

def img(src,dst,id_,maxw=1600,props=None,q=86):
    im=Image.open(src)
    if im.mode in ('RGBA','LA','P'):
        im=im.convert('RGBA'); bg=Image.new('RGB',im.size,(255,255,255)); bg.paste(im,mask=im.split()[-1]); im=bg
    im=im.convert('RGB') if im.mode!='L' else im
    if im.width>maxw: im=im.resize((maxw,round(im.height*maxw/im.width)),Image.LANCZOS)
    im.save(os.path.join(O,'images',dst),'JPEG',quality=q,optimize=True); add(id_,'images/'+dst,'image/jpeg',props)
shutil.copy(os.path.join(H,M.get('cover','cover/cover.jpg')),os.path.join(O,'images/cover.jpg')); add('cover-image','images/cover.jpg','image/jpeg','cover-image')
shutil.copy(os.path.join(TEN,'images','boundary-bay-logo-preview-hq.png'),os.path.join(O,'images/bb-logo.png')); add('bb-logo','images/bb-logo.png','image/png')
shutil.copy(os.path.join(TEN,'images','jamie-leigh.jpg'),os.path.join(O,'images/jamie-leigh.jpg')); add('jamie-leigh','images/jamie-leigh.jpg','image/jpeg')
if M.get('portrait'): img(os.path.join(H,M['portrait']),'portrait.jpg','portrait',1000)
# source images (old illustrations, ornaments)
if os.path.isdir(SIMG) and M.get('keep_source_images',True):
    for f in sorted(os.listdir(SIMG)):
        if re.match(r'(cover|logo|titlepage)',f): continue
        shutil.copy(os.path.join(SIMG,f),os.path.join(O,'images',f))
        mt={'.png':'image/png','.jpg':'image/jpeg','.jpeg':'image/jpeg','.svg':'image/svg+xml','.gif':'image/gif'}[os.path.splitext(f)[1].lower()]
        add('si-'+re.sub(r'\W','-',f),'images/'+f,mt)
# source fonts referenced by the source CSS (e.g. SE blackletter)
SFONT=os.path.join(os.path.dirname(SIMG),'fonts')
if os.path.isdir(SFONT):
    for f in sorted(os.listdir(SFONT)):
        shutil.copy(os.path.join(SFONT,f),os.path.join(O,'fonts',f))
        mt={'.otf':'font/otf','.ttf':'font/ttf','.woff':'font/woff','.woff2':'font/woff2'}.get(os.path.splitext(f)[1].lower(),'application/octet-stream')
        add('sf-'+re.sub(r'\W','-',f),'fonts/'+f,mt)
# generated plates
PL=M.get('plates',[]); byd={}
for k,p in enumerate(PL,1):
    dst=f'plate-{k:02d}.jpg'; _pw=Image.open(os.path.join(H,p['file'])).size
    # Alex 2026-12-02: generated illustrations (image-model sizes) are packed at 80 % of their resolution
    _gen=p.get('generated', M.get('generated_plates', _pw in {(1024,1536),(1536,1024),(1024,1024)}))
    img(os.path.join(H,p['file']),dst,f'plate{k:02d}',p.get('maxw',round(_pw[0]*0.8) if _gen else 1200),q=M.get('plate_q',82)); byd.setdefault(p['doc'],[]).append((p,dst))

def page(title,body,cls='bb-front',extra_css=''):
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" lang="{LANG}" xml:lang="{LANG}">
<head><meta charset="UTF-8"/><title>{E(title)}</title><link rel="stylesheet" type="text/css" href="../css/bb.css"/>{extra_css}</head>
<body class="{cls}">
{body}
</body>
</html>
'''
def _frontpunct(t):  # German typography: no space before ; : ! ? (catalog strings bring French spacing)
    return re.sub(r'>[^<]+<', lambda m: re.sub(r'[ \u00a0\u202f]+([;:!?])', r'\1', m.group(0)), t)
def doc(id_,fn,content,props=None):
    if fn.startswith(('bb-credits','bb-edition','bb-author','bb-colophon')): content=_frontpunct(content)
    open(os.path.join(O,'text',fn),'w').write(content); add(id_,'text/'+fn,'application/xhtml+xml',props); spine.append(id_)

# ---------- 2. BB front matter ----------
front=[]
doc('bb-cover','bb-cover.xhtml',page('Umschlag',f'<section class="bb-cover" epub:type="cover"><img src="../images/cover.jpg" alt="Umschlag: {E(TITLE)}, von {E(AUTHOR)}. Boundary Bay Classics, Deutsche Sammlung"/></section>','bb-cover-page'))
front.append(('Umschlag','text/bb-cover.xhtml'))
sub=f'<p class="bb-title-subtitle">{M["subtitle"]}</p>\n' if M.get('subtitle') else ''
tr=f'<p class="bb-title-translator">{M.get("translator_prefix","Übersetzt von ")}{E(M["translator"])}</p>\n' if M.get('translator') else ''
if M.get('translator_line'): tr=f'<p class="bb-title-translator">{M["translator_line"]}</p>\n'
il=f'<p class="bb-title-illus">{M["illus_line"]}</p>\n' if M.get('illus_line') else ''
doc('bb-title','bb-title.xhtml',page('Titelseite',f'''<section class="bb-title-page" epub:type="titlepage">
<p class="bb-title-collection">Deutsche Sammlung</p>
<p class="bb-title-author">{E(AUTHOR)}</p>
<h1 class="bb-title-main">{E(TITLE)}</h1>
{sub}{tr}{il}<p class="bb-title-imprint">Boundary Bay Classics</p>
</section>'''))
front.append(('Titelseite','text/bb-title.xhtml'))
terr=f'<p class="bb-territory">{M["territory"]}</p>\n' if M.get('territory') else ''
doc('bb-edition','bb-edition.xhtml',page('Zur Ausgabe',f'''<section class="bb-edition" epub:type="copyright-page">
<h1 class="bb-front-heading" id="edition">Zur Ausgabe</h1>
{terr}{M['edition_html']}
<p>Umschlag, Gestaltung und redaktionelle Beiträge © {PY} Boundary Bay Publishing.</p>
{('<p>'+PRN_LINE+'</p>') if NOISBN else f'''<p>ISBN {ISBN_H}{ISBN_NOTE}</p>'''}
<p>Boundary Bay Classics · Deutsche Sammlung<br/>Boundary Bay Publishing<br/><a href="https://boundarybaypublishing.com">boundarybaypublishing.com</a></p>
</section>''','bb-front bb-edition-page'))
front.append(('Zur Ausgabe','text/bb-edition.xhtml#edition'))
doc('bb-discovery','bb-more-books.xhtml',page('Weitere Bücher entdecken','''<section class="bb-discovery" epub:type="other-books">
<div class="bb-discovery-inner">
<img class="bb-discovery-logo" src="../images/bb-logo.png" alt="Boundary Bay Publishing"/>
<hr class="bb-discovery-rule"/>
<h1 class="bb-discovery-heading">Weitere Bücher entdecken</h1>
<p>Entdecken Sie das gesamte Programm von Boundary Bay Publishing und die Bücher der Reihe Boundary Bay Classics.</p>
<p><a href="https://boundarybaypublishing.com">Alle Bücher von Boundary Bay Publishing</a><br/><a href="https://boundarybaypublishing.com">boundarybaypublishing.com</a></p>
<p><a href="https://boundarybayclassics.com/available-titles/">Boundary Bay Classics entdecken</a></p>
<p class="bb-discovery-close">Boundary Bay Classics ist eine Reihe von Boundary Bay Publishing.</p>
</div></section>''','bb-front bb-discovery-page','<link rel="stylesheet" type="text/css" href="../css/discovery.css"/>'))
front.append(('Weitere Bücher entdecken','text/bb-more-books.xhtml'))
AH=M.get('author_heading','Über den Autor')
PORT=(f'<figure class="bb-author-portrait"><img src="../images/portrait.jpg" alt="{E(M.get("portrait_alt","Porträt von "+AUTHOR))}"/>'+(f'<figcaption>{E(M["portrait_cap"])}</figcaption>' if M.get('portrait_cap') else '')+'</figure>\n') if M.get('portrait') else ''
doc('bb-author','bb-author.xhtml',page(AH,f'<section class="bb-author" epub:type="preamble"><h1 class="bb-front-heading" id="author">{AH}</h1>\n{PORT}{M["author_html"]}\n</section>','bb-front bb-author-page'))
front.append((AH,'text/bb-author.xhtml#author'))
def contents_ol(nodes):
    return '\n'.join(f'<li><a href="{E(n["h"][5:])}">{E(n["t"])}</a>'+('\n<ol>\n'+contents_ol(n['c'])+'\n</ol>' if n['c'] else '')+'</li>' for n in nodes)
if M.get('contents',True) and toc_tree:
    doc('bb-contents','bb-contents.xhtml',page('Inhalt',f'<nav class="bb-contents" epub:type="toc" id="bbtoc"><h1 class="bb-front-heading" id="contents">Inhalt</h1>\n<ol class="bb-contents-list">\n{contents_ol(toc_tree)}\n</ol></nav>'))
    front.append(('Inhalt','text/bb-contents.xhtml#contents'))


# ---------- BB house openings (Master §24.1) + explicit two-line initial (§25.3) ----------
BBO=M.get('bb_openings',True)
def _et(e): return (e.get('{%s}type'%EP) or '')
def _inner(e):
    """inner XHTML of e with SE noteref/link wrappers kept, ns stripped"""
    t=(E(e.text) if e.text else '')+''.join(re.sub(r'<(/?)html:',r'<\1',re.sub(r' xmlns(:\w+)?="[^"]*"','',etree.tostring(c,encoding='unicode'))) for c in e)
    return t.strip()
def _parts(h):
    """split an SE heading (h2/h3 or hgroup) into (number_html, title_html)"""
    num=[];tit=[]
    if h.tag=='{%s}hgroup'%X:
        for c in h:
            (tit if 'title' in _et(c) or 'subtitle' in _et(c) else num).append(c)
        if not tit and len(h)>1: num,tit=[h[0]],list(h[1:])
        nh=' '.join(re.sub(r'\s+',' ',''.join(c.itertext())).strip() for c in num) if num else ''
        th=' '.join(_inner(c) for c in tit)
        if not num and not tit: th=_inner(h)
        return E(nh) if nh else '', th
    et=_et(h)
    spans=[c for c in h if c.tag=='{%s}span'%X]
    tspan=[c for c in spans if 'title' in _et(c)]
    if tspan:
        for c in tspan:
            tail=c.tail; h.remove(c)
        nh=re.sub(r'[\s:.—–-]+$','',re.sub(r'\s+',' ',''.join(h.itertext())).strip())
        return E(nh), ' '.join(_inner(c) for c in tspan)
    if 'title' in et and 'ordinal' not in et: return '', _inner(h)
    txt=re.sub(r'\s+',' ',''.join(h.itertext())).strip()
    if 'ordinal' in et or 'label' in ''.join(_et(c) for c in spans) or re.fullmatch(r'(?:[A-Za-z]+\s+)?(?:[IVXLCDM]+|\d+)\.?',txt):
        return E(txt), ''
    return '', _inner(h)
QUOTES='“‘"\'«»„‚›(['
def _dropcap(p):
    # first eligible prose grapheme: leading text of p, or of its first inline descendant (span > i, time > abbr, ...)
    INL=('{%s}i'%X,'{%s}em'%X,'{%s}b'%X,'{%s}strong'%X,'{%s}abbr'%X,'{%s}span'%X,'{%s}time'%X,'{%s}q'%X)   # q added 2026-11-17 (SE thought markup)
    tgt=None; el=p; chain=[]
    while not (el.text and el.text.strip()) and len(el) and el[0].tag in INL and _et(el[0]).find('noteref')<0:
        el=el[0]; chain.append(el)
    if el.text and el.text.strip(): tgt=('text',el)
    if not tgt: return False
    nowrap=any(c.tag in ('{%s}abbr'%X,'{%s}time'%X) for c in chain)
    el=tgt[1]; s=el.text.lstrip(); lead=el.text[:len(el.text)-len(s)]
    qm=re.fullmatch(r'(?:[“‘"\'«»„‚›\[(][   ]?){1,2}',s)
    ch=el[0] if (qm and len(el) and el[0].tag in INL) else None
    while ch is not None and not ch.text and len(ch) and ch[0].tag in INL: ch=ch[0]   # “<span><abbr>Mrs.</abbr>… (2026-11-18, SE salutation)
    if False and ch is not None and ch.text and re.match(r'[A-Za-zÀ-ÖØ-öø-ÿА-яЁё]',ch.text):
        # opening quote in p.text, first word inside an inline child (e.g. “<abbr>Mr.</abbr>): initial = quote + first letter, placed before the child
        cap=s+ch.text[0]; ch.text=ch.text[1:]
        box=etree.Element('{%s}span'%X); box.set('class','bb-dropcap-box')
        inner=etree.SubElement(box,'{%s}span'%X); inner.set('class','bb-dropcap'); inner.text=cap
        el.text=lead or None; el.insert(0,box)
        p.set('class',(p.get('class','')+' article-lead').strip()); return True
    m=re.match(r'[A-Za-zÀ-ÖØ-öø-ÿ\u0410-\u044f\u0401\u0451]',s)   # Spanish rule (Alex 2026-12-09): initial only when the paragraph starts with a letter; no initial after dashes, ¡ ¿, quotes etc.
    if not m or (len(s)>len(m.group(0)) and unicodedata.combining(s[len(m.group(0))])): return False
    cap=m.group(0); rest=s[len(cap):]
    box=etree.Element('{%s}span'%X); box.set('class','bb-dropcap-box')
    inner=etree.SubElement(box,'{%s}span'%X); inner.set('class','bb-dropcap'); inner.text=cap
    if nowrap:
        # abbr is nowrap: a float inside it overflows narrow screens (REFLOW); keep the initial outside the abbr
        el.text=rest; box.tail=p.text if el is not p[0] and (p.text or '').strip() else None; p.text=None; p.insert(0,box)
    else:
        box.tail=rest; el.text=lead or None; el.insert(0,box)
    p.set('class',(p.get('class','')+' article-lead').strip()); return True
def _long(th): return len(re.sub(r'<[^>]+>','',th))>40
HEADS={}
def bb_restyle(tree,fn):
    body=tree.find('{%s}body'%X)
    body.set('class',(body.get('class','')+' source-text bb-chapter-document').strip())
    for sec in list(tree.iter('{%s}section'%X,'{%s}article'%X)):
        kids=[c for c in sec if isinstance(c.tag,str)]
        if not kids: continue
        h=kids[0]
        if h.tag=='{%s}header'%X:
            hh=[c for c in h if c.tag in ('{%s}hgroup'%X,'{%s}h2'%X,'{%s}h3'%X,'{%s}h4'%X,'{%s}h1'%X)]
            if not hh: continue
            h=hh[0]
        if h.tag not in ('{%s}hgroup'%X,'{%s}h1'%X,'{%s}h2'%X,'{%s}h3'%X,'{%s}h4'%X,'{%s}h5'%X): continue
        _ids=[e.get('id') for e in h.iterfind('.//*[@id]') if not e.get('id','').startswith('noteref')]   # never lift a noteref id onto the heading (duplicate ID)
        hid=h.get('id') or (_ids[0] if _ids else None)
        subs=[c for c in h if h.tag=='{%s}hgroup'%X and 'subtitle' in _et(c)]
        for c in subs: h.remove(c)
        nh,th=_parts(h)
        if not hid:
            base=(sec.get('id') or os.path.splitext(fn)[0])+'-title'; hid=base; k=2
            while hid in HEADS.values(): hid=f'{base}-{k}'; k+=1
        HEADS.setdefault((fn,None),hid); HEADS[(fn,sec.get('id'))]=hid
        idat=f' id="{hid}"'
        if nh and th:
            inner=f'<strong class="bb-chapter-number">{nh}</strong><span class="bb-chapter-rule" aria-hidden="true"></span><span class="bb-chapter-title{" bb-long-chapter-title" if _long(th) else ""}">{th}</span>'; cls='article-opening bb-numbered-opening'
        elif nh:
            inner=f'<strong class="bb-chapter-number">{nh}</strong><span class="bb-chapter-rule" aria-hidden="true"></span>'; cls='article-opening bb-numbered-opening'
        else:
            inner=f'<span class="bb-chapter-title">{th}</span>'; cls='article-opening'
        new=etree.fromstring(f'<header xmlns="{X}" xmlns:epub="{EP}" class="bb-opening-page"><h1 class="{cls}"{idat}>{inner}</h1></header>')
        par=h.getparent()
        if par is sec:
            new.tail=h.tail; sec.replace(h,new)
        else:  # SE <header> wrapper: our header goes before it, other furniture (epigraphs etc.) stays
            par.addprevious(new); new.tail='\n'; par.remove(h)
            if not [c for c in par if isinstance(c.tag,str)] and not (par.text or '').strip(): sec.remove(par)
        for c in reversed(subs):
            a=etree.fromstring(f'<p xmlns="{X}" xmlns:epub="http://www.idpf.org/2007/ops" class="bb-chapter-argument">{_inner(c)}</p>'); a.tail='\n'; new.addnext(a)
        sec.set('class',(sec.get('class','')+' chapter bb-reference-opening').strip())
        # explicit initial: first direct <p> child after the opening, prose only
        def _letter_lead(bq):   # epistolary chapters: lead is the first prose <p> inside the opening letter
            for q in bq:
                if not isinstance(q.tag,str) or q.tag!='{%s}p'%X: continue
                e=_et(q)+' '+q.get('class','')
                if 'salutation' in e or 'dateline' in e or 'epigraph' in e or 'signature' in e: continue
                return q
            return None
        for c in new.itersiblings():
            if not isinstance(c.tag,str): continue
            if c.tag=='{%s}section'%X: break
            if c.tag=='{%s}blockquote'%X and 'letter' in _et(c):
                c=_letter_lead(c)
                if c is None: break
            elif c.tag!='{%s}p'%X: continue
            if 'bb-chapter-argument' in c.get('class','') or 'bb-dedication' in c.get('class',''): continue
            et=_et(c)+' '+c.get('class','')
            if 'stage-direction' in et or 'dateline' in et or 'epigraph' in et or 'salutation' in et: continue
            if c.find('{%s}br'%X) is not None or 'bb-poem' in (c.getparent().get('class') or ''): break   # verse stanza (line breaks / poem section): no initial (Alex 2026-11-22)
            if set(c.get('class','').split())-{'first-child'} or _et(c): break        # drama persona, verse etc.: INELIGIBLE
            if len(''.join(c.itertext()).strip())<20: break   # trivially short; real line count is measured before packaging
            _dropcap(c); break                         # else INELIGIBLE_UNSUPPORTED_OPENING_GRAPHEME
def _subst(p):
    return p.tag=='{%s}p'%X and not _et(p) and not set(p.get('class','').split())-{'article-lead','first-child'} and len(''.join(p.itertext()).strip())>=40
def plate_gate(tree,fn):
    for fig in tree.iter('{%s}figure'%X):
        if 'bb-figure' not in fig.get('class',''): continue
        fid=fig.get('id',''); k=int(fid.split('-')[-1]) if fid.startswith('fig-plate-') else None
        pdef=PL[k-1] if k else {}
        sec=fig.getparent(); n=0
        for c in fig.itersiblings(preceding=True):
            if isinstance(c.tag,str) and _subst(c): n+=1
        if n<3 and not pdef.get('exception'):
            sys.exit(f'SCENE-02 FAIL: {fn} {fid} follows only {n} substantive prose blocks; move it (plate "after") or add a documented "exception"')

# ---------- 3. source text documents ----------
DROPPED=DROP_NAMES
for fn in src_docs:
    p=os.path.join(S,'text',fn); t=open(p,encoding='utf-8').read()
    # QUOTE-01: an opening quote right after a dash that is followed by space, tag or end is really a closing quote (interrupted speech)
    t=re.sub(r'([\u2014\u2013-])\u201c(?=[ \t\r\n]|</|<br|$)','\\1\u201d',t); t=re.sub(r'([\u2014\u2013-])\u2018(?=[ \t\r\n]|</|<br|$)','\\1\u2019',t)
    # stylesheets
    t=re.sub(r'\s*<link [^>]*rel="stylesheet"[^>]*/>','',t)
    links=('<link href="../css/src-core.css" rel="stylesheet" type="text/css"/><link href="../css/src-local.css" rel="stylesheet" type="text/css"/>' if has_src_css else '')+('<link href="../css/bb.css" rel="stylesheet" type="text/css"/>' if BBO else '')+'<link href="../css/bb-text.css" rel="stylesheet" type="text/css"/>'
    t=t.replace('</head>',links+'</head>',1)
    # links into dropped docs -> unwrap
    t=re.sub(r'<a [^>]*href="(?:'+'|'.join(re.escape(d) for d in DROPPED)+r')(?:#[^"]*)?"[^>]*>(.*?)</a>',r'\1',t,flags=re.S)
    if fn in byd or BBO:
        tree=etree.fromstring(t.encode('utf-8'))
        paras=[q for q in tree.iter('{%s}p'%X) if q.getparent().tag in ('{%s}section'%X,'{%s}article'%X,'{%s}div'%X) and q.getparent().get('class','').find('epigraph')<0]
        for pdef,dst in sorted(byd.get(fn,[]),key=lambda z:-z[0].get('after',0)):
            fig=etree.fromstring(f'<figure xmlns="{X}" class="bb-figure" id="fig-{dst[:-4]}"><img src="../images/{dst}" alt="{E(pdef["alt"])}"/></figure>')
            fig.tail='\n'
            if pdef.get('tmatch'):
                # drama tables: split the table after the matching row and put the figure between
                hit=[r for r in tree.iter('{%s}tr'%X) if pdef['tmatch'] in ''.join(r.itertext())]
                assert hit, ('tmatch not found',pdef['tmatch'])
                tr=hit[0]; tb=tr.getparent(); tbl=tb.getparent()
                rest=[r for r in tr.itersiblings()]
                if rest:
                    nt=etree.Element('{%s}table'%X); nb=etree.SubElement(nt,'{%s}tbody'%X)
                    for r in rest: nb.append(r)
                    tbl.addnext(nt)
                tbl.addnext(fig)
            elif pdef.get('match'):
                hit=[q for q in tree.iter('{%s}p'%X) if pdef['match'] in ''.join(q.itertext())]
                assert hit, ('match not found',pdef['match'])
                tgt=hit[0]; par=tgt.getparent()
                if par is not None and par.tag=='{%s}blockquote'%X and 'bb-verse' in (par.get('class') or ''): tgt=par   # plate goes after the whole verse block, never inside it
                tgt.addnext(fig)
            elif pdef['after']<0:
                first=paras[0]; first.addprevious(fig)
            else:
                paras[min(pdef['after'],len(paras)-1)].addnext(fig)
        if BBO: bb_restyle(tree,fn)
        plate_gate(tree,fn)
        t='<?xml version="1.0" encoding="utf-8"?>\n'+etree.tostring(tree,encoding='unicode')
    open(os.path.join(O,'text',fn),'w',encoding='utf-8').write(t)
    props=[]
    if re.search(r'<(m:)?math[ >]',t): props.append('mathml')
    if '<svg' in t: props.append('svg')
    add('t-'+re.sub(r'\W','-',fn),'text/'+fn,'application/xhtml+xml',' '.join(props) or None); spine.append('t-'+re.sub(r'\W','-',fn))

# TOC-03: every literary TOC entry targets its canonical h1.article-opening id
def _retarget(nodes):
    for n in nodes:
        h=n['h']; f,_,frag=h.partition('#'); fn_=os.path.basename(f)
        if (fn_,frag or None) in HEADS: n['h']=f'{f}#{HEADS[(fn_,frag or None)]}'
        elif (fn_,None) in HEADS and not frag: n['h']=f'{f}#{HEADS[(fn_,None)]}'
        _retarget(n['c'])
if BBO:
    _retarget(toc_tree)
    if M.get('contents',True) and toc_tree:   # rewrite the visible Contents with the retargeted links
        open(os.path.join(O,'text','bb-contents.xhtml'),'w',encoding='utf-8').write(page('Inhalt',f'<nav class="bb-contents" epub:type="toc" id="bbtoc"><h1 class="bb-front-heading" id="contents">Inhalt</h1>\n<ol class="bb-contents-list">\n{contents_ol(toc_tree)}\n</ol></nav>'))

# ---------- 4. BB back matter ----------
doc('bb-credits','bb-credits.xhtml',page('Quellen und Bildnachweise',f'''<section class="bb-credits" epub:type="appendix">
<h1 class="bb-front-heading" id="credits">Quellen und Bildnachweise</h1>
{M['credits_html']}
<p><strong>Nachwort.</strong> Jamie Leigh, <i>Warum Klassiker lesen?</i> Aus dem Englischen für die Deutsche Sammlung übersetzt. Autorenfoto mit freundlicher Genehmigung von Boundary Bay Publishing.</p>
<p><strong>Schriften.</strong> Spectral und Mulish, SIL Open Font License.</p>
</section>'''))
doc('bb-afterword','bb-afterword.xhtml',open(os.path.join(TEN,'text/afterword.xhtml')).read())
col=''.join(f'<p>{x}</p>\n' for x in M.get('colophon',[]))
doc('bb-colophon','bb-colophon.xhtml',page('Impressum',f'''<section class="bb-colophon" epub:type="colophon">
<p>{E(AUTHOR)}<br/><strong>{E(TITLE)}</strong></p>
{col}<p>Boundary Bay Classics<br/>Deutsche Sammlung{(' · '+E(M['genre'])) if M.get('genre') else ''}</p>
<p>Herausgegeben von Boundary Bay Publishing<br/>{PY}</p>
<p>Gesetzt in Spectral und Mulish</p>
{('<p>'+PRN_LINE+'</p>') if NOISBN else f'''<p>ISBN {ISBN_H}{ISBN_NOTE}</p>'''}
</section>''','bb-front bb-colophon-page'))
back=[('Quellen und Bildnachweise','text/bb-credits.xhtml#credits'),('Warum Klassiker lesen?','text/bb-afterword.xhtml#afterword'),('Impressum','text/bb-colophon.xhtml')]

# ---------- 4b. review fixes (third-party review of 334, Alex 2026-12-02) ----------
# (a) visible Contents lists every navigation destination: front matter, the text, back matter
if 'bb-contents' in spine:
    _all=[{'t':t,'h':h,'c':[]} for t,h in front]+toc_tree+[{'t':t,'h':h,'c':[]} for t,h in back]
    _ol=contents_ol(_all).replace('<li><a href="bb-contents.xhtml#contents">','<li><a href="bb-contents.xhtml#contents" aria-current="page">',1)
    open(os.path.join(O,'text','bb-contents.xhtml'),'w',encoding='utf-8').write(page('Inhalt',f'<nav class="bb-contents" epub:type="toc" id="bbtoc"><h1 class="bb-front-heading" id="contents">Inhalt</h1>\n<ol class="bb-contents-list">\n{_ol}\n</ol></nav>'))
# (b) no U+FEFF/U+2060 joiners: bind an em dash to the preceding character (and trailing punctuation) with a nowrap span
_NWP=re.compile('((?:\\w[^\\w\\s<>\ufeff\u2060]*|[^\\w\\s<>\ufeff\u2060]{1,3})?)[\ufeff\u2060]([\u2014\u2013]+)(?:[\ufeff\u2060](\\w))?')
def _nw(seg):
    seg=_NWP.sub(lambda m:'<span class="bb-nw">'+m.group(1)+m.group(2)+(m.group(3) or '')+'</span>',seg)
    return seg.replace('\ufeff','').replace('\u2060','')
# (c) postscripts leave the right-aligned signature footer and follow it, full width, inside the letter
_PS=re.compile(r'(<p\b(?![^>]*data-bb-ps)[^>]*z3998:postscript[^>]*>(?:(?!</p>).)*</p>)\s*(</footer>)',re.S)
for _f in sorted(os.listdir(os.path.join(O,'text'))):
    _fp=os.path.join(O,'text',_f); _t=open(_fp,encoding='utf-8').read(); _o=_t
    if '\ufeff' in _t or '\u2060' in _t:
        _t=''.join(x.replace('\ufeff','').replace('\u2060','') if x.startswith('<') else _nw(x) for x in re.split(r'(<[^>]+>)',_t))
    while _PS.search(_t):
        _t=_PS.sub(lambda m:m.group(2)+'\n'+m.group(1).replace('<p','<p data-bb-ps=""',1),_t,count=1)
    _t=_t.replace('<p data-bb-ps="" class="','<p class="bb-postscript ').replace('<p data-bb-ps=""','<p class="bb-postscript"')
    if _t!=_o: etree.fromstring(_t.encode()); open(_fp,'w',encoding='utf-8').write(_t)
with open(os.path.join(O,'css','bb.css'),'a') as _c: _c.write('\np.bb-postscript { text-align: left; text-indent: 0; margin-top: 1em; }\n')

# ---------- 5. nav, ncx, opf ----------
def nav_ol(nodes):
    return '\n'.join(f'<li><a href="{E(n["h"])}">{E(n["t"])}</a>'+('<ol>\n'+nav_ol(n['c'])+'\n</ol>' if n['c'] else '')+'</li>' for n in nodes)
allnodes=[{'t':t,'h':h,'c':[]} for t,h in front]+toc_tree+[{'t':t,'h':h,'c':[]} for t,h in back]
first_body=src_docs[0]
for n in toc_tree:
    pass
open(os.path.join(O,'nav.xhtml'),'w').write(f'''<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" lang="{LANG}" xml:lang="{LANG}">
<head><meta charset="UTF-8"/><title>Navigation</title></head>
<body>
<nav epub:type="toc" id="toc"><h1>Inhalt</h1>
<ol>
{nav_ol(allnodes)}
</ol></nav>
<nav epub:type="landmarks" hidden=""><h2>Orientierung</h2><ol>
<li><a epub:type="cover" href="text/bb-cover.xhtml">Umschlag</a></li>
<li><a epub:type="titlepage" href="text/bb-title.xhtml">Titelseite</a></li>
{'<li><a epub:type="toc" href="text/bb-contents.xhtml">Inhalt</a></li>' if 'bb-contents' in spine else ''}
<li><a epub:type="bodymatter" href="text/{first_body}">Haupttext</a></li>
</ol></nav>
</body>
</html>
'''); add('nav','nav.xhtml','application/xhtml+xml','nav')
po=[0]
def ncx(nodes):
    r=[]
    for n in nodes:
        po[0]+=1; k=po[0]
        r.append(f'<navPoint id="np{k}" playOrder="{k}"><navLabel><text>{E(n["t"])}</text></navLabel><content src="{E(n["h"])}"/>'+ncx(n['c'])+'</navPoint>')
    return '\n'.join(r)
def depth(ns): return 1+max([depth(n['c']) for n in ns if n['c']]+[0])
open(os.path.join(O,'toc.ncx'),'w').write(f'''<?xml version="1.0" encoding="UTF-8"?>
<ncx xmlns="http://www.daisy.org/z3986/2005/ncx/" version="2005-1" xml:lang="{LANG}">
<head><meta name="dtb:uid" content="urn:uuid:{BOOK_UUID}"/><meta name="dtb:depth" content="{depth(allnodes)}"/><meta name="dtb:totalPageCount" content="0"/><meta name="dtb:maxPageNumber" content="0"/></head>
<docTitle><text>{E(TITLE)}</text></docTitle>
<navMap>
{ncx(allnodes)}
</navMap>
</ncx>
'''); add('ncx','toc.ncx','application/x-dtbncx+xml')
mf='\n'.join(f'<item id="{i}" href="{E(h)}" media-type="{mt}"'+(f' properties="{p}"' if p else '')+'/>' for i,h,mt,p in man)
sp='\n'.join(f'<itemref idref="{i}"/>' for i in spine)
contrib=''
k=0
for nm,role in ([(M['translator'],'trl')] if M.get('translator') else [])+([(x,'ill') for x in M.get('illustrators',[])]):
    k+=1; contrib+=f'<dc:contributor id="c{k}">{E(nm)}</dc:contributor>\n<meta refines="#c{k}" property="role" scheme="marc:relators">{role}</meta>\n'
subj=''.join(f'<dc:subject>{E(x)}</dc:subject>\n' for x in M.get('subjects',['Belletristik']))
grp=(f'\n<meta refines="#coll" property="collection-type">series</meta>\n<meta refines="#coll" property="group-position">{int(M["rank"])}</meta>' if M.get('rank') else '')
open(os.path.join(O,'content.opf'),'w').write(f'''<?xml version="1.0" encoding="UTF-8"?>
<package xmlns="http://www.idpf.org/2007/opf" prefix="onix: http://www.editeur.org/ONIX/book/codelists/current.html#" version="3.0" unique-identifier="bookid" xml:lang="{LANG}">
<metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
<dc:identifier id="bookid">urn:uuid:{BOOK_UUID}</dc:identifier>
{(('<dc:identifier id="bb-prn">prn:book:'+str(PRN)+'</dc:identifier>\n<meta refines="#bb-prn" property="identifier-type" scheme="onix:codelist5">01</meta>') if PRN else '') if NOISBN else '<dc:identifier id="isbn">'+ISBN+'</dc:identifier>\n<meta refines="#isbn" property="identifier-type" scheme="onix:codelist5">15</meta>'}
<dc:title id="t1">{E(TITLE)}</dc:title>
<dc:creator id="cr1">{E(AUTHOR)}</dc:creator>
<meta refines="#cr1" property="role" scheme="marc:relators">aut</meta>
<meta refines="#cr1" property="file-as">{E(M['author_file_as'])}</meta>
{contrib}<dc:language>{LANG}</dc:language>
<dc:publisher>Boundary Bay Publishing</dc:publisher>
<dc:date>{M.get('date',PY+'-01-01' if PY!='2026' else '2026-11-10')}</dc:date>
<dc:source>{E(M['source_dc'])}</dc:source>
<dc:rights>{E(M.get('rights_dc','Gemeinfreier Text. Umschlag, Gestaltung und redaktionelle Beiträge © '+PY+' Boundary Bay Publishing.'+((' '+re.sub('<[^>]+>','',M['territory'])) if M.get('territory') else '')))}</dc:rights>
<dc:description>{E(M['description'])}</dc:description>
{subj}<meta property="dcterms:modified">{NOW}</meta>
<meta property="belongs-to-collection" id="coll">Boundary Bay Classics — Deutsche Sammlung</meta>{grp}
<meta name="cover" content="cover-image"/>
</metadata>
<manifest>
{mf}
</manifest>
<spine toc="ncx">
{sp}
</spine>
</package>
''')
open(os.path.join(B,'mimetype'),'w').write('application/epub+zip')
open(os.path.join(B,'META-INF/container.xml'),'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/></rootfiles></container>\n')
# leftover-brand guard
for root,_,fs in os.walk(O):
    for f in fs:
        if f.endswith('.xhtml'):
            t=open(os.path.join(root,f),encoding='utf-8').read()
            for bad in ['standardebooks.org/vocab','Standard Ebooks','gutenberg.org/license','Project Gutenberg-tm']:
                if bad in t and f!='bb-credits.xhtml' and f!='bb-edition.xhtml' and bad!='standardebooks.org/vocab': print('WARN brand',bad,'in',f)
# LEAD line-count rule: a two-line initial needs a lead of at least two lines at 393 CSS px / 100 % text.
if BBO:
    import subprocess
    TXD=os.path.join(O,'text'); js=os.path.join(T,'tools','leadlines.js')
    r=subprocess.run(['node',js,TXD]+[f for f in sorted(os.listdir(TXD)) if f.endswith('.xhtml') and not f.startswith('bb-')],capture_output=True,text=True,timeout=1800)
    meas=json.loads(r.stdout.strip().splitlines()[-1])
    for m_ in meas:
        if m_['cap'] and m_['lines']<2:
            fp=os.path.join(TXD,m_['f']); tr=etree.parse(fp)
            sec=tr.find('.//*[@id="%s"]'%m_['sec']) if m_['sec'] else tr.getroot()
            for bx in sec.iter('{%s}span'%X):
                if bx.get('class')=='bb-dropcap-box':
                    p_=bx.getparent(); txt=''.join(bx.itertext())+(bx.tail or ''); prev=bx.getprevious()
                    if prev is not None: prev.tail=(prev.tail or '')+txt
                    else: p_.text=(p_.text or '')+txt
                    p_.remove(bx)
                    while p_ is not None and p_.tag!='{%s}p'%X: p_=p_.getparent()
                    p_.set('class',' '.join(c for c in p_.get('class','').split() if c!='article-lead')) 
                    if not p_.get('class'): del p_.attrib['class']
                    break
            tr.write(fp,xml_declaration=True,encoding='utf-8')
            print('one-line lead, initial removed:',m_['f'])
# font subsetting: keep only the characters this book can display (both cases, plus typographic basics)
from fontTools import subset as _fs
_chars=set(chr(c) for c in range(0x20,0x7f))|set('\u00a0\u00ad\u2010\u2011\u2013\u2014\u2018\u2019\u201c\u201d\u2026\u00b7\u2022\u00a9\u00e9')
for root,_,fs in os.walk(O):
    for f in fs:
        if f.endswith(('.xhtml','.css','.ncx')):
            _tx=html.unescape(re.sub(r'<[^>]+>',' ',open(os.path.join(root,f),encoding='utf-8').read()))
            for ch in _tx: _chars|={ch,ch.upper(),ch.lower()}
_txt=''.join(sorted(c for c in _chars if len(c)==1 and ord(c)>=0x20))
for f in sorted(os.listdir(os.path.join(O,'fonts'))):
    if not f.lower().endswith(('.ttf','.otf')): continue
    _p=os.path.join(O,'fonts',f); _b=os.path.getsize(_p)
    _opt=_fs.Options(); _opt.layout_features=['*']; _opt.name_IDs=['*']; _opt.notdef_outline=True; _opt.drop_tables=[]
    _font=_fs.load_font(_p,_opt); _sub=_fs.Subsetter(_opt); _sub.populate(text=_txt); _sub.subset(_font); _fs.save_font(_font,_p,_opt)
    print('font subset',f,_b,'->',os.path.getsize(_p))
z=zipfile.ZipFile(OUT,'w'); z.write(os.path.join(B,'mimetype'),'mimetype',compress_type=zipfile.ZIP_STORED)
for root,_,fs in os.walk(B):
    for f in sorted(fs):
        p=os.path.join(root,f); a=os.path.relpath(p,B)
        if a!='mimetype': z.write(p,a,compress_type=zipfile.ZIP_DEFLATED)
z.close(); shutil.rmtree(SRC,ignore_errors=True)
print('built',OUT,os.path.getsize(OUT),hashlib.sha256(open(OUT,'rb').read()).hexdigest()[:16])
