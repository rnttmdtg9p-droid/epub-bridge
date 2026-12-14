import sys,re
from lxml import etree
X='{http://www.w3.org/1999/xhtml}p'
f,rx=sys.argv[1],sys.argv[2]; n=int(sys.argv[3]) if len(sys.argv)>3 else 5
ps=list(etree.parse(f).iter(X)); k=0
for i,p in enumerate(ps):
    t=''.join(p.itertext()); m=re.search(rx,t)
    if m:
        s=max(0,m.start()-110); print(i,len(ps),t[s:s+240].replace('\n',' ')); k+=1
        if k>=n: break
