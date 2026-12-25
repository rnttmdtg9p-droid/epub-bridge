# alttr_it.py SRC : translate img alt texts in SRC/text to Italian (gpt-4.1)
import sys,os,re,json,html,urllib.request
S=sys.argv[1]+'/text'
alts=set()
for f in os.listdir(S): alts|=set(re.findall(r'<img [^>]*alt="([^"]*)"',open(f'{S}/{f}').read()))
alts=sorted(a for a in alts if a)
body={'model':'gpt-4.1','temperature':0.2,'response_format':{'type':'json_object'},'messages':[{'role':'system','content':'Translate each image description (French or English) into natural Italian. Keep proper names (French names stay French, kings/queens in Italian form: Luigi XV, Luigi XVI, Maria Antonietta, Enrico III). Answer JSON {"items":[...]} same count and order.'},{'role':'user','content':json.dumps({'items':[html.unescape(a) for a in alts]},ensure_ascii=False)}]}
r=urllib.request.Request('https://api.openai.com/v1/chat/completions',data=json.dumps(body).encode(),headers={'Authorization':'Bearer '+os.environ['OPENAI_API_KEY'],'Content-Type':'application/json'})
out=json.loads(json.load(urllib.request.urlopen(r,timeout=600))['choices'][0]['message']['content'])['items']
assert len(out)==len(alts)
M={a:html.escape(o,quote=True) for a,o in zip(alts,out)}
for f in os.listdir(S):
    p=f'{S}/{f}'; x=open(p).read()
    x=re.sub(r'(<img [^>]*alt=")([^"]*)(")',lambda m:m.group(1)+M.get(m.group(2),m.group(2))+m.group(3),x)
    open(p,'w').write(x)
for a,o in list(M.items())[:3]: print(a[:80],'->',o[:80])
print(len(M))
