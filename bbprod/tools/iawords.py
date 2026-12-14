import sys,re,urllib.request,time
from lxml import etree
id_=sys.argv[1]
u=f'https://archive.org/download/{id_}/{id_}_djvu.xml'
for i in range(5):
    try: d=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'BBClassicsBuild/1.0 (book production)'}),timeout=120).read(); break
    except Exception as e: time.sleep(10)
x=etree.fromstring(d)
for n,o in enumerate(x.iter('OBJECT')):
    w=len(list(o.iter('WORD'))); print(n,w)
