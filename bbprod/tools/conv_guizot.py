import re,json,os,shutil,sys
TITLEH2=sys.argv[1] if len(sys.argv)>1 else 'MACBETH'; NT=sys.argv[2] if len(sys.argv)>2 else 'Macbeth'
from lxml import etree, html as LH
exec(open('../../tools/hdr.py').read()); HDR=HDR.replace('en-GB','fr-FR')
def fr(t):
    t=t.replace("'","’")
    t=re.sub(r'(?<=[^\s\d]) ?([;!?])(?=[\s—.…)»"’<]|$)',lambda m:' '+m.group(1),t)
    t=re.sub(r'(?<=[^\s\d]) ?:(?=\s|$)',' :',t)
    return t
def esc(t): return fr(t).replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
def inner(e):
    s=esc(e.text or '')
    for c in e:
        if not isinstance(c.tag,str): s+=esc(c.tail or ''); continue
        if c.tag in ('i','em'): s+='<i>'+inner(c)+'</i>'
        elif c.tag=='br': s+=' '
        elif c.tag in('a','sup'):
            if c.get('id') or c.get('class')=='pginternal' or c.tag=='sup': pass
            else: s+=inner(c)
        else: s+=inner(c)
        s+=esc(c.tail or '')
    return re.sub(r'\s+',' ',s.replace('\ue000',' ')).strip()
doc=LH.fromstring(open('dl/pg.html',encoding='utf8').read())
for e in doc.xpath('//a[@id and starts-with(@id,"footnotetag")]|//a[@class="pginternal"][sup]'):
    t=e.tail or ''; p=e.getparent(); prev=e.getprevious()
    if prev is not None: prev.tail=(prev.tail or '')+t
    else: p.text=(p.text or '')+t
    p.remove(e)
for br in doc.xpath('//br'):
    br.tail='\ue000'+(br.tail or '')
body=doc.xpath('//body')[0]
els=[e for e in body.iter() if isinstance(e.tag,str) and e.tag in('h2','h3','p','blockquote') ]
notice=[];cast=[];acts=[];cur=None;mode=None;setting=None
def cap(t):
    t=t.strip().rstrip('.'); t=t[0]+t[1:].lower()
    return re.sub(r'\b(i|ii|iii|iv|v|vi|vii|viii|ix|x)\b',lambda m:m.group(1).upper(),t)
PROP={'macbeth','lady','macduff','malcolm','rosse','banquo','lenox','duncan','siward','seyton','angus','menteith','caithness','donalbain','fleance','hécate','et'}
STOP={'bouffon','héraut','le','la','les','un','une','de','du','des','et','au','aux','d’','l’','premier','premiere','deuxième','troisième','second','seconde','ensemble','sénateurs','officiers','messagers','musiciens','matelots','suite','duc','venise','sénateur','soldats','gentilshommes','lords','suivants','servantes','dames','la','frère','mère','père','fils','roi','reine'}
castw=set()
def sn(n):
    global castw
    if not castw:
        for c in cast:
            for w in re.split(r"[ ,’-]+",re.split(r',',c)[0]):
                if w.isupper() and len(w)>2: castw.add(w.lower())

    w=n.strip().rstrip('.').lower().split(' ')
    out=[]
    for k,x in enumerate(w):
        if (x in PROP or x in castw) and x not in STOP or (x=="l’" ): out.append(x.capitalize())
        else: out.append(x)
    n=' '.join(out).rstrip('-'); n=n[0].upper()+n[1:]
    return n
