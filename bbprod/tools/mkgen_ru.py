# Russian (Русская коллекция) mkgen, from mkgen_de.py 2026-12-23. meta.json may add rank, genre, translation_credit ("Перевод с английского выполнен для этого издания." or the old translator + edition).
# bbprod merged mkgen (line1 illus_credit + line2 translator_line + sonnet portrait-optional; illus_line only when plates exist).
# generic book.json writer. usage in b/esNNN: python3 ../../tools/mkgen.py   (needs meta.json, kk.json [[anchor,alt],...], portrait.json, auth.html, desc.html, ed.html)
import json,re,glob,os
base=json.load(open('../../keep/1397/book.json'))
b={x:base[x] for x in ('isbn','isbn_h','isbn_provisional','source_dir')}
M=json.load(open('meta.json')); P=json.load(open('portrait.json')) if os.path.exists('portrait.json') else None
b.update(author=M['author'],author_file_as=M['file_as'],**(dict(portrait='portrait.jpg',portrait_alt=P['alt'],portrait_cap=P['cap']) if P else dict(portrait_exception=M.get('portrait_exception','Alex approved release without author portrait'))),author_html=open('auth.html').read().strip())
b.update(territory=M.get('territory'),title=M['title'],subtitle=M.get('subtitle'),lang='ru',cover='cover/cover.jpg',source_dc=M['source'],colophon=[],illus_line=M.get('illus_line','С иллюстрациями' if (json.load(open('kk.json')) if os.path.exists('kk.json') else []) or glob.glob('img_orig/*') or os.path.exists('figs.json') else None),
 subjects=M['subjects'],description=open('desc.html').read().strip(),edition_html=open('ed.html').read().strip(),
 credits_html='<p><strong>Текст.</strong> '+M['credits']+'</p>'+('<p><strong>Перевод.</strong> '+M['translation_credit']+'</p>' if M.get('translation_credit') else '')+M.get('illus_credit',('<p><strong>Иллюстрации.</strong> Созданы для этого издания.</p>' if os.path.exists('kk.json') and json.load(open('kk.json')) else '')+'<p><strong>Обложка.</strong> Рисунок обложки создан для этого издания; оформление Русской коллекции Boundary Bay Classics.</p>')+('<p><strong>Портрет автора.</strong> '+P['credit']+'</p>' if P else ''))
spine=json.load(open('src/spine.json'))
def Pp(f): return [re.sub('<[^>]+>','',p) for p in re.findall(r'<p[^>]*>(.*?)</p>',open('src/text/'+f).read(),re.S)]
D={f:Pp(f) for f in spine}
plates=[]
for n,(kk,alt) in enumerate(json.load(open('kk.json')) if os.path.exists('kk.json') else [],1):
    hits=[(f,j) for f in spine for j,p in enumerate(D[f]) if kk in p]; assert len(hits)==1,(n,kk,hits); f,i=hits[0]
    d={'file':f'img/p{n:02d}.jpg','doc':f,'match':kk,'alt':alt}
    if i<10 or os.path.exists('plates_exception'): d['exception']='Placed at the passage it shows'
    plates.append(d)
b['translator_line']=M.get('translator_line'); b.update({k:M[k] for k in ('rank','genre','author_heading','translator','translator_prefix') if M.get(k)}); b['plates']=plates; json.dump(b,open('book.json','w'),indent=1,ensure_ascii=False); print('ok',len(plates))
