import json,sys
S,en,cover,out=json.load(open('/tmp/gen_in.json'))
L=['S="%s"'%S.replace('"',"'"),'g(){ python3 ../../tools/oai.py gen img/$1.png "$S $2" $3 > img/$1.log 2>&1; }']
for i,t in enumerate(en,1): L.append('g p%02d "%s" 1536x1024 &'%(i,t.replace('"',"'")))
L.append('python3 ../../tools/oai.py gen cover/art.png "%s The UPPER THIRD of the picture is only a plain, even area with nothing on it. No readable text, no letters, no numbers, no logos." 1024x1536 > cover/cv.log 2>&1 &'%cover.replace('"',"'"))
L.append('wait\ntouch gen.done')
open('gen.sh','w').write('\n'.join(L)+'\n')
