# usage: reisbn_en.py IN.epub OUT.epub ISBN13
import zipfile,sys,re
src,dst,isbn=sys.argv[1:4]
def chk(i):
    s=sum(int(c)*(1 if k%2==0 else 3) for k,c in enumerate(i[:12])); return (10-s%10)%10==int(i[12])
assert len(isbn)==13 and chk(isbn), isbn
assert isbn.startswith('97818347'), isbn
hy=f'{isbn[:3]}-{isbn[3]}-{isbn[4:9]}-{isbn[9:12]}-{isbn[12]}'
zi=zipfile.ZipFile(src); names=zi.namelist(); assert names[0]=='mimetype'
hits={}
with zipfile.ZipFile(dst,'w') as zo:
    zo.writestr(zipfile.ZipInfo('mimetype'),zi.read('mimetype'),compress_type=zipfile.ZIP_STORED)
    for n in names[1:]:
        b=zi.read(n)
        if n.endswith(('.opf','.xhtml','.ncx','.html','.xml')):
            t=b.decode('utf-8'); o=t
            t=t.replace('<dc:identifier id="isbn">9780000000002</dc:identifier>',f'<dc:identifier id="isbn">{isbn}</dc:identifier>')
            t=t.replace(' (provisional placeholder ISBN, to be replaced)','')
            t=t.replace('978-0-00-000000-2',hy).replace('9780000000002',isbn)
            if n.endswith('.opf'): t=re.sub(r'(<meta property="dcterms:modified">)[^<]+(</meta>)',r'\g<1>2026-11-17T02:00:00Z\g<2>',t)
            if t!=o: hits[n]=1
            assert 'placeholder' not in t.lower() or n.endswith('.css'), (n,'placeholder left')
            b=t.encode('utf-8')
        zo.writestr(zi.getinfo(n),b,compress_type=zipfile.ZIP_DEFLATED)
print(dst.rsplit('/',1)[-1],hy,len(hits),'files changed')
