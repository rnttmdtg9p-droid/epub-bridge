# pgadd.py DIR N "Title" "Author" FILE.epub BLOBID  -> adds entry to DIR/books.js and DIR/covers/N.jpg (cover from b/frN/cover/cover.jpg)
import sys,json,re,os
from PIL import Image
D,N,t,a,f,blob=sys.argv[1:7]
s=open(f'{D}/books.js').read(); arr=json.loads(s[s.index('['):s.rindex(']')+1])
ep=f'/home/user/W/b/fr{N}/{f}'; sz=os.path.getsize(ep)/1048576
arr=[x for x in arr if x['n']!=N]
arr.append({"n":N,"t":t,"a":a,"f":f,"c":f"covers/{N}.jpg","u":f"/_blob/{blob}","s":f"{sz:.1f} MB".replace('.',',')})
arr.sort(key=lambda x:x['n'])
open(f'{D}/books.js','w').write('window.BOOKS='+json.dumps(arr,ensure_ascii=False)+';\n')
im=Image.open(f'/home/user/W/b/fr{N}/cover/cover.jpg').convert('RGB'); w=440; im=im.resize((w,round(im.height*w/im.width)),Image.LANCZOS); im.save(f'{D}/covers/{N}.jpg',quality=82)
print(len(arr))
