import sys,glob
from PIL import Image
d=sys.argv[1]; fs=sorted(glob.glob(d+'/img/p*.png'))
W=Image.new('RGB',(1200,900),'white')
for i,f in enumerate(fs[:8]):
    im=Image.open(f).convert('RGB'); im.thumbnail((300,225)); W.paste(im,((i%4)*300,(i//4)*225))
try:
    c=Image.open(d+'/cover/art.png').convert('RGB'); c.thumbnail((300,450)); W.paste(c,(0,450))
except Exception as e: pass
W.save(sys.argv[2])
