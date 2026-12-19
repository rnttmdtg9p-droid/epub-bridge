# usage: wpport.py lang Title out.jpg [width]  -> Wikipedia lead image via thumb.wikimedia.org; prints source file page
import sys,json,subprocess,urllib.parse,re,time
lang,title,out=sys.argv[1:4]; w=sys.argv[4] if len(sys.argv)>4 else '960'
UA='BBBot/1.0'
def cu(u,o=None):
    a=['curl','-s','-L','-m','40','-A',UA,u]+(['-o',o,'-w','%{http_code}'] if o else [])
    return subprocess.run(a,capture_output=True)
for i in range(4):
    r=cu(f'https://{lang}.wikipedia.org/api/rest_v1/page/summary/{urllib.parse.quote(title)}')
    try: d=json.loads(r.stdout); break
    except Exception: time.sleep(5)
else: sys.exit('no summary')
o=d.get('originalimage',{}).get('source','')
m=re.match(r'https://upload.wikimedia.org/wikipedia/(\w+)/(\w)/(\w\w)/([^/?]+)',o)
print(o.split('?')[0],d.get('originalimage',{}).get('width'))
if not m: sys.exit('no image')
pr,a,ab,fn=m.groups()
ext=fn.rsplit('.',1)[-1].lower()
u=f'https://thumb.wikimedia.org/wikipedia/{pr}/thumb/{a}/{ab}/{fn}/{w}px-{fn}'
if ext in('svg','tif','tiff','png'): u+='.jpg' if ext in('svg','tif','tiff') else ''
for i in range(4):
    r=cu(u,out)
    if r.stdout[-3:]==b'200': print('ok',u); break
    time.sleep(8)
