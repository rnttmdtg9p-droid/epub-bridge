import json,re,sys,subprocess
D,A,B=sys.argv[1:4]
out=subprocess.run(['python3','/home/user/W/tools/lastline_it.py',D,A,B],capture_output=True,text=True).stdout.split('\n')
P=json.load(open(D+'/ia/pages.json'))
V=lambda n: json.load(open(f'{D}/vis/{n}.json'))['text']
def toks(s): return re.findall(r"[a-zàèéìòùç]{4,}",s.replace('’',"'").lower())
for l in out:
    if not l: continue
    n,tag=int(l.split()[0]),l.split()[1]
    L=[x for x in P[n].split('\n') if x.strip()]
    if tag=='LAST':
        line=L[-1]; ctx=V(n)[-70:]; nxt=V(n+1)[:40] if n+1<=int(B) else ''
        # skip page signatures
        if re.search(r'cuccagna|costantinopoli|salgari|re del mare',line.lower()): continue
    else:
        line=L[1]; ctx=V(n)[:70]; nxt=V(n-1)[-40:]
    print(n,tag,'DJ:',repr(line[:60]),'| VIS:',repr(ctx),'| ADJ:',repr(nxt))
