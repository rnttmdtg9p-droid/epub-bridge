# spread.py LEFT RIGHT OUT y0 y1 [outer=60] -- join two facing pages into one plate; rows y0..y1 in both pages (scaled to common height)
import sys
from PIL import Image
L=Image.open(sys.argv[1]).convert('RGB'); R=Image.open(sys.argv[2]).convert('RGB')
y0,y1=int(sys.argv[4]),int(sys.argv[5]); o=int(sys.argv[6]) if len(sys.argv)>6 else 60
H=min(L.size[1],R.size[1]); L=L.resize((L.size[0]*H//L.size[1],H)); R=R.resize((R.size[0]*H//R.size[1],H))
l=L.crop((o,y0,L.size[0],y1)); r=R.crop((0,y0,R.size[0]-o,y1))
S=Image.new('RGB',(l.size[0]+r.size[0],y1-y0)); S.paste(l,(0,0)); S.paste(r,(l.size[0],0))
S.save(sys.argv[3],quality=90); print(sys.argv[3],S.size)
