# parts_es.py "Part1" "Part2" ... --starts 1,13,24 [--end N] : group toc entries (1-based) into part pages; entries >= end (or before first start) stay top level
import sys,re,json,os
args=sys.argv[1:]
i=args.index('--starts'); titles=args[:i]; starts=[int(x) for x in args[i+1].split(',')]
end=int(args[args.index('--end')+1]) if '--end' in args else 10**9
toc=json.load(open('src/toc.json'))
H='<?xml version="1.0" encoding="utf-8"?>\n<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" epub:prefix="z3998: http://www.daisy.org/z3998/2012/vocab/structure/" lang="es-ES" xml:lang="es-ES">\n'
new=[];ns=[]
for j,e in enumerate(toc,1):
    if j<starts[0]: new.append(e); ns.append(os.path.basename(e['h']))
for k,tt in enumerate(titles):
    fn='part-%d.xhtml'%(k+1)
    open('src/text/'+fn,'w',encoding='utf-8').write(H+'<head><title>%s</title></head>\n<body epub:type="bodymatter">\n<section id="part-%d" class="bb-division bb-part" epub:type="part" role="doc-part">\n<h1 epub:type="title">%s</h1>\n</section>\n</body>\n</html>\n'%(tt,k+1,tt))
    lo=starts[k]; hi=min(starts[k+1] if k+1<len(starts) else 10**9,end)
    kids=[e for j,e in enumerate(toc,1) if lo<=j<hi]
    new.append({'t':tt,'h':'text/'+fn,'c':kids}); ns.append(fn); ns+=[os.path.basename(e['h']) for e in kids]
for j,e in enumerate(toc,1):
    if j>=end: new.append(e); ns.append(os.path.basename(e['h']))
extra=[f for f in json.load(open('src/spine.json')) if f not in ns]
json.dump(new,open('src/toc.json','w'),ensure_ascii=False,indent=1); json.dump(ns+extra,open('src/spine.json','w'),indent=1)
print(len(new),'top entries',len(ns+extra),'spine')
