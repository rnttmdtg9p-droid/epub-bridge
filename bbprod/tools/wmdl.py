"""wmdl.py OUT NAME [width] : download a Commons file via Special:FilePath with retries, fallback to md5 thumb"""
import sys,subprocess,time,hashlib,urllib.parse
from PIL import Image
out,name=sys.argv[1],sys.argv[2]; w=sys.argv[3] if len(sys.argv)>3 else '1600'
u=name.replace(' ','_'); q=urllib.parse.quote(u); h=hashlib.md5(u.encode()).hexdigest()
urls=[f'https://commons.wikimedia.org/wiki/Special:FilePath/{q}?width={w}',f'https://upload.wikimedia.org/wikipedia/commons/thumb/{h[0]}/{h[:2]}/{q}/{w}px-{q}',f'https://upload.wikimedia.org/wikipedia/commons/{h[0]}/{h[:2]}/{q}']
for t in range(8):
    for url in urls:
        subprocess.run(['curl','-sL','-A','BBClassicsBuild/1.0 (book production)','-o',out,url],timeout=120)
        try: im=Image.open(out); im.load(); print(out,im.size); sys.exit(0)
        except Exception: time.sleep(4)
    time.sleep(10*(t+1))
print(out,'FAIL'); sys.exit(1)
