"""okidx(td,doc,j): smallest j'>=j whose paragraph has >=3 substantive (>=40 chars) <p> siblings up to and including it (builder SCENE-02 gate)."""
from lxml import etree
X='{http://www.w3.org/1999/xhtml}p'
def okidx(td,doc,j):
    ps=list(etree.parse(f'{td}/{doc}').iter(X))
    while j<len(ps):
        p=ps[j]; n=sum(1 for c in p.itersiblings(preceding=True) if c.tag==X and len(''.join(c.itertext()).strip())>=40)+1
        if n>=3: return j
        j+=1
    return None
