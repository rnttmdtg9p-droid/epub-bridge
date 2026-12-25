# pgplay2_it.py : PG Italian play with p.speaker / p.center cast / h2 ATTO / h3 SCENA (Bracco format) -> dl/pg.html in play_it marker format (run in b/itNNN)
import re,sys,shutil,html,json
from lxml import html as LH
shutil.copy('dl/pg.html','dl/pg0.html')
d=LH.fromstring(open('dl/pg0.html',encoding='utf-8').read())
body=d.xpath('//body')[0]
els=[e for e in body.iter() if isinstance(e.tag,str) and e.tag in('p','h2','h3','h4','h5','li') and not any(a.tag=='p' for a in e.iterancestors())]
notes={}
def txt(e): return re.sub(r'\s+',' ',e.text_content()).strip()
def inner(e):
    s=html.escape(e.text or '',quote=False)
    for c in e:
        if not isinstance(c.tag,str): continue
        if c.tag=='span' and c.get('class')=='pagenum': s+=html.escape(c.tail or '',quote=False); continue
        if c.tag in('i','em'): s+='<i>'+inner(c)+'</i>'
        elif c.tag=='br': s+='<br/>'
        elif c.tag=='a' and 'tag' in (c.get('class') or '').split(): s+='@@N'+(c.get('href') or '').lstrip('#')+'@@'
        else: s+=inner(c)
        s+=html.escape(c.tail or '',quote=False)
    return re.sub(r'[ \t\r\n]+',' ',s).strip()
def cap(s):
    s=s.strip().rstrip('.').strip(); o=s.lower(); return ' '.join(w[:1].upper()+w[1:] if w not in('il','la','le','lo','i','gli','di','e','del','dei','della','delle') else w for w in o.split(' ')).replace(' ','\u00a0 ',0)
ORD={'PRIMO':'primo','SECONDO':'secondo','TERZO':'terzo','QUARTO':'quarto','QUINTO':'quinto','UNICO':'unico'}
res=['<html><head><meta charset="utf-8"><title>x</title></head><body>']
i0=[i for i,e in enumerate(els) if txt(e).upper().startswith('PERSONAGGI')][0]
res.append('<h3>Personaggi</h3>')
first=els[i0]; ft=inner(first)
ft=re.sub(r'^PERSONAGGI:?\s*(<br/>)?','',ft,flags=re.I).strip()
if ft:
    for l in ft.split('<br/>'):
        l=l.strip()
        if l: res.append('<p>§C§'+l+'</p>')
i=i0+1
while i<len(els) and not (els[i].tag=='h2' and txt(els[i]).upper().startswith('ATTO')):
    t=inner(els[i]); 
    for l in t.split('<br/>'):
        if l.strip(): res.append('<p>§C§'+l.strip()+'</p>')
    i+=1
state='front'
while i<len(els):
    if any('footnotes' in (a.get('class') or '') for a in els[i].iterancestors()):
        m=els[i].xpath('.//a[@id]')
        nid=m[0].get('id') if m else None
        if nid:
            b=inner(els[i]); b=re.sub(r'^@@?.*?1\.\s*','',b); notes[nid]=re.sub(r'^\d+\.\s*','',txt(els[i]) if False else b).strip()
        i+=1; continue
    e=els[i]; t=txt(e); tag=e.tag; cl=e.get('class') or ''
    if tag=='h2' and 'FULL PROJECT' in t.upper(): break
    if tag=='h2' and t.upper().startswith('ATTO'):
        m=re.match(r'ATTO\s+(\w+)',t.upper()); res.append('<h3>Atto '+ORD.get(m.group(1),m.group(1).lower())+'</h3>'); state='setting'
    elif tag=='h3' and t.upper().startswith('SCENA'):
        m=re.match(r'SCENA\s+([IVXL]+|\w+)',t.upper()); res.append('<p>§H§Scena '+(m.group(1) if m else '').rstrip('.')+'</p>'); state='scenecast'
    elif tag=='p' and cl=='speaker':
        res.append('<p>§P§'+cap(t)+'</p>'); state='speech'
    elif tag=='p':
        s=inner(e)
        if not s: i+=1; continue
        if state=='scenecast' and 'center' in cl: res.append('<p>§K§'+re.sub(r'\b([A-ZÀ-Ý]{2,})\b',lambda mm:mm.group(1).capitalize(),s)+'</p>'); state='scene'
        elif state=='setting': res.append('<p>§G§'+s+'</p>'); state='scene0'
        elif re.fullmatch(r'<i>\(.*\)\.?</i>|\(.*\)\.?',s) and state!='speech': res.append('<p>§T§'+s+'</p>')
        elif state=='speech' and re.fullmatch(r'<i>\(.*\)\.?</i>',s) : res.append('<p>§T§'+s+'</p>')
        else: res.append('<p>'+s+'</p>')
    elif tag in('h3','h4','h5'): res.append('<p>§T§'+inner(e)+'</p>')
    i+=1
res.append('</body></html>')
open('dl/pg.html','w',encoding='utf-8').write('\n'.join(res)); json.dump(notes,open('notes.json','w'),ensure_ascii=False,indent=1)
print(len(res))
