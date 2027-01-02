# fix_tl.py DIR A B : re-read pages that chk_tl flags in visf/ (missing first/last lines, word-count ratio, page-end hyphen) with a
# stronger reading; keeps the new text when it is closer to the djvu word count. Originals saved as visf/N.pre.json.
import json,re,sys,os,io,base64,subprocess,urllib.request,unicodedata,concurrent.futures as cf
from PIL import Image
D,A,B=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
T=os.path.dirname(os.path.abspath(__file__))
out=subprocess.run(['python3',T+'/chk_tl.py',D,str(A),str(B),'visf'],capture_output=True,text=True).stdout
flag={int(l.split()[0]):l for l in out.splitlines() if l.strip() and l.split()[0].isdigit()}
os.chdir(D); P=json.load(open('ia/pages.json'))
src=open(T+'/visprose_tl.py').read(); DESC=open('desc.txt').read().strip() if os.path.exists('desc.txt') else 'Tagalog book'
exec(src[src.index('SYS=('):src.index('def img')].replace('"+DESC+"',DESC.replace('"','')))
def toks(s): s=unicodedata.normalize('NFD',s); s=re.sub(r'[\u0300-\u036f]','',s).lower(); return re.findall(r"[a-z]{3,}",s)
def call(n):
    old=json.load(open(f'visf/{n}.json'))
    im=Image.open(f'img/{n}.jpg').convert('L'); b=io.BytesIO(); im.save(b,'JPEG',quality=85)
    note=("A previous transcription of this page was flagged: "+flag[n].split(' ',1)[1]+". It may have skipped lines at the top or bottom or "
          "invented a hyphenated fragment from the next page. Transcribe EVERY printed body line from the first to the last, and end with '-' only if the last printed line really ends with a hyphen.")
    body={'model':'gpt-5.5','response_format':{'type':'json_object'},'reasoning_effort':'medium','messages':[{'role':'system','content':SYS},
      {'role':'user','content':[{'type':'text','text':note+'\n\nDRAFT OCR:\n'+P[n]},{'type':'image_url','image_url':{'url':'data:image/jpeg;base64,'+base64.b64encode(b.getvalue()).decode(),'detail':'original'}}]}]}
    for t in range(3):
        try:
            r=urllib.request.Request('https://api.openai.com/v1/chat/completions',data=json.dumps(body).encode(),headers={'Authorization':'Bearer '+os.environ['OPENAI_API_KEY'],'Content-Type':'application/json'})
            txt=json.loads(json.load(urllib.request.urlopen(r,timeout=300))['choices'][0]['message']['content'])['text']; break
        except Exception as e: txt=None
    if txt is None: return n,'ERR'
    dw=len(toks(P[n])); a=len(toks(old['text'])); c=len(toks(txt))
    if dw and abs(c-dw)<abs(a-dw):
        json.dump(old,open(f'visf/{n}.pre.json','w'),ensure_ascii=False); json.dump({'text':txt,'adj':old.get('adj',[]),'fixed':flag[n]},open(f'visf/{n}.json','w'),ensure_ascii=False)
        return n,f'replaced ({a}->{c}, djvu {dw})'
    return n,f'kept ({a} vs {c}, djvu {dw})'
with cf.ThreadPoolExecutor(8) as ex:
    for n,s in ex.map(call,sorted(flag)): print(n,s,'|',flag[n][:90],flush=True)
