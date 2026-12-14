"""Boundary Bay house-style QA gate for English Collection EPUBs (run after chk.py, before release).
usage: python3 bbqa.py BOOK.epub [book.json] [--no-overflow]
Fails (exit 1) on:
  TOC-03     literary entries in visible Contents, EPUB nav or NCX without the h1.article-opening fragment
  ALIGN-01   any stylesheet with text-align: justify, or body p without hyphens: auto (from 2026-11-26)
  LEAD-03/15 drop cap not exactly one A-Z/a-z (or Cyrillic) first grapheme; quote/punctuation initials; >1 per opening;
             eligible opening (first prose block starting with A-Z, two or more lines at 393 px / 100 %) without an initial,
             or a one-line lead that carries one
  OPEN       source chapter document without the BB opening header
  SCENE-02   plate after fewer than 3 substantive prose blocks (unless book.json plate has "exception")
  PORTRAIT   no author portrait on the About the Author page (unless book.json has "portrait_exception")
  COVER      cover not RGB JPEG 1950x2993
  REVIEW-334 (Alex 2026-12-02, third-party review): U+FEFF/U+2060 joiners left in text; visible Contents missing
             front/back matter; postscript inside a signature footer; Spectral SC Light; fonts not subset
  REFLOW     horizontal overflow at 378/393/400 px x 100/150/200 % text (tools/overflow.js)
Writes BOOK.qa.json next to the EPUB.
"""
import sys,os,re,json,zipfile,tempfile,subprocess
from lxml import etree
from PIL import Image
X='http://www.w3.org/1999/xhtml'; EP='http://www.idpf.org/2007/ops'
args=[a for a in sys.argv[1:] if not a.startswith('--')]
EPUB=os.path.abspath(args[0]); BJ=json.load(open(args[1])) if len(args)>1 else {}
T=tempfile.mkdtemp(); import atexit,shutil as _sh; atexit.register(_sh.rmtree,T,True); zipfile.ZipFile(EPUB).extractall(T); O=os.path.join(T,'OEBPS'); TX=os.path.join(O,'text')
fails=[]; notes=[]
def F(rule,msg): fails.append(f'{rule}: {msg}')
def et(e): return e.get('{%s}type'%EP) or ''
docs={}
for f in sorted(os.listdir(TX)):
    if f.endswith('.xhtml'): docs[f]=etree.parse(os.path.join(TX,f))
src=[f for f in docs if not f.startswith('bb-')]
for f in src:
    _t=open(os.path.join(TX,f),encoding='utf-8').read()
    _m=re.findall(r'.{0,30}[\u2014\u2013-][\u201c\u2018](?=[ \t\r\n]|</|<br|$)',_t)
    if _m: F('QUOTE-01',f'{f}: opening quote after a dash at end of speech ({len(_m)}x), e.g. {_m[0]!r}')
# canonical heading ids
heads={f:[h.get('id') for h in docs[f].iter('{%s}h1'%X) if 'article-opening' in h.get('class','')] for f in src}
# ---- OPEN: every source doc with a heading has the BB opening
for f in src:
    hs=[h for h in docs[f].iter() if isinstance(h.tag,str) and h.tag in ('{%s}h2'%X,'{%s}h3'%X,'{%s}hgroup'%X) and h.getparent().tag in ('{%s}section'%X,'{%s}article'%X,'{%s}header'%X)]
    first=[h for h in hs if h.getparent().tag!='{%s}header'%X or 'bb-opening-page' not in h.getparent().get('class','')]
    if not heads[f] and hs: F('OPEN',f'{f} has a source heading but no BB h1.article-opening')
    for i in heads[f]:
        if not i: F('TOC-03',f'{f} h1.article-opening without id')
# ---- TOC-03
def check_links(name,pairs):
    for href,label in pairs:
        if not href or href.startswith('http'): continue
        fpart,_,frag=href.partition('#'); fn=os.path.basename(fpart)
        if fn in heads and heads[fn]:
            if not frag: F('TOC-03',f'{name}: "{label}" -> {href} is file-only')
            elif frag not in heads[fn]: F('TOC-03',f'{name}: "{label}" -> #{frag} is not an h1.article-opening id in {fn}')
nav=etree.parse(os.path.join(O,'nav.xhtml'))
tocnav=[n for n in nav.iter('{%s}nav'%X) if 'toc' in et(n)][0]
check_links('nav',[(a.get('href'),''.join(a.itertext())) for a in tocnav.iter('{%s}a'%X)])
ncx=etree.parse(os.path.join(O,'toc.ncx')); N='{http://www.daisy.org/z3986/2005/ncx/}'
check_links('ncx',[(c.get('src'),''.join(np.find(N+'navLabel').itertext()).strip()) for np in ncx.iter(N+'navPoint') for c in [np.find(N+'content')]])
if 'bb-contents.xhtml' in docs:
    check_links('contents',[('text/'+a.get('href'),''.join(a.itertext())) for a in docs['bb-contents.xhtml'].iter('{%s}a'%X)])
