# pgplay_it.py : PG Italian play html (h2 ATTO, h3 SCENA, h5/p SPEAKER., indented stage p) -> dl/pg.html in play_it format (run in b/itNNN; reads dl/pg.html, writes dl/pg.html, backup dl/pg0.html)
import re,sys,shutil,html
from lxml import html as LH
shutil.copy('dl/pg.html','dl/pg0.html')
d=LH.fromstring(open('dl/pg0.html',encoding='utf-8').read())
body=d.xpath('//body')[0]
els=[e for e in body if isinstance(e.tag,str)]
def txt(e): return re.sub(r'\s+',' ',e.text_content()).strip()
def inner(e):
    s=html.escape(e.text or '',quote=False)
    for c in e:
        if not isinstance(c.tag,str): continue
        if c.tag in('i','em'): s+='<i>'+inner(c)+'</i>'
        elif c.tag=='br': s+=' '
        else: s+=inner(c)
        s+=html.escape(c.tail or '',quote=False)
    return re.sub(r'\s+',' ',s).strip()
def cap(s):
    s=s.strip().rstrip('.').strip()
    out=s.lower()
    out=out[:1].upper()+out[1:]
    return out
ORD={'PRIMO':'primo','SECONDO':'secondo','TERZO':'terzo','QUARTO':'quarto','QUINTO':'quinto','UNICO':'unico'}
res=['<html><head><meta charset="utf-8"><title>x</title></head><body>']
state='front'; pending=None
i0=[i for i,e in enumerate(els) if e.tag in('h3','h2') and txt(e).upper().startswith('PERSONAGGI')][0]
# dedication
ded=[txt(e) for e in els[:i0] if e.tag=='h1' and False]
res.append('<h3>Personaggi</h3>')
i=i0+1
while i<len(els) and not (els[i].tag=='h2' and txt(els[i]).upper().startswith('ATTO')):
    t=inner(els[i]); res.append('<p>§C§'+t+'</p>'); i+=1
first_act=True
while i<len(els):
    e=els[i]; t=txt(e); tag=e.tag
    if e.get('class') and 'pg-footer' in e.get('class'): break
    if tag=='h2' and t.upper().startswith('ATTO'):
        m=re.match(r'ATTO\s+(\w+)',t.upper()); res.append('<h3>Atto '+ORD.get(m.group(1),m.group(1).lower())+'</h3>'); state='setting'
    elif tag=='h2' and 'FULL PROJECT' in t.upper(): break
    elif tag=='h3' and t.upper().startswith('SCENA'):
        res.append('<p>§H§'+cap(t)+'</p>'); state='scene'
    elif tag in('h5','h4') and re.fullmatch(r"[A-ZÀ-Ý' ,\.\-]{2,60}\.?",t):
        res.append('<p>§P§'+cap(t)+'</p>'); state='speech'
    elif tag=='p':
        raw=e.text_content()
        s=inner(e)
        if not s: i+=1; continue
        if re.match(r'^\s{6,}',raw) or re.fullmatch(r'\(.*\)\.?',s):
            if state=='setting': res.append('<p>§G§'+s+'</p>'); state='scene0'
            else: res.append('<p>§T§'+s+'</p>')
        else:
            m=re.match(r"^([A-ZÀ-Ý' ]{3,40}),? ([a-zà-ù][^.]{0,60}(?:\.|:))$",s) 
            if m and len(s)<90:
                res.append('<p>§P§'+cap(m.group(1))+'</p>'); res.append('<p>§T§'+m.group(2)+'</p>'); state='speech'
            elif re.fullmatch(r"[A-ZÀ-Ý' ]{3,40}\.",s):
                res.append('<p>§P§'+cap(s)+'</p>'); state='speech'
            else: res.append('<p>'+s+'</p>')
    elif tag=='h3' or tag=='h4' or tag=='h5':
        res.append('<p>§T§'+inner(e)+'</p>')
    i+=1
res.append('</body></html>')
open('dl/pg.html','w',encoding='utf-8').write('\n'.join(res))
print(len(res))
