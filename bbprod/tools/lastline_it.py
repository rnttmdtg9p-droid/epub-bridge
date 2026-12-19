# lastline_it.py DIR A B : flag pages whose last (or first) djvu text line is missing in vis
import json,re,sys,os
D,A,B=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
P=json.load(open(D+'/ia/pages.json'))
def toks(s): return re.findall(r"[a-zàèéìòùç]{3,}",s.replace('’',"'").lower())
V={n:json.load(open(f'{D}/vis/{n}.json'))['text'] for n in range(A,B+1)}
vocab=set(w for t in V.values() for w in toks(t))
for n in range(A,B+1):
    L=[l for l in P[n].split('\n') if len(toks(l))>=1]
    if len(L)<6: continue
    vt=toks(V[n]); tail=set(vt[-25:]); head=set(vt[:25])
    for tag,line,ref in (('LAST',L[-1],tail),('FIRST',L[1],head)):
        w=[x for x in toks(line) if len(x)>=4]
        pre=set(x[:4] for x in ref)
        if w and not any(x in ref or x[:4] in pre for x in w): print(n,tag,repr(line[:70]))
