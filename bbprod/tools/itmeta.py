# itmeta.py spec.json (in b/itNNN): writes meta/desc/ed/auth/portrait.json/kk.json/gen_in, runs mkgen_it, mkgen_sh, launches gen.sh
import json,sys,os,subprocess
S=json.load(open(sys.argv[1]))
json.dump(S['kk'],open('kk.json','w'),ensure_ascii=False)
st=S.get('style',"Hand-painted vintage Italian illustrated-edition watercolour and ink plate, bright warm light, light airy palette.")+" Pure illustration only, full-bleed, no text, no captions, no page layout, no borders, no frames."
json.dump([st,[k[1] for k in S['kk']],S['cover'],"x"],open('/tmp/gen_in.json','w'),ensure_ascii=False)
json.dump({"author":S['author'],"file_as":S['file_as'],"title":S['title'],"subtitle":S.get('subtitle'),"source":S['source'],"subjects":S['subjects'],"credits":S['credits'],**({"territory":S['territory']} if S.get('territory') else {})},open('meta.json','w'),ensure_ascii=False)
open('desc.html','w').write(S['desc'])
open('ed.html','w').write(S['ed']+"<p>Le otto illustrazioni e la copertina sono state create per questa edizione.</p><p>Copertina, illustrazioni, progetto grafico e testi editoriali © 2026 Boundary Bay Publishing.</p>")
open('auth.html','w').write(S['auth'])
if S.get('portrait'): json.dump(S['portrait'],open('portrait.json','w'),ensure_ascii=False)
open('plates_exception','w').close()
os.makedirs('img',exist_ok=True); os.makedirs('cover',exist_ok=True)
subprocess.run(['python3','../../tools/mkgen_it.py'],check=True)
subprocess.run(['python3','../../tools/mkgen_sh.py'],check=True)
subprocess.Popen('nohup bash gen.sh > gen.out 2>&1 &',shell=True)
print('launched')
