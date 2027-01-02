# Tagalog (Koleksiyong Tagalog) mkgen, from mkgen_ru.py 2027-01-02. No ISBN (2027 rule): book.json gets no_isbn + pub_year 2027; a PRN is added later ("prn" in meta.json).
# usage in b/tlNNN: python3 ../../tools/mkgen_tl.py   (needs meta.json, kk.json [[anchor,alt],...] or none, portrait.json, auth.html, desc.html, ed.html)
# meta.json: title, subtitle?, author, file_as, source (dc:source), subjects [..], credits (HTML, Tagalog), territory?, rank, genre?,
#            author_heading?, illus_line?, illus_credit? (HTML), pd_plates? (true when the plates are old public-domain illustrations), prn?
# No portrait.json: the book is built only if meta.json has "portrait_exception" quoting Alex's own approval (no default text).
import json,re,glob,os,sys
M=json.load(open('meta.json')); P=json.load(open('portrait.json')) if os.path.exists('portrait.json') else None
if not P and not M.get('portrait_exception'): sys.exit('mkgen_tl: no portrait.json and no portrait_exception (Alex must approve a book without a portrait)')
KK=json.load(open('kk.json')) if os.path.exists('kk.json') else []
b={'source_dir':'src','no_isbn':True,'pub_year':str(M.get('pub_year','2027'))}
if M.get('prn'): b['prn']=M['prn']
b.update(author=M['author'],author_file_as=M['file_as'],author_html=open('auth.html').read().strip())
if P: b.update(portrait='portrait.jpg',portrait_alt=P['alt'],portrait_cap=P.get('cap',''))
else: b['portrait_exception']=M['portrait_exception']
HAS_ILL=bool(KK) or bool(glob.glob('img_orig/*')) or os.path.exists('figs.json')
ILL_CREDIT=M.get('illus_credit') or ('<p><strong>Mga larawang-guhit.</strong> Mga orihinal na larawang-guhit ng lumang edisyon; nasa pampublikong dominyo.</p>' if M.get('pd_plates') else ('<p><strong>Mga larawang-guhit.</strong> Nilikha para sa edisyong ito.</p>' if HAS_ILL else ''))
b.update(territory=M.get('territory'),title=M['title'],subtitle=M.get('subtitle'),lang='tl',cover='cover/cover.jpg',source_dc=M['source'],colophon=[],
 illus_line=M.get('illus_line','May mga larawang-guhit' if HAS_ILL else None),
 subjects=M['subjects'],description=open('desc.html').read().strip(),edition_html=open('ed.html').read().strip(),
 credits_html='<p><strong>Teksto.</strong> '+M['credits']+'</p>'+ILL_CREDIT+'<p><strong>Pabalat.</strong> Ang larawan sa pabalat ay nilikha para sa edisyong ito; disenyo ng Koleksiyong Tagalog ng Boundary Bay Classics.</p>'+('<p><strong>Larawan ng may-akda.</strong> '+P['credit']+'</p>' if P else ''))
spine=json.load(open('src/spine.json'))
def Pp(f): return [re.sub('<[^>]+>','',p) for p in re.findall(r'<p[^>]*>(.*?)</p>',open('src/text/'+f).read(),re.S)]
D={f:Pp(f) for f in spine}
plates=[]
for n,(kk,alt) in enumerate(KK,1):
    hits=[(f,j) for f in spine for j,p in enumerate(D[f]) if kk in p]; assert len(hits)==1,(n,kk,hits); f,i=hits[0]
    d={'file':f'img/p{n:02d}.jpg','doc':f,'match':kk,'alt':alt}
    if i<10 or os.path.exists('plates_exception'): d['exception']='Placed at the passage it shows'
    plates.append(d)
b['translator_line']=M.get('translator_line'); b.update({k:M[k] for k in ('rank','genre','author_heading','translator','translator_prefix') if M.get(k)}); b['plates']=plates; json.dump(b,open('book.json','w'),indent=1,ensure_ascii=False); print('ok',len(plates))
