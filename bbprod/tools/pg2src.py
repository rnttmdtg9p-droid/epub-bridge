"""Convert a Gutenberg HTML book into a builder source_dir (SE-shaped chapter files).
usage: python3 pg2src.py PG.html OUTDIR [--h h2] [--idpat chap]
Chapters = each <hN> whose text starts with Chapter/Book/Part (or has an id matching idpat); content until next hN.
Heading "Chapter IV.<br>TITLE" -> ordinal IV + title. Writes OUTDIR/text/chapter-N.xhtml, spine.json, toc.json, images/.
"""
import sys,os,re,json,html
from lxml import html as LH, etree
src,out=sys.argv[1],sys.argv[2]
HT=sys.argv[sys.argv.index('--h')+1] if '--h' in sys.argv else 'h2'
IDP=sys.argv[sys.argv.index('--idpat')+1] if '--idpat' in sys.argv else None
RX=sys.argv[sys.argv.index('--rx')+1] if '--rx' in sys.argv else r'\s*(chapter|book|part)\b'
SUBH=sys.argv[sys.argv.index('--subh')+1] if '--subh' in sys.argv else None
doc=LH.parse(src).getroot()
for bad in doc.xpath('//*[@id="pg-header" or @id="pg-footer" or contains(@class,"pg-boilerplate")]'): bad.getparent().remove(bad)
body=doc.find('body')
heads=[h for h in body.iter(HT) if (IDP and any(IDP in (a.get('id') or '') for a in [h]+list(h.iter('a')))) or re.match(RX,h.text_content(),re.I)]
os.makedirs(os.path.join(out,'text'),exist_ok=True); os.makedirs(os.path.join(out,'images'),exist_ok=True)
def smart(t):
    t=re.sub(r'(^|[\s(\[—-])"',r'\1“',t); t=t.replace('"','”')
    t=re.sub(r"(^|[\s(\[—-])'",r"\1‘",t); t=t.replace("'",'’')
    t=re.sub(r'\s*--\s*','—',t)
    return t
def inner(el):
    s=(html.escape(el.text,quote=False) if el.text else '')
    for c in el:
        if not isinstance(c.tag,str): s+=html.escape(c.tail or '',quote=False); continue
        tag=c.tag.lower()
        if tag in('i','em','cite'): s+=f'<i>{inner(c)}</i>'
        elif tag in('b','strong'): s+=f'<b>{inner(c)}</b>'
        elif tag=='br': s+='<br/>'
        elif tag=='a' and not c.text_content().strip(): pass
        elif tag=='span' and 'pagenum' in (c.get('class') or ''): pass
        else: s+=inner(c)
        s+=html.escape(c.tail or '',quote=False)
    return s
SMALL={'a','an','and','as','at','but','by','for','in','nor','of','on','or','the','to','with','from','into'}
def roman(s):
    m=re.search(r'\b([IVXLC]+)\b',s); return m.group(1) if m else None
