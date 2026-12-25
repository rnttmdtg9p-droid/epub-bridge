import sys,re
from lxml import etree
X='{http://www.w3.org/1999/xhtml}p'
d=sys.argv[1]
for f,pat in zip(sys.argv[2::2],sys.argv[3::2]):
    ps=list(etree.parse(f'{d}/{f}.xhtml').iter(X))
    for k,p in enumerate(ps):
        t=''.join(p.itertext())
        m=re.search(pat,t,re.I)
        if m: print(f,k,len(ps),'…',t[max(0,m.start()-80):m.start()+120].replace('\n',' '))
