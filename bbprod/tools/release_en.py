# usage: release_en.py NNN slug EPUBNAME "Title" "Author" "meta line"   (env DL=dl1)
import sys,os,shutil,base64
from PIL import Image
W=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DL=os.environ.get('DL','dl1')
n,slug,ep,title,author,meta=sys.argv[1:7]
import re as _re; meta=_re.sub(r'^EPUB 3 · [\d.]+ MB · Rank \d+ · ','',meta)
R=f'{W}/b/{n}'; D=f'/mnt/project-files/english-collection/{n}-{slug}/'
import subprocess
if subprocess.run(['python3',f'{W}/tools/bbqa.py',f'{R}/{ep}',f'{R}/book.json']).returncode!=0:
    sys.exit('RELEASE BLOCKED: bbqa.py house-style gate failed (see the .qa.json next to the EPUB)')
os.makedirs(D,exist_ok=True)
shutil.copy(f'{R}/{ep}',D); shutil.copy(f'{R}/cover/cover.jpg',D+f'{n}-{slug}_cover.jpg')
key=f'b{n}'
d=open(f'{R}/{ep}','rb').read();b=base64.b64encode(d).decode();k=0
for i in range(0,len(b),12000000): open(f'{W}/{DL}/{key}.part{k}.b64.txt','w').write(b[i:i+12000000]); k+=1
Image.open(f'{R}/cover/cover.jpg').convert('RGB').resize((400,614),Image.LANCZOS).save(f'{W}/{DL}/{key}-cover.jpg',quality=85)
mb=f'{len(d)/1e6:.1f}'
sec=f'''<section class="book" data-key="{key}" data-parts="{k}" data-file="{ep}">
  <img class="cover" src="{key}-cover.jpg" alt="Cover of {title}">
  <div class="info">
    <h2>{title}</h2>
    <p class="author">{author}</p>
    <p class="meta">EPUB 3 · {mb} MB · Rank {int(n)} · {meta}</p>
    <button type="button">Save EPUB</button>
    <p class="status" role="status"></p>
  </div>
</section>
'''
h=open(f'{W}/{DL}/index.html').read()
assert f'data-key="{key}"' not in h
import re
later=[m for m in re.finditer(r'<section class="book" data-key="b(\d+)"',h) if int(m.group(1))>int(n)]
pos=later[0].start() if later else h.index('<footer')
open(f'{W}/{DL}/index.html','w').write(h[:pos]+sec+h[pos:])
print('parts',k,'MB',mb,[f'{key}.part{i}.b64.txt' for i in range(k)]+[f'{key}-cover.jpg'])
