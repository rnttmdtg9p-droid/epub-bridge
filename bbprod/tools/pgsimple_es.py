"""pgsimple_es.py PG.html START_ID LEVEL [--skip-after TEXT]  -> src/ (run in b/esNNN)
Splits PG html at hLEVEL headings from the one whose text == START_ID to the PG end marker.
Heading text: roman -> chapter titled by roman; 'EPÍLOGO'/'EPILOGO' -> epilogue; other -> chapter with that title (capitalised).
Keeps <i>/<em>/<b>, drops pagenum spans, images, anchors. Poetry/blockquote -> blockquote."""
import sys,re,json,os,shutil,html as H
from lxml import html as LH, etree
exec(open(os.path.join(os.path.dirname(__file__),'hdr.py')).read()); HDR=HDR.replace('en-GB','es-ES')
src,start,lev=sys.argv[1],sys.argv[2],sys.argv[3]
FIX=json.load(open('titles.json')) if os.path.exists('titles.json') else {}
CFG=json.load(open('cfg.json')) if os.path.exists('cfg.json') else {}
DROP=set(CFG.get('drop_p',[]))
t=open(src,encoding='utf-8').read()
t=t.split('*** END OF')[0]
doc=LH.fromstring(t); body=doc.find('.//body')
ROM=re.compile(r'^[IVXLC]+\.?$')
def inl(el):
    out=H.escape(el.text or '',quote=False)
    for c in el:
        if not isinstance(c.tag,str): out+=H.escape(c.tail or '',quote=False); continue
        cls=c.get('class') or ''
        if 'pagenum' in cls: pass
        elif c.tag in('i','em','cite'): out+='<i>'+inl(c)+'</i>'
        elif c.tag in('b','strong'): out+='<b>'+inl(c)+'</b>'
        elif c.tag=='br': out+='<br/>'
        elif c.tag=='img':
            a=(c.get('alt') or '').strip()
            if len(a)==1 and a.isalpha(): out+=a
        elif c.tag=='sup': out+='<sup>'+inl(c)+'</sup>'
        else: out+=inl(c)
        out+=H.escape(c.tail or '',quote=False)
    return out
def q(s):
    parts=re.split(r'(<[^>]+>)',s)
    for i in range(0,len(parts),2):
        p=re.sub(r'(^|[\s(\[—>¡¿])"',r'\1«',parts[i]); parts[i]=p.replace('"','»')
    return ''.join(parts)
def norm(s): s=q(s); s=re.sub(r'\*([^*<>]+)\*',r'<i>\1</i>',s); s=re.sub(r'\s*<br/>\s*','<br/>',s); s=re.sub(r'\s+',' ',s).strip(); s=re.sub(r'(<br/>\s*)+$','',s); s=re.sub(r'^(\s*<br/>)+','',s); return s.replace('<i></i>','')
docs=[];cur=None;on=False
for el in body.iter():
    if not isinstance(el.tag,str): continue
    if el.tag==f'h{lev}':
        txt=re.sub(r'\s+',' ',el.text_content()).strip()
        if txt==start: on=True
        if not on: continue
        if txt.startswith('THE FULL PROJECT') or txt in CFG.get('stop',[]): break
        cur={'h':txt,'b':[]}; docs.append(cur); continue
    if el.tag in('h3','h4','h5','h6') and on and cur is not None:
        txt=norm(inl(el))
        if txt in DROP or any(txt.startswith(x[:-1]) for x in DROP if x.endswith('…')) : continue
        if txt: cur['b'].append(('h',txt,''))
        continue
    if not on or cur is None: continue
    if el.tag=='p':
        if any(a.tag in('blockquote',) or 'poem' in (a.get('class') or '') for a in el.iterancestors()): continue
        s=norm(inl(el))
        if s in DROP or re.sub('<[^>]+>','',s) in DROP or any(x.endswith('…') and re.sub('<[^>]+>','',s).startswith(x[:-1]) for x in DROP): continue
        ls=s.split('<br/>')
        if len(ls)>=3 and max(len(re.sub('<[^>]+>','',l)) for l in ls)<62: cur['b'].append(('v',s,''))
        elif s:
            s=s.replace('<br/>',' '); cur['b'].append(('p',s,el.get('class') or ''))

    elif el.tag=='tr':
        tds=[norm(inl(td)) for td in el if isinstance(td.tag,str) and td.tag in('td','th')]
        tds=[t for t in tds if t]
        if len(tds)>=2: cur['b'].append(('p','<b>'+tds[0]+'</b> '+' '.join(tds[1:]),'bb-gloss'))
        elif tds: cur['b'].append(('p',tds[0],''))
    elif el.tag=='div' and 'poem' in (el.get('class') or '').split() or el.tag=='blockquote':
        if any(a.tag=='blockquote' or 'poem' in (a.get('class') or '') for a in el.iterancestors()): continue
        lines=[norm(inl(x)) for x in el.iter() if isinstance(x.tag,str) and (x.tag=='p' or (x.tag=='span' and re.match(r'i\d*$',(x.get('class') or '').split()[0] if (x.get('class') or '').split() else '')) or (x.tag=='div' and 'verse' in (x.get('class') or '')))]
        lines=[l for l in lines if l]
        if not lines: lines=[norm(inl(el))]
        cur['b'].append(('bq',lines,''))
