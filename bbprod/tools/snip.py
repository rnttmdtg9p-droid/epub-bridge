import sys
from lxml import etree
X='{http://www.w3.org/1999/xhtml}p'
for a in sys.argv[2:]:
    c,j=a.split(':'); ps=list(etree.parse(f'{sys.argv[1]}/chapter-{c}.xhtml').iter(X))
    print(a,''.join(ps[int(j)].itertext())[:220].replace('\n',' '));print()
