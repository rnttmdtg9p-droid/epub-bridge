# prepia.py IAID FILEPREFIX DIR : DIR/ia/up/NNNN.png + ia/ocr/NNNN.txt (jp2 zip + djvu.xml, or pdf + djvu.txt)
import sys,os,subprocess,zipfile,glob,urllib.request,time
from lxml import etree
ID,FP,D=sys.argv[1:4]; I=D+'/ia'; os.makedirs(I+'/up',exist_ok=True); os.makedirs(I+'/ocr',exist_ok=True)
def get(name,out):
    if os.path.exists(out): return True
    u=f'https://archive.org/download/{ID}/{name}'
    for t in range(5):
        r=subprocess.run(['curl','-sfL','-A','BBClassicsBuild/1.0','-o',out,u])
        if r.returncode==0: return True
        if r.returncode==22: return False
        time.sleep(5)
    return False
if get(FP+'_jp2.zip',I+'/jp2.zip'):
    z=zipfile.ZipFile(I+'/jp2.zip'); names=sorted(n for n in z.namelist() if n.endswith('.jp2'))
    os.makedirs(I+'/jp2',exist_ok=True)
    for k,n in enumerate(names):
        out=f'{I}/up/{k:04d}.png'
        if os.path.exists(out): continue
        p=I+'/jp2/x.jp2'; open(p,'wb').write(z.read(n))
        subprocess.run(['convert',p,'-resize','1600x','-colorspace','Gray',out])
else:
    get(FP+'.pdf',I+'/book.pdf'); subprocess.run(['pdftoppm','-r','150','-gray','-png',I+'/book.pdf',I+'/pg'])
    for k,f in enumerate(sorted(glob.glob(I+'/pg-*.png'))): os.rename(f,f'{I}/up/{k:04d}.png')
if get(FP+'_djvu.xml',I+'/djvu.xml'):
    objs=list(etree.parse(I+'/djvu.xml').iter('OBJECT'))
    for k,o in enumerate(objs):
        L=[' '.join(w.text or '' for w in ln.iter('WORD')) for ln in o.iter('LINE')]
        open(f'{I}/ocr/{k:04d}.txt','w').write('\n'.join(L))
else:
    get(FP+'_djvu.txt',I+'/djvu.txt'); pages=open(I+'/djvu.txt').read().split('\f')
    for k,p in enumerate(pages): open(f'{I}/ocr/{k:04d}.txt','w').write(p)
print(len(os.listdir(I+'/up')),'pages',len(os.listdir(I+'/ocr')),'ocr')
