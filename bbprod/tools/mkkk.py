# mkkk.py S_FILE KK_TSV : writes kk.json and gen.sh from "match<TAB>prompt" lines; style string in file S
import json,sys
S=open(sys.argv[1]).read().strip()
kk=[l.rstrip('\n').split('\t') for l in open(sys.argv[2]) if l.strip()]
json.dump(kk,open('kk.json','w'),ensure_ascii=False,indent=1)
L=['S="%s"'%S,"g(){ python3 ../../tools/oai.py gen img/$1.png \"$S $2\" 1536x1024 > img/$1.log 2>&1; }"]
for i,(m,p) in enumerate(kk,1): L.append('g p%02d "%s" &'%(i,p))
L.append('wait'); open('gen.sh','w').write('\n'.join(L)+'\n'); print(len(kk))
