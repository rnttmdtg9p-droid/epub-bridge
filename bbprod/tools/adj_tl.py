# adj_tl.py DIR A B : settle disagreements between vis/ (pass 1) and vis2/ (pass 2) by asking a third reading of the page image
# for each disputed spot only; writes the settled page to visf/N.json (pass 1 text with the disputed spots replaced).
import json,re,sys,os,io,base64,difflib,unicodedata,urllib.request,concurrent.futures as cf
from PIL import Image
D,A,B=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); os.chdir(D); os.makedirs('visf',exist_ok=True)
TOK=re.compile(r"[\w’'-]+|[^\w\s*]")
def toks(t):
    t=unicodedata.normalize('NFC',t); out=[]
    for m in TOK.finditer(t):
        ls=t.rfind('\n',0,m.start())+1
        if m.start()==ls and (t[ls:ls+1]=='#' or t[ls:ls+2]=='+ '): continue   # prefix mark
        if t[ls:ls+1]=='#' and m.start()==ls+1: continue
        out.append((m.group(0).replace('\u0303',''),m.start(),m.end()))
    return out
SYS=("You check a scanned page of an early 20th-century Tagalog book. Two transcriptions disagree at some spots. For each numbered spot, "
"look at the image and give the exact printed text for the bracketed part: the letters and accents exactly as printed (á é í ó ú à â ñ etc.), "
"punctuation exactly as printed; ignore the tilde over g (write plain ng/mga). Usually one of the two options is right; if neither, give what is printed. "
"If a word is split by a line-end hyphen in print, give the joined word without the hyphen unless the hyphen is part of the word (like pag-ibig). "
"Answer JSON {\"1\": \"text\", \"2\": \"text\", ...} with exactly one entry per spot (empty string if the bracket should be empty).")
def call(n):
    out=f'visf/{n}.json'
    if os.path.exists(out): return n,'cached'
    t1=json.load(open(f'vis/{n}.json'))['text']
    try: t2=json.load(open(f'vis2/{n}.json'))['text']
    except FileNotFoundError: json.dump({'text':t1,'adj':[]},open(out,'w'),ensure_ascii=False); return n,'no vis2'
    a=toks(t1); b=toks(t2)
    sm=difflib.SequenceMatcher(None,[x[0] for x in a],[x[0] for x in b],autojunk=False)
    spots=[(i1,i2,j1,j2) for op,i1,i2,j1,j2 in sm.get_opcodes() if op!='equal']
    if not spots: json.dump({'text':t1,'adj':[]},open(out,'w'),ensure_ascii=False); return n,'same'
    q=[]
    for k,(i1,i2,j1,j2) in enumerate(spots,1):
        pre=' '.join(x[0] for x in a[max(0,i1-4):i1]); post=' '.join(x[0] for x in a[i2:i2+4])
        q.append(f'{k}. …{pre} [ {" ".join(x[0] for x in a[i1:i2]) or "(nothing)"}  OR  {" ".join(x[0] for x in b[j1:j2]) or "(nothing)"} ] {post}…')
    im=Image.open(f'img/{n}.jpg').convert('L'); bb=io.BytesIO(); im.save(bb,'JPEG',quality=85)
    body={'model':os.environ.get('AMODEL','gpt-5.5'),'response_format':{'type':'json_object'},'reasoning_effort':'medium',
      'messages':[{'role':'system','content':SYS},{'role':'user','content':[{'type':'text','text':'\n'.join(q)},
      {'type':'image_url','image_url':{'url':'data:image/jpeg;base64,'+base64.b64encode(bb.getvalue()).decode(),'detail':'original'}}]}]}
    for t in range(4):
        try:
            r=urllib.request.Request('https://api.openai.com/v1/chat/completions',data=json.dumps(body).encode(),headers={'Authorization':'Bearer '+os.environ['OPENAI_API_KEY'],'Content-Type':'application/json'})
            ans=json.loads(json.load(urllib.request.urlopen(r,timeout=300))['choices'][0]['message']['content']); break
        except Exception as e: err=e
    else: return n,'ERR %s'%err
    # apply from the end so offsets stay valid
    txt=t1; log=[]
    for k,(i1,i2,j1,j2) in reversed(list(enumerate(spots,1))):
        v=ans.get(str(k))
        if v is None: continue
        old=' '.join(x[0] for x in a[i1:i2])
        if v.replace(' ','')==old.replace(' ',''): continue
        if i1<i2: s,e=a[i1][1],a[i2-1][2]
        else:
            s=e=(a[i1-1][2] if i1>0 else 0); v=(' '+v if v and v[0].isalnum() else v)
        # rejoin punctuation spacing like the original
        v=re.sub(r'\s+([,.;:!?)”’])',r'\1',v); v=re.sub(r'([¡¿(“])\s+',r'\1',v)
        log.append((old,v)); txt=txt[:s]+v+txt[e:]
    json.dump({'text':txt,'adj':log[::-1]},open(out,'w'),ensure_ascii=False); return n,f'{len(spots)} spots, {len(log)} changed'
with cf.ThreadPoolExecutor(8) as ex:
    for n,s in ex.map(call,[n for n in range(A,B+1) if os.path.exists(f'vis/{n}.json')]):
        if not s.startswith(('same','cached','no vis2')): print(n,s,flush=True)
print('done',A,B)
