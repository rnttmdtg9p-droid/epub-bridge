"""kwmatch(textdir, doc, regex, minidx=4) -> rawmatch window of first paragraph (index>=minidx) matching regex"""
import re,sys
from lxml import etree
sys.path.insert(0,__file__.rsplit('/',1)[0])
from rawmatch import rawmatch
def kwmatch(td,doc,rx,minidx=4):
    ps=list(etree.parse(f'{td}/{doc}').iter('{http://www.w3.org/1999/xhtml}p'))
    for j,p in enumerate(ps):
        if j>=minidx and re.search(rx,''.join(p.itertext())): return rawmatch(td,doc,j),j
    return None,None
