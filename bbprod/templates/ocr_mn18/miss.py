import json,re,sys,unicodedata
def nz(w):
    w=unicodedata.normalize('NFD',w.lower()); return ''.join(c for c in w if c.isalpha())
P0,P1=int(sys.argv[1]),int(sys.argv[2])
for n in range(P0,P1+1):
    try: V=json.load(open(f'vis/{n}.json'))['text']
    except: print(n,'NOVIS'); continue
    vs=set(nz(w) for w in re.findall(r'\S+',V.replace('-\n','')))
    vj=nz(V)
    L=[l for l in open(f'iaocr/{n}.txt').read().split('\n') if l.strip()]
    for k,l in enumerate(L):
        if k==0 and re.search(r'\d{2,3}',l): continue
        ws=[nz(w) for w in l.split() if len(nz(w))>=4]
        if len(ws)<2: continue
        hit=sum(1 for w in ws if w in vs or w in vj)
        if hit/len(ws)<0.5: print(n,k,'|',l)
