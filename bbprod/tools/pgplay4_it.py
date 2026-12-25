# pgplay4_it.py : PG Italian play, Giacosa format (p.center SPEAKER, h2 ATTO, h3 SCENA, p.center.break scene cast, ul.pers cast, div.blockquot setting/stage) -> play_it markers. run in b/itNNN (reads dl/pg0.html or dl/pg.html)
import re,sys,shutil,html,json,os
from lxml import html as LH
if not os.path.exists('dl/pg0.html'): shutil.copy('dl/pg.html','dl/pg0.html')
d=LH.fromstring(open('dl/pg0.html',encoding='utf-8').read())
body=d.xpath('//body')[0]
els=[e for e in body.iter() if isinstance(e.tag,str) and e.tag in('p','h2','h3','li') and not any(a.tag in('p','li') for a in e.iterancestors())]
def txt(e): return re.sub(r'\s+',' ',e.text_content()).strip()
def inner(e):
    s=html.escape(e.text or '',quote=False)
    for c in e:
        if not isinstance(c.tag,str): continue
        if c.tag=='span' and 'pagenum' in (c.get('class') or ''): s+=html.escape(c.tail or '',quote=False); continue
        if c.tag in('i','em'): s+='<i>'+inner(c)+'</i>'
        elif c.tag=='br': s+='<br/>'
        else: s+=inner(c)
        s+=html.escape(c.tail or '',quote=False)
    return re.sub(r'[ \t\r\n]+',' ',s).strip()
def cap(s): return ' '.join(w[:1].upper()+w[1:].lower() for w in s.split(' '))
ORD={'PRIMO':'primo','SECONDO':'secondo','TERZO':'terzo','QUARTO':'quarto','UNICO':'unico'}
res=['<html><head><meta charset="utf-8"><title>x</title></head><body>','<h3>Personaggi</h3>']
SP=re.compile(r"^([A-ZÀ-Ý][A-ZÀ-Ý .'’,]*?)\s*(\(.*\))?\s*\.?$")
state='pre'; started=False
for e in els:
    t=txt(e); tag=e.tag; cl=e.get('class') or ''
    if tag=='h2' and 'FULL PROJECT' in t.upper(): break
    if tag=='h2' and t.upper().startswith('INTERLOCUTORI'): state='cast'; continue
    if tag=='li' and state=='cast':
        s=inner(e); res.append('<p>§C§'+re.sub(r'\b([A-ZÀ-Ý]{2,})\b',lambda m:m.group(1).capitalize(),s)+'</p>'); continue
    if tag=='h2' and t.upper().startswith('ATTO'):
        m=re.match(r'ATTO\s+(\w+)',t.upper()); res.append('<h3>Atto '+ORD.get(m.group(1),m.group(1).lower())+'</h3>'); state='setting'; started=True; continue
    if not started: continue
    if tag=='h3' and t.upper().startswith('SCENA'):
        m=re.match(r'SCENA\s+([IVXL]+)',t.upper()); res.append('<p>§H§Scena '+(m.group(1) if m else '')+'</p>'); state='scenecast'; continue
    if tag!='p': continue
    s=inner(e)
    if not s or s=='<br/>': continue
    if 'FINE' in t.upper() and 'center' in cl: continue
    if state=='scenecast' and 'break' in cl:
        res.append('<p>§K§'+re.sub(r'\b([A-ZÀ-Ý]{2,})\b',lambda m:m.group(1).capitalize(),s)+'</p>'); state='scene'; continue
    if 'center' in cl.split() and SP.match(t) and len(t)<80:
        m=SP.match(t); name=cap(m.group(1).strip().rstrip('.'))
        res.append('<p>§P§'+name+'</p>')
        mm=re.search(r'\((.*)\)\s*\.?\s*$',s)
        if m.group(2):
            st=re.search(r'\(.*\)',s).group(0); res.append('<p>§S§'+st+'</p>')
        state='speech'; continue
    if state=='setting': res.append('<p>§G§'+s+'</p>'); state='scene0'; continue
    if re.fullmatch(r'<i>\(.*\)\.?</i>|\(.*\)\.?',s) and 'blockquot' not in cl and False: pass
    anc=[a for a in e.iterancestors()]
    if any('blockquot' in (a.get('class') or '') for a in anc) and state!='speech' or (any('blockquot' in (a.get('class') or '') for a in anc) and re.fullmatch(r'\(.*\)\.?',re.sub('</?i>','',s))): res.append('<p>§T§'+s+'</p>'); continue
    res.append('<p>'+s+'</p>')
res.append('</body></html>')
out='\n'.join(res)
# speaker-attached stage dirs: merge §S§ into following speech paragraph
out=re.sub(r'<p>§S§(.*?)</p>\n<p>(?!§)',lambda m:'<p><i>'+re.sub(r'</?i>','',m.group(1))+'</i> ',out)
out=re.sub(r'<p>§S§(.*?)</p>',lambda m:'<p>§T§<i>'+re.sub(r'</?i>','',m.group(1))+'</i></p>',out)
open('dl/pg.html','w',encoding='utf-8').write(out); print(len(res))
