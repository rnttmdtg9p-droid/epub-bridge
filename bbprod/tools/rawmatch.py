"""rawmatch.py SRC_TEXT_DIR DOC IDX -> first clean 40-char window of paragraph IDX (raw itertext)."""
import re,sys
from lxml import etree
def rawmatch(textdir,doc,j):
    ps=list(etree.parse(f'{textdir}/{doc}').iter('{http://www.w3.org/1999/xhtml}p'))
    for jj in range(j,min(j+8,len(ps))):
        raw=''.join(ps[jj].itertext())
        for i in range(len(raw)-40):
            w=raw[i:i+40]
            if not re.search(r'[\n\t]|  ',w): return w
if __name__=='__main__': print(rawmatch(sys.argv[1],sys.argv[2],int(sys.argv[3])))
