"""gpt-image-1 helper. usage:
  python3 oai.py gen OUT.png "prompt" [size]
  python3 oai.py edit OUT.png "prompt" REF1.png [REF2.png ...] [--size 1536x1024]"""
import sys,os,base64,json,time,requests
K=os.environ['OPENAI_API_KEY']
mode,out,prompt=sys.argv[1:4]; rest=sys.argv[4:]
size='1024x1536'
if '--size' in rest: i=rest.index('--size'); size=rest[i+1]; rest=rest[:i]+rest[i+2:]
if mode=='gen' and rest: size=rest[0]; rest=[]
for attempt in range(5):
    try:
        if mode=='gen':
            r=requests.post('https://api.openai.com/v1/images/generations',headers={'Authorization':'Bearer '+K},
              json=dict(model=os.environ.get('OAI_MODEL','gpt-image-2'),prompt=prompt,size=size,quality='high',n=1),timeout=600)
        else:
            files=[('image[]',(os.path.basename(f),open(f,'rb'),'image/png')) for f in rest]
            r=requests.post('https://api.openai.com/v1/images/edits',headers={'Authorization':'Bearer '+K},
              files=files,data=dict(model=os.environ.get('OAI_MODEL','gpt-image-2'),prompt=prompt,size=size,quality='high',**({} if 'image-2' in os.environ.get('OAI_MODEL','gpt-image-2') else {'input_fidelity':'high'})),timeout=600)
        j=r.json()
        if 'data' in j:
            open(out,'wb').write(base64.b64decode(j['data'][0]['b64_json'])); print('ok',out); break
        print('err',j.get('error',{}).get('message','')[:300]); 
        if 'safety' in json.dumps(j) or 'moderation' in json.dumps(j): sys.exit(2)
    except Exception as e: print('exc',e)
    time.sleep(10*(attempt+1))
else: sys.exit(1)
