# generic PG html -> src/ writer. usage (inside b/esNNN): python3 ../../tools/gwrite.py cfg.json
# cfg: {"chap_tag":"h3","roman":true,"front":{"AL LECTOR":"Al lector"},"omit_titles":[],"split_words":0,"dateline_end":"","title_map":{},"fin":true}
import json,re,os,shutil,sys
from lxml import etree, html as LH
exec(open('../../tools/hdr.py').read()); HDR=HDR.replace('en-GB','fr-FR')
cfg=json.load(open(sys.argv[1] if len(sys.argv)>1 else 'cfg.json'))
doc=LH.fromstring(open('dl/pg.html',encoding='utf-8').read())
for e in doc.xpath('//span[@class="pagenum"]|//a[@class="pagenum"]|//span[contains(@class,"pagenum")]'):
    t=e.tail or ''; p=e.getparent(); prev=e.getprevious()
    if prev is not None: prev.tail=(prev.tail or '')+t
    else: p.text=(p.text or '')+t
    p.remove(e)
import re as _re
def fr(t):
    t=t.replace("'","\u2019")
    t=_re.sub(r'(?<=[^\s\d]) ?([;!?])(?=\s|$|["\u00bb\u2019)])',lambda m:'\u202f'+m.group(1),t)
    t=_re.sub(r'(?<=[^\s\d]) ?:(?=\s|$)','\u00a0:',t)
    t=_re.sub(r'\u00ab[ \u00a0]*','\u00ab\u00a0',t); t=_re.sub(r'[ \u00a0]*\u00bb','\u00a0\u00bb',t)
    return t
def esc(t): return fr(t).replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
def inner(e):
    s=esc(e.text or '')
    for c in e:
        if not isinstance(c.tag,str): s+=esc(c.tail or ''); continue
        if c.tag in ('i','em'): s+='<i>'+inner(c)+'</i>'
        elif c.tag=='span' and 'smcap' in (c.get('class') or ''): s+='<span class="bb-sc">'+inner(c)+'</span>'
        elif c.tag=='br': s+='\x00'
        elif c.tag=='a' and c.get('class')=='pginternal': pass
        else: s+=inner(c)
        s+=esc(c.tail or '')
    s=re.sub(r'[ \t\r\n]*\x00[ \t\r\n]*','\x00',s); s=re.sub(r'[ \t\r\n]+',' ',s).strip()
    return s
ROM=re.compile(r'^[IVXLC]+\.?$')
body=doc.xpath('//body')[0]
items=[]  # (kind,text)
started=False
for e in body.iter():
    if not isinstance(e.tag,str): continue
    anc=[a.get('class') or '' for a in e.iterancestors()]
    if any('pg-boilerplate' in c or 'pg-footer' in c for c in anc) or 'pg-boilerplate' in (e.get('class') or ''): continue
    if e.tag in ('h1','h2','h3','h4'):
        t=re.sub(r'\s+',' ',e.text_content()).strip()
        if 'gutenberg' in t.lower(): continue
        items.append(('h'+e.tag[1],t,e))
    elif e.tag=='p':
        if any(a.tag in('td','li','table') for a in e.iterancestors()): continue
        x=inner(e)
        if x:
            if x.count('\x00')>=cfg.get('verse_min',2) and cfg.get('verse_br'): x='\x01'+'<br/>'.join(l for l in x.split('\x00') if l.strip())
            else: x=x.replace('\x00',' ')
            items.append(('p',x,e))
    elif e.tag=='hr' and e.get('class')=='tb': items.append(('hr','',e))
    elif e.tag=='div' and e.get('class') in('aster',): items.append(('hr','',e))
tag=cfg.get('chap_tag','h3'); TM=cfg.get('title_map',{})
secs=[];cur=None
def tt(t): return TM.get(t) or t
for k,t,e in items:
    if k==tag[0]+tag[1] or (k=='h'+tag[1]):
        if cfg.get('roman',True) and not ROM.match(t):
            if t in cfg.get('front',{}):
                cur={'t':cfg['front'][t],'b':[],'front':True}; secs.append(cur)
            elif t in cfg.get('omit_titles',[]): cur=None
            else: cur={'t':tt(t.capitalize() if t.isupper() else t),'b':[],'raw':t}; secs.append(cur)
        else: cur={'t':t.rstrip('.'),'b':[],'roman':True}; secs.append(cur)
        continue
    if k in('h1','h2','h3','h4'):
        if k<'h'+tag[1]: cur=None
        elif cur is not None: cur['b'].append(f'<h3 class="bb-sub">{esc(t)}</h3>')
        continue
    if cur is None: continue
    if k=='hr': cur['b'].append('<hr class="bb-break"/>'); continue
    cls=e.get('class') or ''
    if t.strip().upper() in ('FIN','FIN.'): cur['b'].append('<p class="bb-end">Fin</p>'); continue
    if 'c' == cls or cls=='cb': cur['b'].append(f'<p class="bb-center">{t.lstrip(chr(1))}</p>'); continue
    if t.startswith('\x01'): cur['b'].append(f'<p class="bb-verse">{t[1:]}</p>'); continue
    cur['b'].append(f'<p>{t}</p>')
for s in secs:
    if cfg.get('cut_after_fin',True) and '<p class="bb-end">Fin</p>' in s['b']: s['b']=s['b'][:s['b'].index('<p class="bb-end">Fin</p>')+1]
def opencaps(s):
    for i,b in enumerate(s['b']):
        if b.startswith('<p>'):
            m=re.match(r'<p>((?:<span class="bb-sc">)?)([A-ZÁÉÍÓÚÑÜ]{2,})\b',b)
            if m: s['b'][i]='<p>'+m.group(1)+m.group(2).capitalize()+b[m.end():]
            break
if cfg.get('open_caps',True):
    for s in secs: opencaps(s)
secs=[s for s in secs if s['b']]
shutil.rmtree('src',ignore_errors=True); os.makedirs('src/text'); os.makedirs('src/css')
spine=[];toc=[]
def W(fn,t,b):
    x=HDR.format(t=t,b=b); etree.fromstring(x.encode()); open('src/text/'+fn,'w').write(x); spine.append(fn)
n=0
for s in secs:
    n+=1; fn=f'cap-{n:02d}.xhtml'
    if s.get('front'): h=f'<h2>{esc(s["t"])}</h2>'; sid=f'front-{n:02d}'
    elif s.get('roman'): h=f'<h2>{esc(s["t"])}</h2>'; sid=f'cap-{n:02d}'
    else: h=f'<h2>{esc(s["t"])}</h2>'; sid=f'cap-{n:02d}'
    W(fn,esc(s['t']),f'<section id="{sid}" epub:type="chapter" role="doc-chapter">\n{h}\n'+'\n'.join(s['b'])+'\n</section>')
    toc.append({'t':s['t'],'h':'text/'+fn,'c':[]})
json.dump(spine,open('src/spine.json','w'),indent=1); json.dump(toc,open('src/toc.json','w'),indent=1,ensure_ascii=False)
open('src/lang','w').write('fr-FR'); shutil.copy('../../tools/core.css','src/css/core.css')
open('src/css/local.css','w').write(open('../es164/src/css/local.css').read()+'\nhr.bb-break{border:0;text-align:center;margin:1em 0}\nhr.bb-break:after{content:"* * *"}\n.bb-center{text-align:center}\n')
print(len(secs),'sections',[ (s['t'],len(s['b'])) for s in secs][:20])
