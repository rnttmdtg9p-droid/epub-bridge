import re,json,os,shutil,html as H
from lxml import etree, html as LH
exec(open('../../tools/hdr.py').read()); HDR=HDR.replace('en-GB','it-IT')
doc=LH.fromstring(open('dl/pg.html',encoding='utf-8').read())
body=doc.find('body')
SUP={'¹':'1','²':'2','³':'3'}
def txt(s):
    s=H.escape(s,quote=False).replace("'",'’')
    return s
def inner(e):
    out=[txt(e.text or '')]
    for c in e:
        if c.tag in ('i','em'): out.append('<i>'+inner(c)+'</i>')
        elif c.tag=='br': out.append('\n')
        elif c.tag in ('a','span','b','strong'): out.append(inner(c))
        else: raise Exception(c.tag)
        out.append(txt(c.tail or ''))
    return ''.join(out)
def clean(s):
    s=s.replace('\xa0',' ')
    s=re.sub(r'_([^_]+)_',r'<i>\1</i>',s)
    s=re.sub(r'\s*—\s*',' — ',s); s=re.sub(r'\s+',' ',s).strip()
    s=re.sub(r'^— ','— ',s); s=re.sub(r'(«|\(|“) — ',r'\1— ',s)
    s=s.replace(':-',': — ')
    return s
# note markers
pending=[]; notes={}; nid=[0]
def marks(s):
    def rep(m):
        nid[0]+=1; k=f'n{nid[0]}'; pending.append((m.group(0),k)); return f'@@N{k}@@'
    return re.sub('[¹²³]',rep,s)
def addnote(raw):
    m=re.match(r'\s*([¹²³])\s*(.*)$',raw,re.S)
    sym,t=m.group(1),clean(m.group(2))
    for i,(s,k) in enumerate(pending):
        if s==sym:
            pending.pop(i); notes[k]=f'<p>{t}</p>'; return
    raise Exception('orphan note '+t[:60])
def isverse(raw):
    L=[l for l in raw.split('\n') if l.strip()]
    return len(L)>1 and all(l.startswith('\xa0\xa0\xa0') for l in L)
def verse(raw):
    L=[l for l in raw.split('\n') if l.strip()]
    ind=[len(l)-len(l.lstrip('\xa0 ')) for l in L]
    att=None
    k=len(L)
    while k>2 and ind[k-1]>min(ind)+8: k-=1
    if k<len(L): att=clean(' '.join(L[k:])); L=L[:k]
    return [marks(clean(l)) for l in L],att
def poem(L,att):
    s='<div class="bb-poem"><p class="bb-verse">'+'<br/>'.join(L)+'</p>'
    if att: s+=f'<p class="bb-attrib">{att}</p>'
    return s+'</div>'
B=[]
for c in body.iter('p','h1','h2','h3','h4','h5'):
    B.append(c)
chs=[]; cur=None; state=None; epi_ok=False; last_epi=None
ORD=None; EB=[]
for e in B:
    raw=inner(e) if e.tag!='h1' else e.text_content()
    t=clean(re.sub('<[^>]+>','',raw))
    eid=e.get('id') or ''
    if e.tag=='p' and eid=='id00014':
        cur={'kind':'pref','t':'Avvertimento dell’editore','b':[],'ep':'foreword'}; chs.append(cur); state='on'
    if state is None: continue
    if e.tag=='h4':
        if t.startswith('FINE'): break
        continue
    if e.tag=='h1': continue
    if e.tag=='h2':
        if t.startswith('AL BENEVOLO'):
            cur={'kind':'pref','t':'Al benevolo lettore','b':[],'ep':'preface'}; chs.append(cur); continue
        m=re.match(r'CAPITOLO (\w+)',t)
        cur={'kind':'ch','n':len([c for c in chs if c['kind']=='ch'])+1,'t':None,'b':[]}; chs.append(cur); epi_ok=False; continue
    if e.tag=='h5':
        if cur['kind']=='ch' and cur['t'] is None:
            tt=t.rstrip('.'); cur['t']=tt[0]+tt[1:].lower(); epi_ok=True; continue
        if t in ('F. LE MONNIER.','F.-D. GUERRAZZI.'): cur['b'].append('<p class="bb-signature">'+{'F. LE MONNIER.':'F. Le Monnier.','F.-D. GUERRAZZI.':'F.-D. Guerrazzi.'}[t]+'</p>'); continue
        if t in ('MESSO.','SOFONISBA.'):
            EB.append(f'<p class="bb-speaker">{t.rstrip(".").capitalize()}</p>'); epi_ok=True; continue
        if t=='«È.»': cur['b'].append('<p>«È.»</p>'); continue
        raise Exception('h5 '+t)
    if e.tag=='p':
        if re.match(r'\s*[¹²³]',raw): addnote(raw); continue
        if not t: continue
        if isverse(raw):
            L,att=verse(raw)
            if epi_ok:
                EB.append('<p>'+'<br/>'.join(L)+'</p>')
                if att or not EB[0].startswith('<p class="bb-speaker"'):
                    s='<div class="bb-epigraph" epub:type="epigraph">'+''.join(EB)
                    if att: s+=f'<p class="bb-signature">{att}</p>'
                    cur['b'].append(s+'</div>'); EB.clear(); epi_ok=False
                continue
            cur['b'].append(poem(L,att)); continue
        epi_ok=False
        s=marks(clean(raw))
        if cur['kind']=='pref' and re.match(r'(<i>)?(Giugno|Dal Carcere)',s): cur['b'].append(f'<p class="bb-signature">{s}</p>'); continue
        cur['b'].append(f'<p>{s}</p>')