shutil.rmtree('src',ignore_errors=True); os.makedirs('src/text'); os.makedirs('src/css')
spine=[];toc=[]
def W(f,tt,b):
    x=HDR.format(t=tt,b=b); etree.fromstring(x.encode()); open('src/text/'+f,'w').write(x); spine.append(f)
def body_html(b):
    o=[]
    for k,s,c in b:
        if k=='p' and c=='bb-gloss': o.append(f'<p class="bb-gloss">{s}</p>')
        elif k=='p' and c.split() and c.split()[0] in ('r','right'): o.append(f'<p class="bb-right">{s}</p>')
        elif k=='p': o.append(f'<p>{s}</p>')
        elif k=='v': o.append(f'<p class="bb-verse">{s}</p>')
        elif k=='h': o.append(f'<p class="bb-vtitle">{s}</p>')
        else: o.append('<blockquote>\n'+'\n'.join(f'<p>{l}</p>' for l in s)+'\n</blockquote>')
    return '\n'.join(o)
cn=0
for d in docs:
    h=FIX.get(d['h'],d['h']); h=re.sub(r'^CAP[IÍ]TULO\s+','',h,flags=re.I)
    if h=='@ded':
        b=[x for x in d['b']]; sig=''
        if b and b[-1][0]=='h': sig=f'<p class="bb-sign">{b[-1][1]}</p>'; b=b[:-1]
        W('dedicatoria.xhtml','Dedicatoria',f'<section id="dedicatoria" epub:type="dedication" role="doc-dedication">\n<p class="bb-dedhead">{norm(inl(LH.fromstring("<span>"+H.escape(d["h"])+"</span>")))}</p>\n{body_html(b)}\n{sig}\n</section>')
        continue
    mm=re.match(r'^([IVXLC]+)(?:\.\s*|\s+)[—-]?\s*(\S.*)$',h)
    if mm and not ROM.match(h):
        cn+=1; r,ti=mm.group(1),mm.group(2).rstrip('.'); f=f'chapter-{cn:02d}.xhtml'
        W(f,f'{r}. {ti}',f'<section id="chapter-{cn:02d}" epub:type="chapter" role="doc-chapter">\n<hgroup>\n<h2 epub:type="ordinal z3998:roman">{r}</h2>\n<p epub:type="title">{H.escape(ti,quote=False)}</p>\n</hgroup>\n{body_html(d["b"])}\n</section>')
        toc.append({'t':f'{r}. {ti}','h':'text/'+f,'c':[]}); continue
    if ROM.match(h):
        cn+=1; r=h.rstrip('.'); f=f'chapter-{cn:02d}.xhtml'
        W(f,r,f'<section id="chapter-{cn:02d}" epub:type="chapter" role="doc-chapter">\n<h2 epub:type="ordinal z3998:roman">{r}</h2>\n{body_html(d["b"])}\n</section>')
        toc.append({'t':r,'h':'text/'+f,'c':[]})
    elif h.upper().replace('Í','I') in('EPILOGO',):
        W('epilogo.xhtml','Epílogo',f'<section id="epilogo" epub:type="epilogue" role="doc-epilogue">\n<h2 epub:type="title">Epílogo</h2>\n{body_html(d["b"])}\n</section>')
        toc.append({'t':'Epílogo','h':'text/epilogo.xhtml','c':[]})
    else:
        cn+=1; f=f'chapter-{cn:02d}.xhtml'
        W(f,h,f'<section id="chapter-{cn:02d}" epub:type="chapter" role="doc-chapter">\n<h2 epub:type="title">{H.escape(h)}</h2>\n{body_html(d["b"])}\n</section>')
        toc.append({'t':h,'h':'text/'+f,'c':[]})
json.dump(spine,open('src/spine.json','w'),indent=1); json.dump(toc,open('src/toc.json','w'),indent=1,ensure_ascii=False)
open('src/lang','w').write('es-ES'); shutil.copy(os.path.join(os.path.dirname(__file__),'core.css'),'src/css/core.css')
open('src/css/local.css','w').write('''p.bb-verse{text-indent:0;margin:.8em 0 .8em 2em}
p.bb-vtitle{text-indent:0;text-align:center;margin:1.2em 0 .4em;font-variant:small-caps;letter-spacing:.05em}
p.bb-gloss{text-indent:-1.5em;margin-left:1.5em}
p.bb-right{text-align:right;text-indent:0;font-style:italic;margin:.5em 0 1.5em}
p.bb-sign{text-align:right;text-indent:0;font-variant:small-caps;margin-top:1em}
p.bb-dedhead{text-indent:0;text-align:center;margin:2em 0 1.5em;font-variant:small-caps}
''')
print(len(spine),'docs',sum(len(d['b']) for d in docs),'blocks')
