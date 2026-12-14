"""dcfix.py IN.epub OUT.epub -- unwrap a chapter's first nested subsection so the chapter opens on prose (drop cap).
Subsection header with number only ("I") is dropped and its TOC entries removed; a titled one is kept as an
in-flow line (bb-chapter-argument) carrying the same id so TOC links stay valid."""
import sys,zipfile,re
from lxml import etree
X='{http://www.w3.org/1999/xhtml}'
src,dst=sys.argv[1],sys.argv[2]
z=zipfile.ZipFile(src); names=z.namelist(); data={n:z.read(n) for n in names}
dropped=[]; fixed=[]; retarget=[]
def match_close(s,pos,tag):
    d=1; rx=re.compile(r'<(/?)%s\b[^>]*?(/?)>'%tag)
    for m in rx.finditer(s,pos):
        if m.group(2): continue
        d+= -1 if m.group(1) else 1
        if d==0: return m.start(),m.end()
    raise Exception('unbalanced')
for n in names:
    if not n.startswith('OEBPS/text/') or not n.endswith('.xhtml') or '/bb-' in n: continue
    s=data[n].decode(); changed=False
    while True:
        r=etree.fromstring(s.encode()); hit=None
        for sec in r.iter(X+'section',X+'article'):
            if 'chapter' not in (sec.get('{http://www.idpf.org/2007/ops}type') or ''): continue
            kids=[k for k in sec if isinstance(k.tag,str)]
            h=[i for i,k in enumerate(kids) if k.tag==X+'header' and 'bb-opening-page' in (k.get('class') or '')]
            if not h: continue
            nx=kids[h[0]+1] if len(kids)>h[0]+1 else None
            if nx is not None and nx.tag in (X+'section',X+'article'): hit=nx.get('id'); break
        if not hit: break
        m=re.search(r'<(section|article) id="%s"[^>]*>'%re.escape(hit),s); tag=m.group(1)
        hm=re.compile(r'\s*<header class="bb-opening-page">(.*?)</header>',re.S).match(s,m.end())
        if hm is None:   # headerless first subsection: just unwrap it
            cs,ce=match_close(s,m.end(),tag); s=s[:m.start()]+s[m.end():cs]+s[ce:]; changed=True; fixed.append((n.split('/')[-1],hit,False)); continue
        inner=hm.group(1); hid=re.search(r'id="([^"]+)"',inner).group(1)
        title=re.search(r'<span class="bb-chapter-title[^"]*">(.*?)</span>',inner)
        cs,ce=match_close(s,hm.end(),tag)
        if title:
            repl='\n<p class="bb-chapter-argument">%s</p>'%title.group(1)
            ph=re.search(r'<h1 [^>]*id="([^"]+)"',s[s.rfind('<header class="bb-opening-page">',0,m.start()):m.start()]).group(1)
            retarget.append((n.split('/')[-1],hid,ph))
        else:
            repl=''; dropped.append((n.split('/')[-1],hid))
        s=s[:m.start()]+repl+s[hm.end():cs]+s[ce:]; changed=True; fixed.append((n.split('/')[-1],hit,bool(title)))
    if changed: data[n]=s.encode()
# TOC: titled subsection links now go to the chapter's own heading
for n in names:
    if n.endswith(('nav.xhtml','bb-contents.xhtml','toc.ncx')):
        s=data[n].decode()
        for f,hid,ph in retarget: s=s.replace(f+'#'+hid+'"',f+'#'+ph+'"')
        data[n]=s.encode()
# TOC cleanup for dropped headers
for n in names:
    if n.endswith('nav.xhtml') or n.endswith('bb-contents.xhtml'):
        s=data[n].decode()
        for f,hid in dropped:
            s,k=re.subn(r'\s*<li>\s*<a href="(?:text/)?%s#%s">.*?</a>\s*</li>'%(re.escape(f),re.escape(hid)),'',s,flags=re.S)
            assert k==1,(n,f,hid,k)
        s=re.sub(r'<ol>\s*</ol>','',s); data[n]=s.encode()
    if n.endswith('toc.ncx'):
        r=etree.fromstring(data[n]); N='{http://www.daisy.org/z3986/2005/ncx/}'
        for f,hid in dropped:
            hits=[np for np in r.iter(N+'navPoint') if np.find(N+'content').get('src').split('/')[-1]==f+'#'+hid]
            assert len(hits)==1,(f,hid,len(hits))
            np=hits[0]; par=np.getparent()
            for ch in np.findall(N+'navPoint'): np.addprevious(ch)   # keep any children
            par.remove(np)
        seen={}
        for np in r.iter(N+'navPoint'):
            k=np.find(N+'content').get('src')
            if k not in seen: seen[k]=len(seen)+1
            np.set('playOrder',str(seen[k]))
        data[n]=etree.tostring(r,xml_declaration=True,encoding='utf-8')
zo=zipfile.ZipFile(dst,'w')
zo.writestr(zipfile.ZipInfo('mimetype'),data['mimetype'],compress_type=zipfile.ZIP_STORED)
for n in names:
    if n!='mimetype': zo.writestr(n,data[n],compress_type=zipfile.ZIP_DEFLATED)
zo.close()
print(len(fixed),'unwrapped;',len(dropped),'number-only headers dropped')
