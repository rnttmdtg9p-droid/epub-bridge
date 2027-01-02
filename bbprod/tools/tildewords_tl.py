# Find the few words printed with a tilde over g (or over n before g) on pages of a mostly plain-ng print (2027-01-02).
# usage: tildewords_tl.py DIR FROM TO -> DIR/tildewords.json {page: [words as printed, with g̃ or ñ]}
import json,os,sys,io,base64,urllib.request,concurrent.futures as cf,time
from PIL import Image
D,A,B=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); os.chdir(D)
OUT='tildewords.json'; res=json.load(open(OUT)) if os.path.exists(OUT) else {}
SYS=("This is a scanned page of a Tagalog book printed in 1918. Most words spelled with ng are printed plainly, but a few words carry a small tilde "
"over the g (g̃) or over the n (ñ) before a g. Look carefully at every word containing 'ng' and list ONLY the words that visibly carry such a tilde, "
"written exactly as printed with the tilde as g̃ (g + U+0303) or ñ. Do not list plain words, and do not list Spanish words with an ordinary ñ not followed by g (like señor, niño). "
"Answer JSON {\"words\": [...]} (empty list if none).")
def call(n):
    f=f'img/{n}.jpg'
    if not os.path.exists(f): return n,None
    im=Image.open(f).convert('L'); b=io.BytesIO(); im.save(b,'JPEG',quality=88); b64=base64.b64encode(b.getvalue()).decode()
    body={'model':os.environ.get('VMODEL','gpt-5.5'),'response_format':{'type':'json_object'},'reasoning_effort':'medium',
      'messages':[{'role':'system','content':SYS},{'role':'user','content':[{'type':'image_url','image_url':{'url':'data:image/jpeg;base64,'+b64,'detail':'original'}}]}]}
    for k in range(4):
        try:
            r=urllib.request.Request('https://api.openai.com/v1/chat/completions',data=json.dumps(body).encode(),headers={'Authorization':'Bearer '+os.environ['OPENAI_API_KEY'],'Content-Type':'application/json'})
            return n,json.loads(json.loads(urllib.request.urlopen(r,timeout=240).read())['choices'][0]['message']['content']).get('words',[])
        except Exception as e: time.sleep(5*(k+1)); err=e
    return n,{'error':str(err)}
todo=[n for n in range(A,B+1) if str(n) not in res or isinstance(res[str(n)],dict)]
with cf.ThreadPoolExecutor(12) as ex:
    for n,r in ex.map(call,todo):
        if r is not None: res[str(n)]=r
s=json.dumps(res,ensure_ascii=False,indent=0); open(OUT,'w').write(s)
hits={k:v for k,v in res.items() if v}
print(len(hits),'pages with tilde words;',sum(len(v) for v in hits.values() if isinstance(v,list)),'words')
print(json.dumps(dict(list(sorted(hits.items(),key=lambda x:int(x[0])))[:60]),ensure_ascii=False))
