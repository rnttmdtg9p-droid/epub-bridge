# lyric_it.py : ws-export verse collection dl/pg.html -> one <h3> per poem, stanzas as <p> (line numbers stripped, first §C§ title line dropped, later §C§ lines kept centered). cfg: verse_br true, verse_min 1 afterwards.
import re,sys
t=open('dl/pg.html',encoding='utf-8').read()
def cl(l):
    l=l.strip()
    l=re.sub(r'^\d+(?=\D)','',l); l=re.sub(r'(?<=[^\d\s])\d+$','',l)
    l=re.sub(r'^- ','— ',l)
    return l.strip()
secs=re.split(r'(?=<h3>)',t); res=[secs[0]]
for s in secs[1:]:
    h=re.match(r'<h3>(.*?)</h3>\n?',s); title=h.group(1); rest=s[h.end():]
    if title.isupper() or re.fullmatch(r'[A-ZÀ-Ý ]+ ?[IVX]*',title): title=title.capitalize().replace(' i',' I') if False else title.capitalize()
    body=[]; first=True; first_v=True
    for it in [x.strip() for x in rest.strip().split('\n') if x.strip()]:
        m=re.match(r'<p>§C§(.*)</p>$',it,re.S)
        if m and first:
            first=False
            tail=m.group(1).split('<br/>')[-1].strip()
            if re.fullmatch(r'[ivxlIVXL]+\.?',tail): body.append('<p>§C§'+tail+('' if tail.endswith('.') else '.')+'</p>')
            continue
        first=False
        m=re.match(r'<p>(?:§V§)?(?!§)(.*)</p>$',it,re.S)
        if m:
            mr=re.match(r'([IVXL]+)\.<br/>(.*)$',m.group(1),re.S)
            if mr: body.append('<p>§C§'+mr.group(1)+'.</p>'); m=re.match(r'(.*)$',mr.group(2),re.S)
            for st in m.group(1).split('<br/><br/>'):
                ls=[cl(x) for x in st.split('<br/>')]; ls=[x for x in ls if x and not re.fullmatch(r'\d+',x)]
                if first_v and ls and (ls[0].isupper() or ls[0].rstrip('.').isupper()) and not re.fullmatch(r'[IVXL]+\.?',ls[0]) and len(st.split('<br/>'))<=2: first_v=False; continue
                first_v=False
                while ls and re.fullmatch(r'[IVXL]+\.',ls[0]): body.append('<p>§C§'+ls[0]+'</p>'); ls=ls[1:]
                if not ls: continue
                for i in range(0,len(ls),20 if len(ls)>24 else len(ls) or 1):
                    body.append('<p>'+'<br/>'.join(ls[i:i+(20 if len(ls)>24 else len(ls))])+'</p>')
        else: body.append(it)
    res.append('<h3>'+title+'</h3>\n'+'\n'.join(body)+'\n')
open('dl/pg.html','w',encoding='utf-8').write(''.join(res))
