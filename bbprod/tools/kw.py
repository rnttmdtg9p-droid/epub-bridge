import sys,re
from lxml import etree
f,pat=sys.argv[1],sys.argv[2]
ps=[p for p in etree.parse(f).iter('{http://www.w3.org/1999/xhtml}p') if p.getparent().tag.endswith('section')]
for k,p in enumerate(ps):
    t=''.join(p.itertext())
    if re.search(pat,t,re.I): print(k,t[:160])
