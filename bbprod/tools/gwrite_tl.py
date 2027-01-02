# Tagalog gwrite (from gwrite_ru.py 2027-01-02). PG html -> src/. usage (inside b/tlNNN): python3 ../../tools/gwrite_tl.py cfg.json
# Keeps the authors' spelling (Alex via coordinator 2027-01-02: no modernising). Only the TRANSCRIPTION is normalised back to the print:
#   PG ASCII marker "~g"/"~G" (older PG Tagalog files: "n~g", "M~ga") -> g + U+0303 (g̃), as printed;
#   PG double tilde U+0360 over "ng" (n͠g) -> "ng̃"; everything NFC.
# PG additions are dropped: [Transcriber's note ...], [Paalala ng nagsalin ...], "Páhiná N" page labels, pagenum spans, "[Bumalik sa pahina N]".
# cfg: {"chap_tag":"h2","roman":false,"front":{"PAUNAWA":"Paunawa"},"omit_titles":[],"title_map":{},"drop_after":"","drop_before":"",
#       "drop_paras":["exact paragraph text", ...], "verse_br":true, "verse_min":2, "cut_after_fin":true, "open_caps":true}
import json,re,os,shutil,sys,unicodedata
from lxml import etree, html as LH
exec(open('../../tools/hdr.py').read()); HDR=HDR.replace('en-GB','tl')
cfg=json.load(open(sys.argv[1] if len(sys.argv)>1 else 'cfg.json'))
raw=open('dl/pg.html',encoding='utf-8').read()
doc=LH.fromstring(raw)
for e in doc.xpath('//span[contains(@class,"pagenum")]|//a[contains(@class,"pagenum")]|//span[contains(@class,"pageno")]|//*[@class="pgnum"]'):
    t=e.tail or ''; p=e.getparent(); prev=e.getprevious()
    if prev is not None: prev.tail=(prev.tail or '')+t
    else: p.text=(p.text or '')+t
    p.remove(e)
def tlnorm(t):
    t=unicodedata.normalize('NFD',t)
    t=re.sub(r'~([gG])',lambda m:m.group(1)+'\u0303',t)          # n~g -> ng̃
    t=re.sub(r'([nN])\u0360([gG])',lambda m:m.group(1)+m.group(2)+'\u0303',t)   # n͠g -> ng̃
    t=t.replace('\u0360','\u0303')
    t=unicodedata.normalize('NFC',t)
    return re.sub(r'\s*P[áa]hin[áa]\s+\d+\s*',' ',t)              # PG page labels "Páhiná 48"

def fr(t):
    t=tlnorm(t).replace("'","\u2019")
    return t
def esc(t): return fr(t).replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
def inner(e):
    s=esc(e.text or '')
    for c in e:
        if not isinstance(c.tag,str): s+=esc(c.tail or ''); continue
        if c.tag in ('i','em'): s+='<i>'+inner(c)+'</i>'
        elif c.tag=='span' and re.search('smcap|sc\\b',c.get('class') or ''): s+='<span class="bb-sc">'+inner(c)+'</span>'
        elif c.tag=='br': s+='\x00'
        elif c.tag=='a' and ('pginternal' in (c.get('class') or '') or re.match(r'\[?\s*Bumalik',c.text_content().strip())): pass
        else: s+=inner(c)
        s+=esc(c.tail or '')
    s=re.sub(r'[ \t\r\n]*\x00[ \t\r\n]*','\x00',s); s=re.sub(r'[ \t\r\n]+',' ',s).strip()
    return s
PGADD=re.compile(r'^\[?\s*(Transcriber|Paalala ng nagsalin|Tagubilin ng Tagapagsalin|Paliwanag ng Tagapagsalin|Bumalik sa pahina|Wala sa orihinal)',re.I)
ROM=re.compile(r'^[IVXLC]+\.?$')
body=doc.xpath('//body')[0]
items=[]; DROP=set(cfg.get('drop_paras',[]))
for e in body.iter():
    if not isinstance(e.tag,str): continue
    anc=[a.get('class') or '' for a in e.iterancestors()]
    if any('pg-boilerplate' in c or 'pg-footer' in c or 'transnote' in c.lower() for c in anc) or re.search('pg-boilerplate|transnote',e.get('class') or '',re.I): continue
    if e.tag in ('h1','h2','h3','h4'):
        t=tlnorm(re.sub(r'\s+',' ',e.text_content()).strip())
        if 'gutenberg' in t.lower(): continue
        items.append(('h'+e.tag[1],t,e))
    elif e.tag=='p':
        if any(a.tag in('td','li','table') for a in e.iterancestors()): continue
        x=inner(e)
        if not x or PGADD.match(re.sub('<[^>]+>','',x)) or re.sub('<[^>]+>','',x).replace('\x00',' ').strip() in DROP: continue
        if x.count('\x00')>=cfg.get('verse_min',2) and cfg.get('verse_br',True): x='\x01'+'<br/>'.join(l for l in x.split('\x00') if l.strip())
        else: x=x.replace('\x00',' ')
        items.append(('p',x,e))
    elif e.tag=='hr' and 'tb' in (e.get('class') or ''): items.append(('hr','',e))
    elif e.tag=='div' and e.get('class') in('aster',): items.append(('hr','',e))
