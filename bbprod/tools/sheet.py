import sys
from PIL import Image
out=sys.argv[1]; fs=sys.argv[2:]; H=420
ims=[Image.open(f).convert('RGB') for f in fs]; ims=[i.resize((int(i.width*H/i.height),H)) for i in ims]
rows=[];row=[];w=0
for i in ims:
    if w+i.width>2400 and row: rows.append(row);row=[];w=0
    row.append(i); w+=i.width
rows.append(row)
s=Image.new('RGB',(max(sum(i.width for i in r) for r in rows),H*len(rows)),'white')
for k,r in enumerate(rows):
    x=0
    for i in r: s.paste(i,(x,k*H)); x+=i.width
s.save(out,quality=85)
