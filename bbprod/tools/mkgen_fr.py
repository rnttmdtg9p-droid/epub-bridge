# generic book.json writer. usage in b/esNNN: python3 ../../tools/mkgen.py   (needs meta.json, kk.json [[anchor,alt],...], portrait.json, auth.html, desc.html, ed.html)
import json,re,glob,os
base=json.load(open('../../keep/1397/book.json'))
b={x:base[x] for x in ('isbn','isbn_h','isbn_provisional','source_dir')}
M=json.load(open('meta.json')); P=json.load(open('portrait.json'))
b.update(author=M['author'],author_file_as=M['file_as'],portrait='portrait.jpg',portrait_alt=P['alt'],portrait_cap=P['cap'],author_html=open('auth.html').read().strip())
b.update(territory=M.get('territory'),title=M['title'],subtitle=M.get('subtitle'),lang='fr-FR',cover='cover/cover.jpg',source_dc=M['source'],colophon=[],illus_line=M.get('illus_line','Édition illustrée'),
 subjects=M['subjects'],description=open('desc.html').read().strip(),edition_html=open('ed.html').read().strip(),
 credits_html='<p><strong>Texte.</strong> '+M['credits']+'</p>'+M.get('illus_credit','<p><strong>Illustrations et couverture.</strong> Créées pour cette édition par Boundary Bay Publishing.</p>')+'<p><strong>Portrait de l’auteur.</strong> '+P['credit']+'</p>')
spine=json.load(open('src/spine.json'))
def Pp(f): return [re.sub('<[^>]+>','',p) for p in re.findall(r'<p[^>]*>(.*?)</p>',open('src/text/'+f).read(),re.S)]
D={f:Pp(f) for f in spine}
plates=[]
for n,(kk,alt) in enumerate(json.load(open('kk.json')),1):
    hits=[(f,j) for f in spine for j,p in enumerate(D[f]) if kk in p]; assert len(hits)==1,(n,kk,hits); f,i=hits[0]
    d={'file':f'img/p{n:02d}.jpg','doc':f,'match':kk,'alt':alt}
    if i<10 or os.path.exists('plates_exception'): d['exception']='Placed at the passage it shows'
    plates.append(d)
b['plates']=plates; json.dump(b,open('book.json','w'),indent=1,ensure_ascii=False); print('ok',len(plates))