if cfg.get('drop_before'):
    k=next(i for i,(k,t,e) in enumerate(items) if cfg['drop_before'] in re.sub('<[^>]+>','',t)); items=items[k:]
if cfg.get('drop_after'):
    k=next(i for i,(k,t,e) in enumerate(items) if cfg['drop_after'] in re.sub('<[^>]+>','',t)); items=items[:k+1]
tag=cfg.get('chap_tag','h2'); TM=cfg.get('title_map',{})
secs=[];cur=None
def tt(t): return TM.get(t) or t
for k,t,e in items:
    if k=='h'+tag[1]:
        if cfg.get('roman',False) and ROM.match(t): cur={'t':t.rstrip('.'),'b':[],'roman':True}; secs.append(cur)
        elif t in cfg.get('front',{}): cur={'t':cfg['front'][t],'b':[],'front':True}; secs.append(cur)
        elif t in cfg.get('omit_titles',[]): cur=None
        else: cur={'t':tt(t),'b':[],'raw':t}; secs.append(cur)
        continue
    if k in('h1','h2','h3','h4'):
        if k<'h'+tag[1]: cur=None
        elif cur is not None: cur['b'].append(f'<h3 class="bb-sub">{esc(t)}</h3>')
        continue
    if cur is None: continue
    if k=='hr': cur['b'].append('<hr class="bb-break"/>'); continue
    cls=e.get('class') or ''
    plain=re.sub('<[^>]+>','',t).strip().rstrip('.').strip('()').strip()
    if plain.upper() in ('WAKAS','KATAPUSAN','FIN','WAKAS NG AKLAT'): cur['b'].append(f'<p class="bb-end">{t.strip()}</p>'); continue
    if cls in ('c','cb','center','centered') or 'center' in cls: cur['b'].append(f'<p class="bb-center">{t.lstrip(chr(1)).replace(chr(0)," ")}</p>'); continue
    if t.startswith('\x01'): cur['b'].append(f'<p class="bb-verse">{t[1:]}</p>'); continue
    cur['b'].append(f'<p>{t}</p>')
for s in secs:
    _e=[i for i,b in enumerate(s['b']) if b.startswith('<p class="bb-end">')]
    if cfg.get('cut_after_fin',True) and _e: s['b']=s['b'][:_e[-1]+1]
def opencaps(s):
    for i,b in enumerate(s['b']):
        if b.startswith('<p>'):
            m=re.match(r'<p>((?:<span class="bb-sc">)?)([A-ZÁÉÍÓÚÑ][A-ZÁÉÍÓÚÑ\u0303]+)\b',b)
            if m: s['b'][i]='<p>'+m.group(1)+m.group(2).capitalize()+b[m.end():]
            break
if cfg.get('open_caps',True):
    for s in secs: opencaps(s)
secs=[s for s in secs if s['b']]
left=[x for s in secs for x in s['b'] if re.search(r'~[gG]|\u0360|Transcriber|P[áa]hin[áa] \d',x)]
left+=[x for s in secs for x in s['b'] if '~' in x]
if left: print('WARN leftover PG markers:',[re.search(r'.{0,40}(~|\u0360|Transcriber|P[áa]hin[áa] \d).{0,20}',x).group(0) for x in left[:6]])
shutil.rmtree('src',ignore_errors=True); os.makedirs('src/text'); os.makedirs('src/css')
spine=[];toc=[]
def W(fn,t,b):
    x=HDR.format(t=esc(t),b=b); etree.fromstring(x.encode()); open('src/text/'+fn,'w').write(x); spine.append(fn)
for n,s in enumerate(secs,1):
    fn=f'kab-{n:02d}.xhtml'; sid=(f'front-{n:02d}' if s.get('front') else f'kab-{n:02d}')
    W(fn,s['t'],f'<section id="{sid}" epub:type="chapter" role="doc-chapter">\n<h2>{esc(s["t"])}</h2>\n'+'\n'.join(s['b'])+'\n</section>')
    toc.append({'t':fr(s['t']),'h':'text/'+fn,'c':[]})
json.dump(spine,open('src/spine.json','w'),indent=1); json.dump(toc,open('src/toc.json','w'),indent=1,ensure_ascii=False)
open('src/lang','w').write('tl'); shutil.copy('../../tools/core.css','src/css/core.css')
open('src/css/local.css','w').write('p.bb-verse{text-indent:0;margin:0 0 .9em 1.5em}\np.bb-end{text-align:center;text-indent:0;margin-top:2em;font-variant:small-caps;letter-spacing:.1em}\n'
 'hr.bb-break{border:0;text-align:center;margin:1em 0}\nhr.bb-break:after{content:"* * *"}\n.bb-center{text-align:center;text-indent:0}\nh3.bb-sub{font-size:1em;text-align:center;font-weight:400;font-style:italic}\n')
print(len(secs),'sections',[(s['t'],len(s['b'])) for s in secs][:40])
