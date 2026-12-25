"""Post-process a built EPUB: drop SE -2x srcset images, keep one downscaled copy (from the 2x source).
usage: python3 se2x.py BOOK.epub [maxw=1000] [colors=16]"""
import sys,zipfile,re,io,os
from PIL import Image
p=sys.argv[1]; MW=int(sys.argv[2]) if len(sys.argv)>2 else 1000; NC=int(sys.argv[3]) if len(sys.argv)>3 else 16
z=zipfile.ZipFile(p); names=z.namelist(); data={n:z.read(n) for n in names}; z.close()
two={n for n in names if re.search(r'-2x\.(png|jpg)$',n)}
out={}
for n in names:
    if n in two: continue
    b=data[n]
    if n.endswith('.xhtml'): b=re.sub(rb'\s+srcset="[^"]*"',b'',b)
    elif n.endswith('.opf'): b=re.sub(rb'\s*<item [^>]*href="[^"]*-2x\.(png|jpg)"[^>]*/>',b'',b)
    else:
        m=re.match(r'(.*)\.(png|jpg)$',n)
        if m and m.group(1)+'-2x.'+m.group(2) in two:
            im=Image.open(io.BytesIO(data[m.group(1)+'-2x.'+m.group(2)]))
            if im.width>MW: im=im.resize((MW,round(im.height*MW/im.width)),Image.LANCZOS)
            buf=io.BytesIO()
            if m.group(2)=='png':
                im=im.convert('RGBA')
                if NC: im=im.quantize(NC,method=Image.FASTOCTREE)
                im.save(buf,'PNG',optimize=True)
            else: im.convert('RGB').save(buf,'JPEG',quality=80)
            b=buf.getvalue()
    out[n]=b
tmp=p+'.tmp'
with zipfile.ZipFile(tmp,'w') as w:
    w.writestr(zipfile.ZipInfo('mimetype'),out.pop('mimetype'),compress_type=zipfile.ZIP_STORED)
    for n,b in out.items(): w.writestr(n,b,compress_type=zipfile.ZIP_DEFLATED)
os.replace(tmp,p); print('se2x',len(two),'dropped',os.path.getsize(p))
