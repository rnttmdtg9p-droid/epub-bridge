# lamkk.py DIR : propose 8 anchors spread through the tome, print section + excerpt
import json,re,sys,html,os
d=sys.argv[1]; sp=json.load(open(d+'/src/spine.json')); toc=json.load(open(d+'/src/toc.json'))
tt={};cur=''
files=[x if isinstance(x,str) else x.get('h',x.get('f')) for x in sp]
title_of={t['h'].replace('text/',''):t['t'] for t in toc}
paras=[];alltext=''
for f in files:
    f=f.replace('text/','')
    if 'endnotes' in f: continue
    base=re.sub(r'-[b-z]\.xhtml$','.xhtml',f)
    if base in title_of: cur=title_of[base]
    elif f in title_of: cur=title_of[f]
    s=open(d+'/src/text/'+f).read(); alltext+=s
    for m in re.finditer(r'<p>(.*?)</p>',s):
        t=html.unescape(re.sub(r'<[^>]+>','',m.group(1)))
        if len(t)>350 and '@@' not in m.group(1): paras.append((cur,t,len(t.split())))
tot=sum(p[2] for p in paras); out=[];acc=0;k=0
targets=[tot*(i+0.5)/8 for i in range(8)]
for cur,t,w in paras:
    acc+=w
    if k<8 and acc>=targets[k]:
        ws=t.split(); 
        for st in range(len(ws)//3,len(ws)-6):
            c=' '.join(ws[st:st+6])
            if re.search(r'[^\w’\- ]',c): continue
            if alltext.count(c)==1: break
        else: continue
        out.append((c,cur,t[:420])); k+=1
for i,(c,cur,t) in enumerate(out,1): print('%d\t%s\t[%s]\n   %s\n'%(i,c,cur,t))