# ---- LEAD-03/15
ELIG=re.compile(r'[A-Za-zА-яЁё]$')
def subst(p): return p.tag=='{%s}p'%X and not et(p) and not set(p.get('class','').split())-{'article-lead','first-child'} and len(''.join(p.itertext()).strip())>=40
disp={}
_r=subprocess.run(['node',os.path.join(os.path.dirname(os.path.abspath(__file__)),'leadlines.js'),TX]+src,capture_output=True,text=True,timeout=1800)
LINES={(m['f'],m['sec']):m['lines'] for m in json.loads(_r.stdout.strip().splitlines()[-1])}
for f in src:
    for box in docs[f].iter('{%s}span'%X):
        if box.get('class')!='bb-dropcap-box': continue
        cap=box.find('{%s}span'%X); t=''.join(cap.itertext()) if cap is not None else ''
        if not re.fullmatch(r'(?:[\u201c\u2018\u2019"\'\u00ab\[(][\u200a\u2009\u202f]?){0,2}[A-Za-zА-яЁё]',t): F('LEAD-15',f'{f}: initial "{t}" is not one letter (optionally after an opening quote)')
        p=box.getparent()
        while p is not None and p.tag!='{%s}p'%X: p=p.getparent()
        before=''
        if p is not None:
            full=''.join(p.itertext()); before=full[:full.find(t)] if t in full else full
            if 'article-lead' not in p.get('class',''): F('LEAD-03',f'{f}: initial paragraph lacks article-lead')
        if before.strip(): F('LEAD-03',f'{f}: initial "{t}" is not the first grapheme (preceded by "{before.strip()[:10]}")')
    for sec in docs[f].iter('{%s}section'%X,'{%s}article'%X):
        hdr=[c for c in sec if isinstance(c.tag,str) and c.tag=='{%s}header'%X and 'bb-opening-page' in c.get('class','')]
        if not hdr: continue
        caps=0; lead=None
        for c in hdr[0].itersiblings():
            if not isinstance(c.tag,str): continue
            if c.tag=='{%s}section'%X: break
            if c.tag=='{%s}blockquote'%X and 'letter' in et(c):
                c=next((q for q in c if isinstance(q.tag,str) and q.tag=='{%s}p'%X and not re.search('salutation|dateline|epigraph|signature',et(q)+' '+q.get('class',''))),None)
                if c is None: break
            elif c.tag!='{%s}p'%X: continue
            cls=c.get('class','')+' '+et(c)
            if 'bb-chapter-argument' in cls or 'stage-direction' in cls or 'dateline' in cls or 'epigraph' in cls or 'salutation' in cls: continue
            lead=c; break
        n=sum(1 for b in sec.iter('{%s}span'%X) if b.get('class')=='bb-dropcap-box' and b.getparent() is not None)
        n-=sum(1 for s2 in sec.iter('{%s}section'%X,'{%s}article'%X) if s2 is not sec for b in s2.iter('{%s}span'%X) if b.get('class')=='bb-dropcap-box')
        if n>1: F('LEAD-03',f'{f}#{sec.get("id")}: {n} initials in one opening')
        if lead is None:
            disp[f'{f}#{sec.get("id")}']='NO_PROSE_LEAD'
            nx=next((c for c in hdr[0].itersiblings() if isinstance(c.tag,str)),None)
            if 'chapter' in (sec.get('{http://www.idpf.org/2007/ops}type') or '') and nx is not None and nx.tag=='{%s}section'%X: F('LEAD-12',f'{f}#{sec.get("id")}: chapter opens on a nested subsection, so it gets no drop cap (unwrap the first subsection)')
            continue
        txt=''.join(lead.itertext()); has=any(b.get('class')=='bb-dropcap-box' for b in lead.iter('{%s}span'%X))
        if lead.find('{%s}br'%X) is not None or 'bb-poem' in (lead.getparent().get('class') or ''): d='INELIGIBLE_VERSE'
        elif set(lead.get('class','').split())-{'article-lead','first-child'} or et(lead): d='INELIGIBLE_DRAMA_OR_DISPLAY'
        elif LINES.get((f,sec.get('id') or ''),2)<2: d='INELIGIBLE_SHORT_PARAGRAPH'   # one line at 393 px / 100 %
        elif not re.match(r'(?:[\u201c\u2018\u2019"\'\u00ab\[(][\u200a\u2009\u202f]?){0,2}[A-Za-zА-яЁё]',txt.lstrip()): d='INELIGIBLE_UNSUPPORTED_OPENING_GRAPHEME'
        else: d='ELIGIBLE_TWO_LINE_INITIAL'
        disp[f'{f}#{sec.get("id")}']=d
        if d=='ELIGIBLE_TWO_LINE_INITIAL' and not has: F('LEAD-11',f'{f}#{sec.get("id")}: eligible opening without initial')
        if d!='ELIGIBLE_TWO_LINE_INITIAL' and has: F('LEAD-11',f'{f}#{sec.get("id")}: {d} opening carries an initial')
