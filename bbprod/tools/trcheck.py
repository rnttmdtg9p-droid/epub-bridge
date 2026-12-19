import sys,os,re,html,glob
B=sys.argv[1]
def txt(x): return html.unescape(re.sub(r'<[^>]+>',' ',x))
def paras(p):
    x=open(p).read(); x=x[x.index('<body'):]
    x=re.sub(r'<figure.*?</figure>','',x,flags=re.S)
    return [txt(m) for m in re.findall(r'<(?:p|h2)[^>]*>(.*?)</(?:p|h2)>',x,re.S)]
F=sorted(os.listdir(B+'/src_fr/text')); I=sorted(os.listdir(B+'/src/text'))
chap=lambda L:len([f for f in L if re.match(r'(cap|chap)-\d+',f)])
wf=wi=0; np_f=np_i=0; same=[]; short=[]; frw=[]
FRW=re.compile(r"\b(vous|nous|avec|dans|était|avait|cette|aussi|mais il|qu’il|c’est|n’est|lui dit)\b")
for f in F:
    a=paras(f'{B}/src_fr/text/{f}'); b=paras(f'{B}/src/text/{f}')
    np_f+=len(a); np_i+=len(b)
    for x,y in zip(a,b):
        lx,ly=len(x.split()),len(y.split()); wf+=lx; wi+=ly
        if lx>=8 and x.strip()==y.strip(): same.append((f,x[:70]))
        elif lx>=15 and ly/lx<0.6: short.append((f,lx,ly,y[:70]))
        if len(FRW.findall(y))>=2: frw.append((f,y[:80]))
print(f'{B}: chapters FR {chap(F)} IT {chap(I)}; files {len(F)}/{len(I)}; paragraphs FR {np_f} IT {np_i}; words FR {wf} IT {wi} (ratio {wi/wf:.3f}); identical(untranslated) {len(same)}; short(<60%) {len(short)}; French-looking {len(frw)}')
for s in same[:5]: print('  SAME',s)
for s in short[:8]: print('  SHORT',s)
for s in frw[:5]: print('  FRW',s)
