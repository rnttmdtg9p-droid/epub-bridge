# chk_tl.py DIR A B : per-page checks of vis against the djvu draft: word ratio, missing first/last line, false page-end hyphen
import json,re,sys,unicodedata
D,A,B=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); VD=sys.argv[4] if len(sys.argv)>4 else 'vis'; P=json.load(open(D+'/ia/pages.json'))
def toks(s):
    s=unicodedata.normalize('NFD',s); s=re.sub(r'[\u0300-\u036f]','',s).lower()
    return re.findall(r"[a-z]{3,}",s)
for n in range(A,B+1):
    try: v=json.load(open(f'{D}/{VD}/{n}.json'))['text']
    except FileNotFoundError: print(n,'NO VIS'); continue
    if v.lstrip().startswith('#AD'): continue
    dw=len(toks(P[n])); vw=len(toks(v)); out=[]
    if dw>40 and not (0.85<=vw/dw<=1.15): out.append(f'RATIO {vw}/{dw}')
    L=[l for l in P[n].split('\n') if len(toks(l))>=2]
    vt=toks(v)
    if len(L)>=6:
        for tag,line,ref in (('LAST',L[-1],vt[-25:]),('FIRST',L[1],vt[:30])):
            w=[x for x in toks(line) if len(x)>=4]; pre=set(x[:4] for x in ref)
            if w and not any(x in ref or x[:4] in pre for x in w): out.append(f'{tag}? {line[:60]!r}')
    if v.rstrip().endswith('-'):
        last=L[-1].rstrip() if L else ''
        if not re.search(r'[-–—¬]$',last): out.append(f'HYPHEN? djvu {last[-30:]!r}')
    try:
        nx=json.load(open(f'{D}/{VD}/{n+1}.json'))['text'].lstrip()
        if v.rstrip().endswith('-') and not nx.startswith('+'): out.append('HYPHEN-NOCONT')
        if nx.startswith('+') and v.rstrip() and v.rstrip()[-1] in '.!?”' and not re.search(r'[-–—¬]$',(L[-1] if L else '')): pass
    except FileNotFoundError: pass
    if out: print(n,' | '.join(out))
