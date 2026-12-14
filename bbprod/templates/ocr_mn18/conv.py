import json,re,sys,os
P0,P1,OUT=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
ORD={'PRIMO':'primo','SECONDO':'secondo','TERZO':'terzo'}
SCN={'PRIMA':1,'SECONDA':2,'TERZA':3,'QUARTA':4,'QUINTA':5,'SESTA':6,'SETTIMA':7,'OTTAVA':8,'NONA':9,'DECIMA':10,'UNDICESIMA':11,'DODICESIMA':12,'TREDICESIMA':13,'QUATTORDICESIMA':14,'QUINDICESIMA':15,'ULTIMA':99}
def norm(t):
    t=t.replace("'",'’').replace('`','’')
    t=re.sub(r'\s+',' ',t).strip()
    return t
def ocrhy(n):
    L=[l.strip() for l in open(f'iaocr/{n}.txt').read().split('\n') if l.strip()]
    L=[l for l in L if not re.fullmatch(r'[\d\s.*—-]{1,6}',l)]
    return bool(L) and L[-1].endswith(('-','—','¬')) and L[-1][-2:-1].isalpha()
import glob,collections
VOC=collections.Counter()
for f in glob.glob('vis/*.json'):
    for w in re.findall(r'[A-Za-zÀ-ÿ]+',json.load(open(f))['text'].replace('-\n',' ')): VOC[w.lower()]+=1
def hyjoin(p,t):
    frag=re.findall(r'[A-Za-zÀ-ÿ]+$',p[:-1]); fw=re.findall(r'^[A-Za-zÀ-ÿ]+',t)
    if not frag or not fw or not t[:1].islower(): return False
    j=(frag[0]+fw[0]).lower()
    if VOC[j]>0: return True
    if VOC[frag[0].lower()]>1 and VOC[fw[0].lower()]>1: return False
    return True
items=[]; act=None; scene=None; log=[]
for n in range(P0,P1+1):
    f=f'vis/{n}.json'
    if not os.path.exists(f): log.append(('MISSING',n)); continue
    L=[re.sub(r'^#T (SCENA)',r'#S \1',l.strip(),flags=re.I) for l in json.load(open(f))['text'].split('\n') if l.strip()]
    for i,l in enumerate(L):
        l=norm(l)
        if l.startswith('#A '):
            m=re.search(r'ATTO\s+(PRIMO|SECONDO|TERZO)',l.upper())
            a=m.group(1) if m else l
            if a==act: continue
            act=a; scene=None; items.append(['A','Atto '+ORD.get(a,a.lower()),n]); continue
        if l.startswith('#S '):
            m=re.search(r'SCENA\s+(\w+)',l.upper())
            s=SCN.get(m.group(1).rstrip('.'),m.group(1)) if m else l
            nxt=L[i+1] if i+1<len(L) else ''
            if not nxt.startswith('#P'): log.append(('DROPS',n,l)); continue
            if scene is not None and s!=99 and isinstance(s,int) and isinstance(scene,int) and s!=scene+1: log.append(('SCENEJUMP',n,scene,s))
            scene=s; items.append(['S',l[3:].rstrip('.'),n]); continue
        if l.startswith('#P '):
            if items and items[-1][0]=='S': items.append(['P',l[3:],n])
            else: items.append(['SPK',l[3:].rstrip('.'),n]); log.append(('P2SPK',n,l))
            continue
        if l.startswith('#T '):
            t=l[3:]
            if re.match(r'^(SCENA|PIRANDELLO|COSÌ|IL PIACERE)',t.upper()): log.append(('DROPT',n,t)); continue
            if t.rstrip('.') in ('Voci','Tutti'): items.append(['SPK',t.rstrip('.'),n]); continue
            items.append(['T',t,n]); continue
        if l.startswith('@'):
            items.append(['SPK',l[1:].strip().rstrip('.').strip(),n]); continue
        k='D' if l.startswith('#D ') else 'X'
        t=l[3:] if k=='D' else l
        cont=False
        if t.startswith('+ '): t=t[2:]; cont=True
        elif i==0 and items and items[-1][0] in ('D','X') and not re.search(r'[.!?…»)\]:;]$',items[-1][1]) and (t[:1].islower() or items[-1][1].endswith('-')):
            cont=True; log.append(('AUTOJOIN',n,t[:40]))
        if cont and items and items[-1][0] in ('D','X'):
            p=items[-1][1]
            if p.endswith('-') and p[-2:-1].isalpha() and hyjoin(p,t): items[-1][1]=p[:-1]+t
            elif p.endswith('-') and p[-2:-1].isalpha(): items[-1][1]=p[:-1]+' '+t; log.append(('NOHY',n,p[-20:],t[:20]))
            else: items[-1][1]=p+' '+t
            continue
        if cont: log.append(('CONT_NOPREV',n,t[:40]))
        items.append([k,t,n])
json.dump(items,open(OUT,'w'),ensure_ascii=False,indent=0)
for x in log: print(x)
import collections; print(collections.Counter(i[0] for i in items))
print(sorted(collections.Counter(i[1] for i in items if i[0]=='SPK').items(),key=lambda x:-x[1]))