for e in els:
    cl=e.get('class') or ''
    if e.tag=='blockquote' : continue
    if any(a.tag=='blockquote' for a in e.iterancestors()): continue
    t=re.sub(r'\s+',' ',e.text_content()).strip()
    if e.tag=='h3' and t.startswith('NOTICE'): mode='notice'; continue
    if e.tag=='h2' and t==TITLEH2: mode='cast'; continue
    if e.tag=='p' and t=='PERSONNAGES': mode='cast'; continue
    if e.tag=='h2' and t.startswith('ACTE'): cur={'t':cap(t),'b':[]}; acts.append(cur); mode='act'; continue
    if e.tag=='h2' and t.startswith('THE FULL'): break
    if mode=='notice' and e.tag=='p' and not e.getparent().get('class'): notice.append('<p>%s</p>'%inner(e)); continue
    if mode=='cast':
        if e.tag=='p' and e.find('br') is not None:
            cast.extend([x.strip() for x in e.text_content().split('\ue000') if x.strip()]); continue
        if e.tag=='p' and e.getparent().tag=='div' and e.getparent().get('class')=='stanza' and not cl: cast.append(t)
        elif e.tag=='p' and 'i2' in cl: cast.append('— '+t)
        elif e.tag=='p' and t.startswith('La scène est'): setting=t
        continue
    if mode!='act': continue
    if e.tag=='h3': cur['b'].append('<h3 class="bb-scene">%s</h3>'%esc(cap(t))); continue
    if e.tag!='p': continue
    if cl=='stage1': cur['b'].append('<p class="bb-stage"><i>%s</i></p>'%inner(e).replace('<i>','').replace('</i>','')); continue
    if cl in ('i10','i6','i4'):
        cur['b'].append('<p class="bb-verse">%s</p>'%inner(e)); continue
    m=re.match(r'^([A-ZÉÈÊÀÂÎÔÛÇ][A-ZÉÈÊÀÂÎÔÛÇ \'\-]+?)(?:, (<i>.*?</i>|[^.—]*?))?\.—(.*)$',inner(e).replace('’',"'"),re.S) if False else None
    raw=inner(e)
    m=re.match(r"^([A-ZÉÈÊÀÂÎÔÛÇ][A-ZÉÈÊÀÂÎÔÛÇ ’\-]+?)(?:[,.]? ?<i>(.*?)</i>)?[.,]?—(.*)$",raw,re.S)
    m2=re.match(r"^([A-ZÉÈÊÀÂÎÔÛÇ][A-ZÉÈÊÀÂÎÔÛÇ ’\-]+?)\.?$",raw)
    if raw.startswith('FIN DU') or raw.startswith('FIN DE'):
        cur['b'].append('<p class="bb-center"><i>%s</i></p>'%esc(raw.capitalize().replace('ii','II'))); continue
    if m:
        cur['b'].append('<p class="bb-speaker">%s</p>'%sn(m.group(1)))
        if m.group(2): cur['b'].append('<p class="bb-stage"><i>%s</i></p>'%re.sub('</?i>','',m.group(2)))
        cur['b'].append('<p>%s</p>'%m.group(3).strip())
    elif m2 and len(raw)<45:
        cur['b'].append('<p class="bb-speaker">%s</p>'%sn(m2.group(1)))
    else:
        cur['b'].append('<p>%s</p>'%raw.replace('MACDUFF—','',1) if False else '<p>%s</p>'%raw)
shutil.rmtree('src',ignore_errors=True); os.makedirs('src/text'); os.makedirs('src/css')
spine=[];toc=[]
def W(fn,t,b):
    x=HDR.format(t=t,b=b); etree.fromstring(x.encode()); open('src/text/'+fn,'w').write(x); spine.append(fn)
W('notice.xhtml','Notice sur '+NT,'<section id="notice" epub:type="foreword" role="doc-foreword">\n<h2>Notice sur '+NT+'</h2>\n%s\n</section>'%'\n'.join(notice))
toc.append({'t':'Notice sur '+NT,'h':'text/notice.xhtml','c':[]})
cl=[]
for c in cast:
    if c.startswith('— '): cl.append('<p>%s</p>'%esc(c[2:].rstrip('.')))
    else: cl.append('<p>%s</p>'%esc(c.rstrip('.')))
W('personnages.xhtml','Personnages','<section id="personnages" epub:type="chapter" role="doc-chapter">\n<h2>Personnages</h2>\n<div class="bb-cast">\n%s\n</div>\n<p><i>%s</i></p>\n</section>'%('\n'.join(cl),esc(setting or '')))
toc.append({'t':'Personnages','h':'text/personnages.xhtml','c':[]})
for i,a in enumerate(acts,1):
    fn='acte-%d.xhtml'%i
    W(fn,a['t'],'<section id="acte-%d" epub:type="chapter" role="doc-chapter">\n<h2>%s</h2>\n%s\n</section>'%(i,esc(a['t']),'\n'.join(a['b'])))
    toc.append({'t':a['t'],'h':'text/'+fn,'c':[]})
json.dump(spine,open('src/spine.json','w'),indent=1); json.dump(toc,open('src/toc.json','w'),indent=1,ensure_ascii=False)
open('src/lang','w').write('fr-FR'); shutil.copy('../../tools/core.css','src/css/core.css')
open('src/css/local.css','w').write(open('../fr371/src/css/local.css').read())
print(len(notice),len(cast),[len(a['b']) for a in acts])
