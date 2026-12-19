# pgplay_it.py DIR : DIR/pg/pg.html (PG Italian play) -> DIR/blocks.json  [kind, ...]
# kinds: CAST(html line) SET(text) A(act) S(scene, cast-html) D(direction html) SP(speaker, speech html) T(center text)
import sys,re,json,html
from lxml import etree,html as LH
D=sys.argv[1]; x=open(D+'/pg/pg.html',encoding='utf-8').read()
x=x[x.index('<body'):]; x=x[:x.find('*** END OF')] if '*** END OF' in x else x
x=re.sub(r'<span class="pagenum"[^>]*>.*?</span>','',x,flags=re.S)
doc=LH.fromstring(x)
for e in doc.xpath('//section[contains(@class,"pg-boilerplate")]|//div[@id="pg-header"]|//div[@id="pg-footer"]|//div[contains(@class,"transnote")]|//*[@class="tnotes"]'): e.getparent().remove(e)
def inner(e):
    s=(e.text or '')+''.join(etree.tostring(c,encoding='unicode',method='html') for c in e)
    s=re.sub(r'<(/?)b>',r'<\1span>',s); s=re.sub(r'<span class="smcap">(.*?)</span>',r'\1',s,flags=re.S)
    s=re.sub(r'<span[^>]*>|</span>','',s); s=re.sub(r'<br\s*/?>',' ',s); s=re.sub(r'<a [^>]*>|</a>','',s)
    s=re.sub(r'\s+',' ',s).strip(); return s
def txt(e): return re.sub(r'\s+',' ',''.join(e.itertext())).strip()
B=[];mode=None
PEND=[None]
for e in doc.iter('h2','h3','p','div','li'):
    if e.tag=='div': continue
    if e.tag=='li':
        if mode=='cast': B.append(['CAST',inner(e)])
        continue
    if e.getparent() is not None and e.getparent().tag=='p': continue
    t=txt(e)
    if not t: continue
    if e.tag=='h2':
        if t.startswith('PERSONAGGI'): mode='cast'; continue
        if re.match(r'ATTO',t): mode='play'; B.append(['A',t.rstrip('.')]); continue
        continue
    if mode is None: continue
    if e.tag=='h3':
        sm=e.find('.//span[@class="smaller"]')
        title=re.sub(r'\s+',' ',(e.text or '')).strip().rstrip('.') or t
        cast=inner(sm) if sm is not None else ''
        if sm is not None: title=re.sub(r'\s+',' ',(e.text or '')).strip().rstrip('.')
        B.append(['S',title,cast]); continue
    if mode=='cast':
        if e.getparent().tag=='div' and 'fig' in (e.getparent().get('class') or ''): continue
        if re.match(r'^(L’azione|Il primo atto|L\'azione)',t) or (len(B) and B[-1][0]=='CAST' and t.startswith('(')): B.append(['SET',inner(e)])
        else: B.append(['CAST',inner(e)])
        continue
    h=inner(e)
    if 'speaker' in (e.get('class') or ''): PEND[0]=t.rstrip('.').strip(); B.append(['SP',PEND[0],'']); continue
    if PEND[0] and B and B[-1][0]=='SP' and B[-1][1]==PEND[0] and ('insc' in (e.get('class') or '') or not B[-1][2] or B[-1][2].endswith(').') or B[-1][2].endswith(')')):
        B[-1][2]=(B[-1][2]+' '+h).strip(); continue
    PEND[0]=None
    ms=re.match(r'^(Sig\.ª\s+\w+|Sig\.ra\s+\w+|Signora\s+\w+|Gina)\s*(\((?:<i>)?[^)]*\))?\.?\s*(.*)$',h)
    if ms: B.append(['SP',ms.group(1),((ms.group(2) or '').strip()+' '+ms.group(3)).strip()]); continue
    m=re.match(r'^((?:<i>)?[A-ZÀ-Ý][^<(]{0,40}?)(\.|\s*\()',h) if e.find('.//span[@class="smcap"]') is not None or e.find('.//b') is not None else None
    first=e[0] if len(e) else None
    starts_name=first is not None and first.tag in ('span','b') and (first.get('class')=='smcap' or first.tag=='b') and not (e.text or '').strip()
    if starts_name:
        nm=txt(first).rstrip('.').strip()
        rest=h[len(inner_first:=re.sub(r'\s+',' ',''.join(first.itertext())).strip()):].strip() if h.startswith(re.sub(r'\s+',' ',''.join(first.itertext())).strip()) else h
        rest=re.sub(r'^\.\s*','',rest)
        B.append(['SP',nm,rest]); continue
    if re.match(r'^Nota del Trascrittore',t): break
    if re.match(r'^(FINE|CALA LA TELA|Fine\.?$|\(Cala la tela)',t,re.I): B.append(['T',t]); continue
    B.append(['D',h])
for b in B:
    if b[0]=='SP':
        m=re.match(r'^(.*?)\s*\((.*)\)$',b[1])
        if m: b[1]=m.group(1); b[2]='(<i>'+m.group(2)+'</i>) '+b[2]
json.dump(B,open(D+'/blocks.json','w'),ensure_ascii=False,indent=0)
import collections; print(collections.Counter(b[0] for b in B)); print(collections.Counter(b[1] for b in B if b[0]=='SP').most_common(40))
