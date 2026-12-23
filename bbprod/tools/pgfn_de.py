"""pgfn.py pre IN.htm OUT.htm notes.json  -- PG footnotes (div.footnote / a.fnanchor) -> @@N<id>@@ markers + notes.json
   pgfn.py post SRCDIR notes.json [--lang de] -- markers -> SE noterefs + text/endnotes.xhtml (+spine/toc)
   Language: --lang de|ru, else SRCDIR/lang if it starts with de/ru (gwrite_de/gwrite_ru write it), else Italian. de -> "Anmerkungen", „…“; ru -> "Примечания", «…»."""
import sys,re,json,html
_LA=sys.argv[sys.argv.index('--lang')+1] if '--lang' in sys.argv else None
if '--lang' in sys.argv: i=sys.argv.index('--lang'); del sys.argv[i:i+2]
if not _LA and len(sys.argv)>2 and sys.argv[1]=='post':
    try: _LA=open(sys.argv[2]+'/lang').read().strip()[:2]; _LA=_LA if _LA in ('de','ru') else None
    except OSError: pass
NLANG,NHEAD={'de':('de','Anmerkungen'),'ru':('ru','Примечания')}.get(_LA,('it-IT','Note'))
def smart(t):
    if NLANG=='ru':
        t=re.sub(r'(^|[\s(\[—-])"',r'\1«',t); t=t.replace('"','»'); t=t.replace("'",'’'); return t
    if NLANG=='de':
        t=re.sub(r'(^|[\s(\[—-])"',r'\1„',t); t=t.replace('"','“')
        t=re.sub(r"(^|[\s(\[—-])'",r"\1‚",t); t=t.replace("'",'’'); return t
    t=re.sub(r'(^|[\s(\[—-])"',r'\1“',t); t=t.replace('"','”')
    t=re.sub(r"(^|[\s(\[—-])'",r"\1‘",t); t=t.replace("'",'’'); return t
if sys.argv[1]=='pre':
    t=open(sys.argv[2],encoding='utf-8').read(); notes={}
    def grab(m):
        body=m.group(0); i=re.search(r'id="(Footnote_[^"]+)"',body).group(1)
        body=re.sub(r'<a [^>]*name="Footnote[^>]*></a>','',body); body=re.sub(r'<a href="#FNanchor[^>]*>.*?</a>','',body,flags=re.S)
        body=re.sub(r'^<div class="footnote">|</div>$','',body.strip()); notes[i]=body.strip(); return ''
    t=re.sub(r'<div class="footnote">.*?</div>',grab,t,flags=re.S)
    t=re.sub(r'<div class="footnotes">\s*<h3>FOOTNOTES:</h3>','<div class="footnotes">',t)
    t,n=re.subn(r'<a name="FNanchor[^"]*" id="FNanchor[^"]*"></a><a href="#(Footnote_[^"]+)" class="fnanchor">\[[^\]]*\]</a>',lambda m:f'@@N{m.group(1)}@@',t)
    print(len(notes),'notes',n,'refs'); open(sys.argv[3],'w',encoding='utf-8').write(t); json.dump(notes,open(sys.argv[4],'w'),ensure_ascii=False,indent=1)
else:
    from lxml import etree
    src=sys.argv[2]; notes=json.load(open(sys.argv[3]))
    def clean(b):
        paras=[p for p in re.split(r'</p>\s*<p[^>]*>',b)]
        out=[]
        for b in paras:
            b=re.sub(r'\s+',' ',b); b=re.sub(r'\s*<br\s*/?>\s*','\x03',b); b=re.sub(r'<(?!/?i>)[^>]+>','',b); b=html.unescape(b)
            b=b.replace('&','&amp;').replace('<i>','\x01').replace('</i>','\x02').replace('<','&lt;').replace('>','&gt;').replace('\x01','<i>').replace('\x02','</i>').replace('\x03','<br/>')
            if b.strip(): out.append(smart(b.strip()))
        return out
    spine=json.load(open(f'{src}/spine.json')); order=[]; where={}
    for fn in spine:
        p=f'{src}/text/{fn}'; x=open(p).read()
        def rep(m):
            order.append(m.group(1)); k=len(order); where[m.group(1)]=fn
            return f'<a href="endnotes.xhtml#note-{k}" id="noteref-{k}" epub:type="noteref" role="doc-noteref">{k}</a>'
        x=re.sub(r'@@N([^@]+)@@',rep,x); open(p,'w').write(x); etree.parse(p)
    li=[]
    for k,nid in enumerate(order,1):
        ps=clean(notes[nid]); ps[-1]+=f' <a href="{where[nid]}#noteref-{k}" epub:type="backlink" role="doc-backlink">↩</a>'
        li.append(f'<li id="note-{k}" epub:type="endnote">'+''.join(f'<p>{p}</p>' for p in ps)+'</li>')
    x=f'''<?xml version="1.0" encoding="utf-8"?>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" epub:prefix="z3998: http://www.daisy.org/z3998/2012/vocab/structure/" lang="{NLANG}" xml:lang="{NLANG}">
<head><title>{NHEAD}</title></head>
<body epub:type="backmatter">
<section id="endnotes" role="doc-endnotes" epub:type="endnotes">
<h2 epub:type="title">{NHEAD}</h2>
<ol>
{chr(10).join(li)}
</ol>
</section>
</body>
</html>
'''
    etree.fromstring(x.encode()); open(f'{src}/text/endnotes.xhtml','w').write(x)
    spine.append('endnotes.xhtml'); json.dump(spine,open(f'{src}/spine.json','w'),indent=1)
    toc=json.load(open(f'{src}/toc.json')); toc.append({'t':NHEAD,'h':'text/endnotes.xhtml','c':[]}); json.dump(toc,open(f'{src}/toc.json','w'),indent=1,ensure_ascii=False)
    print(len(order),'endnotes; unused',len(notes)-len(order))
