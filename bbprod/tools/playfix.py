"""SE play LEAD-12 fix: unwrap first scene section of each act (id moves to h3), drop 'Scene I' toc/ncx entries, renumber ncx.
usage: python3 playfix.py SE_DIR  (extracted SE epub root; then re-zip)"""
import sys,re,os
from lxml import etree
R=sys.argv[1]; T=os.path.join(R,'epub/text')
X='http://www.w3.org/1999/xhtml'; E='http://www.idpf.org/2007/ops'
removed=[]
for f in sorted(os.listdir(T)):
    if not f.startswith('act-'): continue
    p=os.path.join(T,f); t=etree.parse(p)
    for sec in t.iter('{%s}section'%X):
        if 'chapter' not in (sec.get('{%s}type'%E) or ''): continue
        kids=[c for c in sec if isinstance(c.tag,str)]
        nx=next((c for c in kids if c.tag!='{%s}h2'%X and c.tag!='{%s}hgroup'%X and c.tag!='{%s}header'%X),None)
        if nx is None or nx.tag!='{%s}section'%X: continue
        sid=nx.get('id'); h=next((c for c in nx if c.tag in('{%s}h3'%X,'{%s}hgroup'%X)),None)
        if h is not None: h.set('id',sid)
        i=sec.index(nx); nx.tail=None
        for j,c in enumerate(list(nx)): sec.insert(i+j,c)
        sec.remove(nx); removed.append(f'{f}#{sid}')
    t.write(p,xml_declaration=True,encoding='utf-8')
# toc.xhtml
p=os.path.join(R,'epub/toc.xhtml'); t=etree.parse(p)
for a in list(t.iter('{%s}a'%X)):
    if any(a.get('href','').endswith(r) for r in removed):
        li=a.getparent(); li.getparent().remove(li)
t.write(p,xml_declaration=True,encoding='utf-8')
p=os.path.join(R,'epub/toc.ncx'); t=etree.parse(p); N='http://www.daisy.org/z3986/2005/ncx/'
for c in list(t.iter('{%s}content'%N)):
    if any(c.get('src','').endswith(r) for r in removed):
        np_=c.getparent(); np_.getparent().remove(np_)
for k,np_ in enumerate(t.iter('{%s}navPoint'%N),1):
    np_.set('id',f'navpoint-{k}'); np_.set('playOrder',str(k))
t.write(p,xml_declaration=True,encoding='utf-8')
print('unwrapped',removed)