spine=[];toc=[]
for k,h in enumerate(heads,1):
    parts=[p.strip() for p in re.split(r'\n',etree.tostring(h,method='text',encoding='unicode').replace('\r',''))]
    raw=re.sub(r'\s+',' ',h.text_content()).strip()
    # split ordinal/title on <br>
    segs=[re.sub(r'\s+',' ',x).strip() for x in re.split(r'<br\s*/?>',etree.tostring(h,encoding='unicode'))]
    segs=[re.sub(r'<[^>]+>','',x).strip() for x in segs]; segs=[html.unescape(x) for x in segs if x]
    m1=re.match(r'\s*([IVXLC]+)\.\s+(.+)$',segs[0]) if len(segs)==1 else None
    if m1: segs=[m1.group(1),m1.group(2)]
    ordn=roman(segs[0]); title=smart(' '.join(segs[1:])).strip() if len(segs)>1 else ''
    if not ordn: title=smart(segs[0]).strip()
    if title.isupper() or title==title.title():
        title=title.title().replace("’S","’s")
        ws=title.split(' '); title=' '.join([w if i==0 else (w.lower() if w.lower() in SMALL else w) for i,w in enumerate(ws)])
    body_parts=[]
    for sib in h.itersiblings():
        if isinstance(sib.tag,str) and (sib.tag==HT or sib in heads): break
        if not isinstance(sib.tag,str): continue
        t=sib.tag.lower()
        if t=='p':
            txt=re.sub(r'\s+',' ',smart(inner(sib))).strip()
            if txt: body_parts.append(f'<p>{txt}</p>')
        elif t in('div','blockquote') and sib.xpath('.//div[contains(@class,"poem")]|self::div[contains(@class,"poem")]'):
            sts=[]
            for st in sib.xpath('.//div[starts-with(@class,"stanza")]'):
                ls=[html.escape(smart(re.sub(r'\s+',' ',sp.text_content()).strip()),quote=False) for sp in st.xpath('./span[starts-with(@class,"i")]')]
                ls=[l for l in ls if l]
                if ls: sts.append('<p>'+'<br/>'.join(f'<span>{l}</span>' for l in ls)+'</p>')
            if sts: body_parts.append('<blockquote epub:type="z3998:poem">'+''.join(sts)+'</blockquote>')
        elif t in('div','blockquote'):
            bq=t=='blockquote' or 'blockquot' in (sib.get('class') or ''); n0=len(body_parts)
            for p in sib.iter('p',SUBH or 'p'):
                if SUBH and p.tag==SUBH:
                    body_parts.append(f'<h3>{smart(inner(p)).strip()}</h3>'); continue
                txt=re.sub(r'\s+',' ',smart(inner(p))).strip()
                if txt: body_parts.append(f'<p>{txt}</p>')
            if bq and len(body_parts)>n0 and not SUBH: body_parts[n0]='<blockquote>'+body_parts[n0]; body_parts[-1]+='</blockquote>'
        elif t=='pre' and 'Gutenberg' not in sib.text_content():   # verse
            sts=[]
            for st in re.split(r'\n\s*\n',sib.text_content().replace('\r','')):
                ls=[html.escape(smart(re.sub(r'\s+',' ',l).strip()),quote=False) for l in st.split('\n') if l.strip()]
                if ls: sts.append('<p>'+'<br/>'.join(f'<span>{l}</span>' for l in ls)+'</p>')
            if sts: body_parts.append('<blockquote epub:type="z3998:poem">'+''.join(sts)+'</blockquote>')
        elif t=='hr': pass
    fn=f'chapter-{k}.xhtml'; spine.append(fn)
    if not ordn: hg=f'<h2 epub:type="title">{html.escape(title)}</h2>'
    else: hg=f'<hgroup class="has-h2"><h2 epub:type="z3998:ordinal z3998:roman">{ordn}</h2><p epub:type="title">{html.escape(title)}</p></hgroup>' if title else f'<h2 epub:type="z3998:ordinal z3998:roman">{ordn}</h2>'
    ordn=ordn or ''
    x=f'''<?xml version="1.0" encoding="utf-8"?>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" epub:prefix="z3998: http://www.daisy.org/z3998/2012/vocab/structure/" lang="en-GB" xml:lang="en-GB">
<head><title>{(ordn+": " if ordn else "")+html.escape(title) if title else ordn}</title></head>
<body epub:type="bodymatter z3998:fiction">
<section id="chapter-{k}" role="doc-chapter" epub:type="chapter">
{hg}
{chr(10).join(body_parts)}
</section>
</body>
</html>
'''
    etree.fromstring(x.encode())
    open(os.path.join(out,'text',fn),'w',encoding='utf-8').write(x)
    toc.append({'t':(f'{ordn}: {title}' if ordn else title) if title else ordn,'h':'text/'+fn,'c':[]})
    print(fn,ordn,title,len(body_parts))
json.dump(spine,open(os.path.join(out,'spine.json'),'w'),indent=1)
json.dump(toc,open(os.path.join(out,'toc.json'),'w'),indent=1,ensure_ascii=False)
