import sys,urllib.request,time
from lxml import etree
id_=sys.argv[1]; want=[int(x) for x in sys.argv[2].split(',')]
u=f'https://archive.org/download/{id_}/{id_}_djvu.xml'
for i in range(5):
    try: d=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'BBClassicsBuild/1.0 (book production)'}),timeout=120).read(); break
    except Exception: time.sleep(10)
objs=list(etree.fromstring(d).iter('OBJECT'))
for n in want:
    for k in range(n+1,n+4):
        ws=' '.join(w.text or '' for w in objs[k].iter('WORD'))
        if len(ws)>20: print(n,'->',k,ws[:110]); break
