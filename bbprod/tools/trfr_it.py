"""Translate a French BB src/ tree into Italian in place (paragraph-level, gpt-4.1).
usage: python3 trfr_it.py SRC_FR OUT_SRC GLOSSARY.txt [files...]
Caches translations in tr/<file>.json. Segments: <p ...>...</p> (not inside figure),
<h2>..</h2>, hgroup title p, endnote p (backlink kept)."""
import re,json,os,sys,urllib.request,concurrent.futures as cf,collections,time
SRCFR=sys.argv[1]; SRC=sys.argv[2]; GL=open(sys.argv[3]).read()
os.makedirs('tr',exist_ok=True)
SYS=("You are a literary translator from French into Italian. You translate a 19th-century French historical novel by Alexandre Dumas into fluent, elegant, natural Italian prose for a modern reader (a faithful literary translation, not a paraphrase): keep every sentence, every detail, the tone, irony and dialogue rhythm; do not summarise, omit or add anything. "
"Keep the dialogue dashes (— ) exactly where the French has them, and French quotation marks « » as « ». Use the typographic apostrophe ’. Use Italian forms for historical figures and titles as in the GLOSSARY; keep other French proper names (places, families) as in French unless the glossary says otherwise. Address forms: characters who say 'vous' to each other use 'voi' (period style), 'tu' stays 'tu'. Keep all HTML tags (<i>, </i>, <a ...>, <sup>, <br/>) exactly, in the corresponding place, with attributes unchanged.\n"
"You receive a JSON object {\"items\": [list of HTML fragments]}; answer with JSON {\"items\": [...]} containing the Italian translation of each fragment, SAME NUMBER of items in the same order.\n\nGLOSSARY:\n"+GL)
def call(items):
    body={'model':'gpt-4.1','temperature':0.2,'response_format':{'type':'json_object'},
      'messages':[{'role':'system','content':SYS},{'role':'user','content':json.dumps({'items':items},ensure_ascii=False)}]}
    for t in range(5):
        try:
            r=urllib.request.Request('https://api.openai.com/v1/chat/completions',data=json.dumps(body).encode(),headers={'Authorization':'Bearer '+os.environ['OPENAI_API_KEY'],'Content-Type':'application/json'})
            d=json.load(urllib.request.urlopen(r,timeout=600))
            out=json.loads(d['choices'][0]['message']['content'])['items']
            return out
        except Exception as e:
            err=e; time.sleep(3+5*t)
    raise RuntimeError(err)
def tags(s): return collections.Counter(re.findall(r'<[^>]+>',s))
def ok(a,b):
    if tags(a)!=tags(b): return False
    la,lb=len(re.sub('<[^>]+>','',a)),len(re.sub('<[^>]+>','',b))
    return la==0 or 0.6<lb/la<1.8
SEG=re.compile(r'(<h2[^>]*>)(.*?)(</h2>)|(<p(?: [^>]*)?>)(.*?)(</p>)',re.S)
def segs(x):
    body=x[x.index('<body'):]
    # skip text inside <figure>
    out=[]
    for m in SEG.finditer(x):
        if m.start()<x.index('<body'): continue
        pre=x[:m.start()]
        if pre.count('<figure')>pre.count('</figure>'): continue
        inner=m.group(2) if m.group(1) else m.group(5)
        if not re.sub(r'<[^>]+>','',inner).strip(): continue
        if re.fullmatch(r'[IVXLCDM]+\.?',inner.strip()): continue
        out.append((m.start(2) if m.group(1) else m.start(5), m.end(2) if m.group(1) else m.end(5), inner))
    return out
def do(fn):
    p=f'{SRC}/text/{fn}'; x=open(f'{SRCFR}/text/{fn}').read(); S=segs(x)
    cache=f'tr/{fn}.json'
    done=json.load(open(cache)) if os.path.exists(cache) else {}
    todo=[s[2] for s in S if s[2] not in done]
    # backlinks in endnotes: protect
    i=0
    while i<len(todo):
        batch=todo[i:i+30]
        prot=[re.sub(r'\s*<a [^>]*backlink[^>]*>↩</a>','',b) for b in batch]
        try: out=call(prot)
        except Exception as e: print('ERR',fn,e,flush=True); return fn,'ERR'
        if len(out)!=len(batch):
            out=[None]*len(batch)
        for b,pb,o in zip(batch,prot,out):
            if o is None or not ok(pb,o):
                o2=call([pb])[0]
                if not ok(pb,o2): print('WARN',fn,pb[:60],'|',o2[:60],flush=True)
                o=o2
            bl=re.findall(r'\s*<a [^>]*backlink[^>]*>↩</a>',b)
            done[b]=o+(bl[0] if bl else '')
        json.dump(done,open(cache,'w'),ensure_ascii=False)
        i+=30
    # apply
    for a,b,inner in sorted(S,key=lambda s:-s[0]):
        x=x[:a]+done[inner]+x[b:]
    open(p,'w').write(x)
    return fn,len(S)
if __name__=='__main__':
    fs=sys.argv[4:] or sorted(os.listdir(f'{SRCFR}/text'))
    with cf.ThreadPoolExecutor(8) as ex:
        for r in ex.map(do,fs): print(*r,flush=True)
