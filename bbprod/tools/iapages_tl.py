"""iapages_tl.py IAID DIR -> DIR/ia/pages.json: djvu OCR text per leaf (index n = IA page/n{n} image), lines joined by \\n.
Tagalog scan pipeline (2027-01-02). If the item has no djvu.xml (e.g. acr8765.0001), writes empty drafts."""
import sys,os,json,urllib.request,time
from lxml import etree
I,D=sys.argv[1],sys.argv[2]; os.makedirs(D+'/ia',exist_ok=True)
def get(u):
    for i in range(6):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'BBClassicsBuild/1.0 (book production)'}),timeout=180).read()
        except Exception as e: err=e; time.sleep(8*(i+1))
    return None
x=get(f'https://archive.org/download/{I}/{I}_djvu.xml')
meta=json.loads(get(f'https://archive.org/metadata/{I}'))
nimg=int(meta['metadata'].get('imagecount',0))
pages=[]
if x:
    for o in etree.fromstring(x).iter('OBJECT'):
        lines=[' '.join(w.text or '' for w in l.iter('WORD')) for l in o.iter('LINE')]
        pages.append('\n'.join(lines))
if not pages: pages=['']*nimg
json.dump(pages,open(D+'/ia/pages.json','w'),ensure_ascii=False)
print(I,'leaves',len(pages),'imagecount',nimg,'words',sum(len(p.split()) for p in pages))
