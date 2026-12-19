# play_fr.py cfg.json : PG french play html -> src/ . cfg {"start":"LES PERSONNAGES","cast_title":"Personnages","stop":"NOTES:","act_re":"^ACTE","scene_re":"^SC[ÈE]NE","omit_speaker_dots":true}
import json,re,os,shutil,sys
from lxml import etree, html as LH
exec(open('../../tools/hdr.py').read()); HDR=HDR.replace('en-GB','fr-FR')
cfg=json.load(open(sys.argv[1] if len(sys.argv)>1 else 'cfg.json'))
doc=LH.fromstring(open('dl/pg.html',encoding='utf-8').read())
for e in doc.xpath('//span[contains(@class,"pagenum")]|//a[contains(@class,"pagenum")]|//a[contains(@class,"fnanchor")]|//sup[a[contains(@class,"fnanchor")]]'):
    t=e.tail or ''; p=e.getparent(); prev=e.getprevious()
    if prev is not None: prev.tail=(prev.tail or '')+t
    else: p.text=(p.text or '')+t
    p.remove(e)
def fr(t):
    t=t.replace("'","’")
    t=re.sub(r'(?<=[^\s\d]) ?([;!?])(?=\s|$|["»’)])',lambda m:' '+m.group(1),t)
    t=re.sub(r'(?<=[^\s\d]) ?:(?=\s|$)',' :',t)
    t=re.sub(r'«[  ]*','« ',t); t=re.sub(r'[  ]*»',' »',t)
    return t
def esc(t): return fr(t).replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
def inner(e):
    s=esc(e.text or '')
    for c in e:
        if not isinstance(c.tag,str): s+=esc(c.tail or ''); continue
        if c.tag in ('i','em'): s+='<i>'+inner(c)+'</i>'
        elif c.tag=='span' and 'smcap' in (c.get('class') or ''): s+='<span class="bb-sc">'+inner(c)+'</span>'
        elif c.tag=='br': s+='\x00'
        else: s+=inner(c)
        s+=esc(c.tail or '')
    s=re.sub(r'[ \t\r\n]*\x00[ \t\r\n]*','\x00',s); s=re.sub(r'[ \t\r\n]+',' ',s).strip()
    return s
def txt(e): return re.sub(r'\s+',' ',e.text_content()).strip()
body=doc.xpath('//body')[0]
els=[e for e in body.iter() if isinstance(e.tag,str) and e.tag in('h1','h2','h3','p','div','hr')]
pend_stage=''; started=False; acts=[]; cast=[]; cur=None; scene=None; pend=None; scn=0
ACT=re.compile(cfg.get('act_re',r'^ACTE'),re.I); SC=re.compile(cfg.get('scene_re',r'^SC[ÈE]NE'),re.I)
ROM=['','I','II','III','IV','V','VI','VII','VIII','IX','X']
def rom(t):
    return re.sub(r'\b([ivx]+)\b',lambda m:m.group(1).upper(),t)
def title_case_scene(t):
    t=t.strip().rstrip('.')
    return rom(t[0].upper()+t[1:].lower())
for e in els:
    cls=e.get('class') or ''
    if any('pg-boilerplate' in (a.get('class') or '') for a in e.iterancestors()) or 'pg-boilerplate' in cls: continue
    if e.tag=='div' and ('footnote' in cls): continue
    t=txt(e)
    if not started:
        if t.startswith(cfg['start']) and e.tag=='p':
            started=True; mode='cast'
        else: continue
        continue
    if cfg.get('stop') and t.startswith(cfg['stop']): break
    if e.tag=='div' and 'poem' not in cls and 'stanza' not in cls: continue
    if e.tag=='hr': continue
    if e.tag in('h1','h2','h3'):
        if ACT.match(t):
            cur={'t':rom(t.capitalize()) if t.isupper() else t,'b':[]}; acts.append(cur); mode='act'; pend=None
            m=re.match(r'^ACTE (\w+)',t,re.I)
        continue
    if mode=='cast':
        if e.tag=='p' and 'footnote' not in cls:
            x=inner(e)
            if x: cast.append(x)
        continue
    if cur is None: continue
    if e.tag=='p' and 'center' in cls and SC.match(t):
        cur['b'].append('<h3 class="bb-scene">%s</h3>'%esc(title_case_scene(t))); pend=None; continue
    if e.tag=='p' and 'center' in cls and 'smcap' in cls and not SC.match(t):
        parts=[p for p in inner(e).split('\x00') if p.strip()]
        if len(parts[0])<=70:
            pend=parts[0].rstrip('.').strip(); pend_stage=' '.join(parts[1:]) if len(parts)>1 else ''; continue
    if e.tag=='p' and 'center' in cls:
        x=inner(e).replace('\x00',' ')
        if x: cur['b'].append('<p class="bb-cast bb-center">%s</p>'%x)
        continue
    if e.tag in('p','div'):
        x=inner(e) if e.tag=='p' else '\x00'.join(inner(c) for c in e.iter('p','span') if (c.get('class') or '').startswith('i') or c.tag=='p')
        if not x: continue
        if pend:
            cur['b'].append('<p class="bb-speaker">%s</p>'%pend); pend=None
            if pend_stage: cur['b'].append('<p class="bb-stage">%s</p>'%pend_stage); pend_stage=''
        if '\x00' in x and not cfg.get('prose_br',False):
            cur['b'].append('<p class="bb-verse">%s</p>'%'<br/>'.join(l for l in x.split('\x00') if l.strip()))
        else: cur['b'].append('<p>%s</p>'%x.replace('\x00',' '))
shutil.rmtree('src',ignore_errors=True); os.makedirs('src/text'); os.makedirs('src/css')
spine=[];toc=[]
def W(fn,t,b):
    x=HDR.format(t=t,b=b); etree.fromstring(x.encode()); open('src/text/'+fn,'w').write(x); spine.append(fn)
ct=cfg.get('cast_title','Personnages')
W('personnages.xhtml',ct,'<section id="personnages" epub:type="chapter" role="doc-chapter">\n<h2>%s</h2>\n<div class="bb-cast">\n%s\n</div>\n</section>'%(ct,'\n'.join('<p>%s</p>'%c.replace('\x00','</p>\n<p>') for c in cast)))
toc.append({'t':ct,'h':'text/personnages.xhtml','c':[]})
for i,a in enumerate(acts,1):
    fn='acte-%d.xhtml'%i
    W(fn,a['t'],'<section id="acte-%d" epub:type="chapter" role="doc-chapter">\n<h2>%s</h2>\n%s\n</section>'%(i,esc(a['t']),'\n'.join(a['b'])))
    toc.append({'t':a['t'],'h':'text/'+fn,'c':[]})
json.dump(spine,open('src/spine.json','w'),indent=1); json.dump(toc,open('src/toc.json','w'),indent=1,ensure_ascii=False)
open('src/lang','w').write('fr-FR'); shutil.copy('../../tools/core.css','src/css/core.css')
open('src/css/local.css','w').write(open('../es039/src/css/local.css').read()+'\nh3.bb-scene{text-align:center;font-size:1em;font-weight:normal;font-variant:small-caps;letter-spacing:.08em;margin:1.6em 0 .5em;page-break-after:avoid;break-after:avoid}\n.bb-center{text-align:center}\np.bb-cast{text-indent:0;margin:.2em 0 .6em;font-size:.92em}\n')
print(len(acts),'acts',[len(a['b']) for a in acts],'cast',len(cast))
