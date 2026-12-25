import json,sys
# mkgensh.py "STYLE" "COVER PROMPT"  (run in book dir; reads kk.json, writes gen.sh)
kk=json.load(open('kk.json')); S=sys.argv[1]; C=sys.argv[2]
L=['S="%s"'%S.replace('"','\\"'),'g(){ [ -f img/$1.png ] && return; python3 ../../tools/oai.py gen img/$1.png "$S $2" 1536x1024 > img/$1.log 2>&1; }']
for i,(a,p) in enumerate(kk,1):
    L.append('g p%02d "%s" &'%(i,p.replace('"','\\"')))
    if i%4==0: L.append('wait')
L.append('wait')
L.append('g2(){ [ -f cover/art.png ] && return; python3 ../../tools/oai.py gen cover/art.png "$1" 1024x1536 > cover/cv.log 2>&1; }')
L.append('g2 "%s"'%C.replace('"','\\"'))
L.append('touch gen.done')
open('gen.sh','w').write('\n'.join(L)+'\n')
