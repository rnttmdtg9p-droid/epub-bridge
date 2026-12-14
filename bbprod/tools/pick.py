# pick.py FILE [FRAC] : unique 5-word anchor (no punctuation) from a paragraph near FRAC of the chapter + excerpt
import sys,re,glob
f=sys.argv[1]; fr=float(sys.argv[2]) if len(sys.argv)>2 else 0.5
alltext=' '.join(re.sub(r'<[^>]+>','',open(x).read()) for x in glob.glob('src/text/*.xhtml'))
s=open(f).read(); ps=[re.sub(r'<[^>]+>','',p) for p in re.findall(r'<p>(.*?)</p>',s)]
ps=[p for p in ps if len(p)>250]
i=int(len(ps)*fr); 
for p in ps[i:]+ps[:i]:
    ws=p.split()
    for j in range(len(ws)//3, len(ws)-5):
        a=' '.join(ws[j:j+5])
        if re.search(r'[^\w\s’\-]',a): continue
        if alltext.count(a)==1: print(a+'\t'+p[:400]); sys.exit()
