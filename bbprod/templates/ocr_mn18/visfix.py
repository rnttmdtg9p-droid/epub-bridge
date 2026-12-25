import json,os,sys,re,subprocess,urllib.request,shutil
sys.argv=[sys.argv[0],'0-0']+sys.argv[1:]
exec(open('vis.py').read().split('ns=[int(x)')[0])
os.makedirs('vis_old',exist_ok=True)
pages={}
for l in open('missing.txt'):
    m=re.match(r'^(\d+) (\d+) \| (.*)$',l.rstrip('\n'))
    if m: pages.setdefault(int(m.group(1)),[]).append(m.group(3))
def fix(n):
    prev=json.load(open(f'vis/{n}.json'))['text']
    msg='DRAFT OCR:\n'+draft(n)+'\n\nYOUR PREVIOUS TRANSCRIPTION OF THIS PAGE:\n'+prev+'\n\nThese lines of the OCR draft seem to be MISSING from your previous transcription. Look at the image: if they are body text (not running head, page number or noise), include them in the right place. Return the complete corrected transcription of the whole page in the same format.\n'+'\n'.join(pages[n])
    body={'model':'gpt-4.1','temperature':0,'response_format':{'type':'json_object'},
      'messages':[{'role':'system','content':SYS},{'role':'user','content':[{'type':'text','text':msg},{'type':'image_url','image_url':{'url':'data:image/jpeg;base64,'+b64(n),'detail':'high'}}]}]}
    r=urllib.request.Request('https://api.openai.com/v1/chat/completions',data=json.dumps(body).encode(),headers={'Authorization':'Bearer '+os.environ['OPENAI_API_KEY'],'Content-Type':'application/json'})
    d=json.load(urllib.request.urlopen(r,timeout=300))
    txt=json.loads(d['choices'][0]['message']['content'])['text']
    if not os.path.exists(f'vis_old/{n}.json'): shutil.copy(f'vis/{n}.json',f'vis_old/{n}.json')
    json.dump({'text':txt},open(f'vis/{n}.json','w'),ensure_ascii=False)
    return n,len(prev),len(txt)
import concurrent.futures as cf
with cf.ThreadPoolExecutor(8) as ex:
    for r in ex.map(fix,sorted(pages)): print(r,flush=True)
