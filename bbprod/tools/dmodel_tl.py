# dmodel_tl.py DIR [KEYS...] : settle vis/vis2 disputes from sheets/crops (made by CROPS=1 ALL=1 dsheet_tl.py) with a vision model.
# Writes sheets/mdec.json {"n.k": "A"|"B"|"exact text"}.
import json,os,sys,base64,urllib.request,time,concurrent.futures as cf
D=sys.argv[1]; os.chdir(D); idx=json.load(open('sheets/cropindex.json'))
keys=sys.argv[2:] or list(idx)
M=os.environ.get('VMODEL','gpt-5.5'); out='sheets/mdec.json'; R=json.load(open(out)) if os.path.exists(out) else {}
SYS=("You check one disputed spot in a transcription of an early 20th-century Tagalog book. You get an image of the printed line (sometimes two lines) "
"and two candidate readings A and B of the disputed words, with the words before and after. Look closely at the image, especially accents on vowels "
"(á à â é í ó ú), spaces, hyphens, apostrophes and punctuation. The printer's spelling must be kept exactly, even if it looks wrong. "
"Ignore any tilde over g (ng, mga are written plain). '∅' means nothing. Answer JSON {\"pick\": \"A\"} or {\"pick\": \"B\"}; if neither matches the print exactly, "
"{\"pick\": \"X\", \"text\": \"the exact printed words for that spot\"}.")
def one(k):
    if k in R or not os.path.exists(f'sheets/crops/{k}.jpg'): return k,None
    e=idx[k]; b64=base64.b64encode(open(f'sheets/crops/{k}.jpg','rb').read()).decode()
    q=f"before: {e['pre']}\nA: {e['A']}\nB: {e['B']}\nafter: {e['post']}"
    body={'model':M,'response_format':{'type':'json_object'},'reasoning_effort':os.environ.get('VEFF','medium'),
          'messages':[{'role':'system','content':SYS},{'role':'user','content':[{'type':'text','text':q},{'type':'image_url','image_url':{'url':'data:image/jpeg;base64,'+b64,'detail':'high'}}]}]}
    for t in range(4):
        try:
            r=urllib.request.Request('https://api.openai.com/v1/chat/completions',data=json.dumps(body).encode(),headers={'Authorization':'Bearer '+os.environ['OPENAI_API_KEY'],'Content-Type':'application/json'})
            d=json.loads(json.load(urllib.request.urlopen(r,timeout=200))['choices'][0]['message']['content'])
            return k,(d.get('text') if d.get('pick')=='X' else d.get('pick'))
        except Exception as ex: err=ex; time.sleep(4)
    print(k,'ERR',err,flush=True); return k,None
with cf.ThreadPoolExecutor(12) as ex:
    for i,(k,v) in enumerate(ex.map(one,keys)):
        if v: R[k]=v
        if i%100==0: json.dump(R,open(out,'w'),ensure_ascii=False,indent=0)
json.dump(R,open(out,'w'),ensure_ascii=False,indent=0); print(len(R),'decided')
