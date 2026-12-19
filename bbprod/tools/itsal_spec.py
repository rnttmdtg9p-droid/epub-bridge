# usage: itsal_spec.py DIR  (reads DIR/s.json with title,url,year,desc,ed_n,style,cover,kk)  -> spec.json (Salgari portrait/auth)
import json,sys
d=json.load(open('s.json'));v=json.load(open('../it010/spec.json'))
sp={"title":d['title'],"author":"Emilio Salgari","file_as":"Salgari, Emilio","source":d['url'],"subjects":d.get('subjects',["Romanzo d’avventura"]),
"credits":"Emilio Salgari, <i>%s</i>, %s ; trascrizione di Wikisource ; pubblico dominio."%(d['title'],d['year']),
"desc":d['desc'],
"ed":"<p><i>%s</i> compare qui secondo la trascrizione di Wikisource : %s capitoli. L’ortografia dell’epoca è rispettata, con la tipografia modernizzata. Nell’opera compaiono pregiudizi dell’epoca sui popoli d’Oriente e d’America.</p>"%(d['title'],d['n']),
"auth":v['auth'],"portrait":v['portrait'],"style":d['style'],"cover":d['cover'],"kk":d['kk']}
json.dump(sp,open('spec.json','w'),ensure_ascii=False,indent=1)
