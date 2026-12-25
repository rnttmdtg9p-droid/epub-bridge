import sys,re,glob
from lxml import etree
X='{http://www.w3.org/1999/xhtml}p'
td=sys.argv[1]
for pat in sys.argv[2:]:
    hits=[]
    for f in sorted(glob.glob(td+'/chapter-*.xhtml'),key=lambda s:int(re.search(r'(\d+)\.x',s).group(1))):
        ps=list(etree.parse(f).iter(X))
        for k,p in enumerate(ps):
            t=''.join(p.itertext())
            if re.search(pat,t,re.I): hits.append((re.search(r'(\d+)\.x',f).group(1),k))
    print(pat,'->',hits[:12])
