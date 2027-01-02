# vdiff_tl.py DIR A B [vis vis2]: word-level differences between two independent transcriptions (tilde over g ignored)
import json,re,sys,difflib,unicodedata
D,A,B=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); X,Y=(sys.argv[4:6] if len(sys.argv)>5 else ('vis','vis2'))
def toks(t):
    t=unicodedata.normalize('NFC',t).replace('\u0303','').replace('g̃','g')
    t=re.sub(r'^#\w+ ?|^\+ ','',t,flags=re.M).replace('*','')
    return re.findall(r"[\w’'-]+|[^\w\s]",t)
tot=0;res={}
for n in range(A,B+1):
    try: a=toks(json.load(open(f'{D}/{X}/{n}.json'))['text']); b=toks(json.load(open(f'{D}/{Y}/{n}.json'))['text'])
    except FileNotFoundError: continue
    sm=difflib.SequenceMatcher(None,a,b,autojunk=False); d=[]
    for op,i1,i2,j1,j2 in sm.get_opcodes():
        if op=='equal': continue
        d.append((' '.join(a[max(0,i1-3):i1]),' '.join(a[i1:i2]),' '.join(b[j1:j2]),' '.join(a[i2:i2+3])))
    if d: res[n]=d; tot+=len(d)
json.dump(res,open(f'{D}/vdiff.json','w'),ensure_ascii=False,indent=0)
print('diffs',tot,'pages',len(res))
for n,d in res.items():
    for c in d: print(n,f'…{c[0]} [{c[1]} | {c[2]}] {c[3]}…')
