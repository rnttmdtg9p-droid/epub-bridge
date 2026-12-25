python3 -c "
from PIL import Image
ims=[Image.open(f'img/p{i:02d}.png').convert('RGB') for i in range(1,$1+1)]+[Image.open('cover/art.png').convert('RGB')]
W=400
th=[im.resize((W,int(im.height*W/im.width))) for im in ims]
H=max(t.height for t in th); cols=6; rows=(len(th)+cols-1)//cols
sheet=Image.new('RGB',(W*cols,H*rows),'white')
for i,t in enumerate(th): sheet.paste(t,((i%cols)*W,(i//cols)*H))
sheet.save('/tmp/sheet.jpg',quality=80)"