assert not pending, pending
ROMAN=['I','II','III','IV','V','VI','VII','VIII','IX','X','XI','XII','XIII','XIV','XV','XVI','XVII','XVIII','XIX','XX','XXI','XXII','XXIII','XXIV','XXV','XXVI','XXVII','XXVIII','XXIX','XXX']
shutil.rmtree('src',ignore_errors=True); os.makedirs('src/text'); os.makedirs('src/css')
spine=[];toc=[];cn=0
for c in chs:
    cn+=1; cid=f'chapter-{cn:02d}'; ff=cid+'.xhtml'
    if c['kind']=='pref':
        b=f'<section id="{cid}" epub:type="{c["ep"]}" role="doc-{c["ep"]}">\n<h2 epub:type="title">{c["t"]}</h2>\n'+'\n'.join(c['b'])+'\n</section>'; tt=c['t']
    else:
        r=ROMAN[c['n']-1]; t=c['t'].replace('del fulmine','<i>del fulmine</i>').replace('cavaliere','Cavaliere').replace('svevia','Svevia').replace('lombarda','Lombarda').replace('Messinella','Messinella').replace('benevento','Benevento').replace('saracino','Saracino').replace('prova di dio','prova di Dio')
        b=f'<section id="{cid}" epub:type="chapter" role="doc-chapter">\n<hgroup>\n<h2 epub:type="ordinal z3998:roman">{r}</h2>\n<p epub:type="title">{t}</p>\n</hgroup>\n'+'\n'.join(c['b'])+'\n</section>'; tt=f'{r}. {t}'
    x=HDR.format(t=re.sub('<[^>]+>','',tt),b=b); 
    try: etree.fromstring(x.replace("@@","").encode())
    except Exception as ex: print(ff,ex); print(x.split("\n")[9][:800]); raise
    open('src/text/'+ff,'w').write(x); spine.append(ff)
    toc.append({'t':re.sub('<[^>]+>','',tt),'h':'text/'+ff,'c':[]})
json.dump(spine,open('src/spine.json','w'),indent=1); json.dump(toc,open('src/toc.json','w'),indent=1,ensure_ascii=False)
json.dump(notes,open('notes.json','w'),ensure_ascii=False,indent=0)
open('src/lang','w').write('it-IT'); shutil.copy('../../tools/core.css','src/css/core.css')
open('src/css/local.css','w').write('div.bb-poem{margin:1em 0}\np.bb-verse{text-indent:0;margin:0 0 .6em 2em;text-align:left;font-style:italic}\np.bb-attrib{text-align:right;text-indent:0;font-variant:small-caps;margin-right:8%}\np.bb-signature{text-align:right;text-indent:0}\ndiv.bb-epigraph{margin:1em 8% 1.5em 12%;font-style:italic}\ndiv.bb-epigraph p{text-indent:0;text-align:left}\ndiv.bb-epigraph p.bb-speaker{font-style:normal;font-variant:small-caps;letter-spacing:.05em;margin-top:.4em}\ndiv.bb-epigraph p.bb-signature{text-align:right;font-style:normal;font-variant:small-caps;letter-spacing:.05em}\n')
print(len(spine),len(notes),sum(len(re.sub('<[^>]+>',' ',' '.join(c.get('b',[]))).split()) for c in chs))
for t in toc: print(t['t'])