# ---- ALIGN-01 (Alex 2026-11-26): body text ragged-right (not justified), hyphens kept; reader may justify
for _r,_d,_fs in os.walk(O):
    for _f in _fs:
        if _f.endswith('.css'):
            _c=open(os.path.join(_r,_f),encoding='utf-8').read()
            if re.search(r'text-align\s*:\s*justify',_c): F('ALIGN-01',f'{_f} sets text-align: justify (body text must be left-aligned)')
            if _f=='bb.css' and not re.search(r'(?m)^p \{[^}]*hyphens: auto',_c): F('ALIGN-01','bb.css body p lost hyphens: auto')
# ---- SCENE-02
exc={}
for k,p in enumerate(BJ.get('plates',[]),1):
    if p.get('exception'): exc[f'fig-plate-{k:02d}']=p['exception']
for f in src:
    for fig in docs[f].iter('{%s}figure'%X):
        if 'bb-figure' not in fig.get('class',''): continue
        n=sum(1 for c in fig.itersiblings(preceding=True) if isinstance(c.tag,str) and subst(c))
        fid=fig.get('id','')
        if n<3:
            if fid in exc: notes.append(f'SCENE-02 exception {f} {fid}: {exc[fid]}')
            else: F('SCENE-02',f'{f} {fid} after only {n} substantive prose blocks')
# ---- PORTRAIT
au=docs.get('bb-author.xhtml')
if au is None or not any('bb-author-portrait' in (e.get('class') or '') for e in au.iter()):
    if BJ.get('portrait_exception'): notes.append('PORTRAIT exception: '+BJ['portrait_exception'])
    else: F('PORTRAIT','About the Author page has no author portrait')
# ---- COVER
im=Image.open(os.path.join(O,'images','cover.jpg'))
if (im.format,im.mode,im.size)!=('JPEG','RGB',(1950,2993)): F('COVER',f'{im.format} {im.mode} {im.size}')
# ---- REVIEW-334 (Alex 2026-12-02): third-party repair review of The Way We Live Now
for _f in sorted(os.listdir(TX)):
    if not _f.endswith('.xhtml'): continue
    _t=open(os.path.join(TX,_f),encoding='utf-8').read()
    if '\ufeff' in _t or '\u2060' in _t: F('REVIEW-334',f'{_f}: U+FEFF/U+2060 joiner left in text (use span.bb-nw)')
    if re.search(r'<footer\b(?:(?!</footer>).)*z3998:postscript',_t,re.S): F('REVIEW-334',f'{_f}: postscript inside signature footer')
_toc=open(os.path.join(TX,'bb-contents.xhtml'),encoding='utf-8').read() if os.path.exists(os.path.join(TX,'bb-contents.xhtml')) else ''
for _h in ('bb-cover.xhtml','bb-title.xhtml','bb-edition.xhtml','bb-author.xhtml','bb-contents.xhtml','bb-credits.xhtml','bb-afterword.xhtml','bb-colophon.xhtml'):
    if _toc and f'href="{_h}' not in _toc: F('REVIEW-334',f'visible Contents lacks {_h}')
_fd=os.path.join(O,'fonts')
if os.path.exists(os.path.join(_fd,'SpectralSC-Light.ttf')): F('REVIEW-334','Spectral SC Light still embedded (use Regular, weight 400)')
for _f in os.listdir(_fd):
    if os.path.getsize(os.path.join(_fd,_f))>180000: F('REVIEW-334',f'font {_f} not subset ({os.path.getsize(os.path.join(_fd,_f))} bytes)')
# ---- REFLOW
if '--no-overflow' not in sys.argv:
    js=os.path.join(os.path.dirname(os.path.abspath(__file__)),'overflow.js')
    r=subprocess.run(['node',js,TX]+sorted(docs),capture_output=True,text=True,timeout=1800)
    try: ov=json.loads(r.stdout.strip().splitlines()[-1])
    except Exception: ov=None; F('REFLOW','overflow check did not run: '+r.stderr[-300:])
    for o in ov or []: F('REFLOW',f'{o["f"]} at {o["w"]}px/{o["s"]}%: width {o["sw"]} > {o["W"]} ({o["bad"][:1]})')
rep={'epub':os.path.basename(EPUB),'pass':not fails,'fails':fails,'notes':notes,
     'openings':{k:sum(1 for v in disp.values() if v==k) for k in sorted(set(disp.values()))},'dispositions':disp}
json.dump(rep,open(EPUB[:-5]+'.qa.json','w'),indent=1,ensure_ascii=False)
print('BBQA','PASS' if not fails else 'FAIL',len(fails),'fails;',rep['openings'])
for x in fails[:40]: print('  ',x)
for x in notes: print('  note',x)
sys.exit(1 if fails else 0)
