# apply tildewords.json (words printed with g̃/ñg per page) to visf -> visn; usage: tildeapply_tl.py DIR
import json,os,re,sys,unicodedata as u
os.chdir(sys.argv[1]); R=json.load(open('tildewords.json')); os.makedirs('visn',exist_ok=True)
T='\u0303'; tot=miss=0; log={}
def plain(w): return u.normalize('NFC',w).replace('g'+T,'g').replace('G'+T,'G').replace('ñ','n').replace('Ñ','N')
for f in os.listdir('visf'):
    n=f[:-5]; d=json.load(open('visf/'+f)); t=u.normalize('NFC',d['text'])
    for w in (R.get(n) or []):
        if not isinstance(w,str): continue
        w=u.normalize('NFC',w.strip(".,;:!?¡¿“”\"'()")); p=plain(w)
        if p==w or len(p)<2: continue
        pat=r'(?<![\w\u0303])'+re.escape(p)+(r'' if p.endswith('-') else r'(?![\w\u0303])')
        t2,k=re.subn(pat,w,t,count=1)
        if not k and "'" in p: t2,k=re.subn(pat.replace("'","’"),w.replace("'","’"),t,count=1)
        if k: t=t2; tot+=1; log.setdefault(n,[]).append(w)
        else: miss+=1; log.setdefault(n,[]).append('MISS '+w)
    d['text']=t; s=json.dumps(d,ensure_ascii=False); open('visn/'+f,'w').write(s)
json.dump(log,open('tildeapply.log.json','w'),ensure_ascii=False,indent=0)
print('applied',tot,'missed',miss)
