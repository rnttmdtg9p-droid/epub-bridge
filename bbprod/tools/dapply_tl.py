# dapply_tl.py DIR A B : write visf/N.json for pages whose every dispute (sheets/index.json) has a decision in sheets/dec.json
# ("A" = pass 1 text, "B" = pass 2 text, anything else = exact printed text). Pages with no disputes get pass 1 text.
import json,re,sys,os,difflib,unicodedata
D,A,B=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); os.chdir(D)
T=os.path.dirname(os.path.abspath(__file__)); src=open(T+'/adj_tl.py').read(); exec(src[src.index('TOK='):src.index('SYS=')])
dec=json.load(open('sheets/dec.json')) if os.path.exists('sheets/dec.json') else {}
done=wait=0
for n in range(A,B+1):
    if os.path.exists(f'visf/{n}.json') or not os.path.exists(f'vis2/{n}.json'): continue
    t1=json.load(open(f'vis/{n}.json'))['text']; a=toks(t1); b=toks(json.load(open(f'vis2/{n}.json'))['text'])
    sm=difflib.SequenceMatcher(None,[x[0] for x in a],[x[0] for x in b],autojunk=False)
    spots=[s[1:] for s in sm.get_opcodes() if s[0]!='equal']
    if any(f'{n}.{k}' not in dec for k in range(1,len(spots)+1)): wait+=1; continue
    txt=t1; log=[]
    for k,(i1,i2,j1,j2) in reversed(list(enumerate(spots,1))):
        d=dec[f'{n}.{k}']; old=' '.join(x[0] for x in a[i1:i2])
        v=old if d=='A' else ' '.join(x[0] for x in b[j1:j2]) if d=='B' else d
        if v.replace(' ','')==old.replace(' ',''): continue
        if i1<i2: s,e=a[i1][1],a[i2-1][2]
        else: s=e=(a[i1-1][2] if i1>0 else 0); v=(' '+v if v and v[0].isalnum() else v)
        v=re.sub(r'\s+([,.;:!?)”’])',r'\1',v); v=re.sub(r'([¡¿(“])\s+',r'\1',v)
        log.append((old,v)); txt=txt[:s]+v+txt[e:]
    json.dump({'text':txt,'adj':log[::-1],'by':'eye'},open(f'visf/{n}.json','w'),ensure_ascii=False); done+=1
print('written',done,'waiting',wait)
