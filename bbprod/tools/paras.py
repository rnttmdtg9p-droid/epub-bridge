# usage: paras.py SE.epub DOC.xhtml [pattern]  -> list top-level paragraph indexes (same rule as builder)
import sys,zipfile,re
from lxml import etree
X='http://www.w3.org/1999/xhtml'
z=zipfile.ZipFile(sys.argv[1]); t=z.read('epub/text/'+sys.argv[2])
tree=etree.fromstring(t)
paras=[q for q in tree.iter('{%s}p'%X) if q.getparent().tag in ('{%s}section'%X,'{%s}article'%X,'{%s}div'%X) and q.getparent().get('class','').find('epigraph')<0]
pat=sys.argv[3] if len(sys.argv)>3 else None
for i,p in enumerate(paras):
    s=re.sub(r'\s+',' ',''.join(p.itertext())).strip()
    if not pat or re.search(pat,s,re.I): print(i,s[:150])
print('total',len(paras))
