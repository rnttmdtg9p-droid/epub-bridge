import sys,json,re,os
from PIL import Image
src,n,t,a,f,u=sys.argv[1:7]
s=open(src,encoding='utf-8').read()
L=json.loads(s[s.index('['):s.rindex(']')+1])
L=[b for b in L if b['n']!=n]
sz=os.path.getsize(f'/home/user/W/b/fr{n}/{f}')/1e6
L.append({"n":n,"t":t,"a":a,"f":f,"c":f"covers/{n}.jpg","u":u,"s":f"{sz:.1f}".replace('.',',')+" MB"})
L.sort(key=lambda b:b['n'])
open('/home/user/W/pg1b/books.js','w').write('window.BOOKS='+json.dumps(L,ensure_ascii=False)+';\n')
im=Image.open(f'/home/user/W/b/fr{n}/cover/cover.jpg').convert('RGB'); im=im.resize((440,round(440*im.height/im.width)))
im.save(f'/home/user/W/pg1b/covers/{n}.jpg',quality=82)
print(len(L))
