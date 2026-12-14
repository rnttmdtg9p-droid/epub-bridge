import json,os,sys,io,base64,urllib.request,concurrent.futures as cf
from PIL import Image
os.chdir(sys.argv[1]); os.makedirs('edge',exist_ok=True)
SYS=("You read a cropped strip of a scanned Italian book page (1894). Transcribe exactly the printed body text lines visible in the strip, in order, one printed line per output line, keeping hyphens at line ends and all punctuation. "
"Ignore the running head line (book title / 'Atto ..., Scena ...') and page numbers. Do not add anything. Answer JSON {\"lines\": [..]}")
def b64(im):
    b=io.BytesIO(); im.save(b,'JPEG',quality=85); return base64.b64encode(b.getvalue()).decode()
def call(a):
    n,part=a; out=f'edge/{n}_{part}.json'
    if os.path.exists(out): return n,part,'cached'
    im=Image.open(f'up/{n}.png').convert('L'); w,h=im.size
    im=im.crop((0,0,w,int(h*.27))) if part=='top' else im.crop((0,int(h*.75),w,h))
    body={'model':'gpt-4.1','temperature':0,'response_format':{'type':'json_object'},
      'messages':[{'role':'system','content':SYS},{'role':'user','content':[{'type':'image_url','image_url':{'url':'data:image/jpeg;base64,'+b64(im),'detail':'high'}}]}]}
    for t in range(4):
        try:
            r=urllib.request.Request('https://api.openai.com/v1/chat/completions',data=json.dumps(body).encode(),headers={'Authorization':'Bearer '+os.environ['OPENAI_API_KEY'],'Content-Type':'application/json'})
            d=json.load(urllib.request.urlopen(r,timeout=300))
            json.dump(json.loads(d['choices'][0]['message']['content']),open(out,'w'),ensure_ascii=False); return n,part,'ok'
        except Exception as e: err=e
    return n,part,'ERR %s'%err
ns=['%04d'%i for i in range(int(sys.argv[2]),int(sys.argv[3])+1)]
with cf.ThreadPoolExecutor(8) as ex:
    for r in ex.map(call,[(n,p) for n in ns for p in ('top','bot')]): print(*r,flush=True)
