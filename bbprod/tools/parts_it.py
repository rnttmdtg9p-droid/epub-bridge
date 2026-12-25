# parts_fr.py "Part1 title" "Part2 title" ... --starts 1,18 : split chapters (cap-NN) into parts, hgroup headings, nested toc
import sys,re,json,glob,os
args=sys.argv[1:]
i=args.index('--starts'); titles=args[:i]; starts=[int(x) for x in args[i+1].split(',')]
toc=json.load(open('src/toc.json')); spine=json.load(open('src/spine.json'))
H='<?xml version="1.0" encoding="utf-8"?>\n<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" epub:prefix="z3998: http://www.daisy.org/z3998/2012/vocab/structure/" lang="it-IT" xml:lang="it-IT">\n'
for e in toc:
    f='src/'+e['h']; t=open(f,encoding='utf-8').read()
    m=re.match(r'^([IVXLC0-9]+)\. (.*)$',e['t'])
    if m:
        t=re.sub(r'<h2>.*?</h2>','<hgroup><h2 epub:type="ordinal z3998:roman">%s</h2><p epub:type="title">%s</p></hgroup>'%(m.group(1),m.group(2)),t,count=1,flags=re.S)
        open(f,'w',encoding='utf-8').write(t)
new=[];ns=[]
pre=[e for j,e in enumerate(toc,1) if j<starts[0]]   # FIX 12-18: keep chapters before the first part (were dropped). Recipes that re-added them by hand must stop doing so.
new+=pre; ns+=[os.path.basename(e['h']) for e in pre]
for k,tt in enumerate(titles):
    fn='part-%d.xhtml'%(k+1)
    open('src/text/'+fn,'w',encoding='utf-8').write(H+'<head><title>%s</title></head>\n<body epub:type="bodymatter">\n<section id="part-%d" epub:type="part" role="doc-part">\n<h2>%s</h2>\n</section>\n</body>\n</html>\n'%(tt,k+1,tt))
    lo=starts[k]; hi=starts[k+1] if k+1<len(starts) else 10**9
    kids=[e for j,e in enumerate(toc,1) if lo<=j<hi]
    new.append({'t':tt,'h':'text/'+fn,'c':kids}); ns.append(fn); ns+= [os.path.basename(e['h']) for e in kids]
json.dump(new,open('src/toc.json','w'),ensure_ascii=False,indent=1); json.dump(ns,open('src/spine.json','w'),indent=1)
print(len(new),'parts',len(ns),'spine')
