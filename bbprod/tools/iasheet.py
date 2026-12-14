"""usage: iasheet.py OUT.jpg IDENT=start-end [...]  contact sheet of IA leaf thumbnails"""
import sys,subprocess,io
from PIL import Image,ImageDraw
UA="BBClassicsBuild/1.0 (book production)"
jobs=[]
for a in sys.argv[2:]:
    ident,rng=a.rsplit('=',1);s,e=map(int,rng.split('-'))
    jobs+=[(ident,k) for k in range(s,e+1)]
ims=[]
for ident,k in jobs:
    im=Image.new('RGB',(300,420),'red')
    for i in range(3):
        b=subprocess.run(['curl','-sLA',UA,f'https://archive.org/download/{ident}/page/n{k}_w300.jpg'],capture_output=True).stdout
        try: im=Image.open(io.BytesIO(b)).convert('RGB');break
        except Exception: pass
    im.thumbnail((300,420));c=Image.new('RGB',(300,445),'white');c.paste(im,(0,0));ImageDraw.Draw(c).text((5,425),f'{ident[:22]} n{k}',fill='black');ims.append(c)
cols=6;rows=(len(ims)+cols-1)//cols;S=Image.new('RGB',(cols*300,rows*445),'white')
for i,c in enumerate(ims): S.paste(c,((i%cols)*300,(i//cols)*445))
S.save(sys.argv[1],quality=80)
