# Generic writer for fr.wikisource Houssiaux single-page Balzac works.
# usage: python3 wshous_fr.py "Title"   (run inside b/frNNN, reads ws/main.html)
import re,json,os,shutil,html,sys
from lxml import etree, html as H
exec(open('../../tools/hdr.py').read()); HDR=HDR.replace('en-GB','fr-FR')
exec(open('../fr225/build.py').read().split('def ital')[0].split("HDR.replace('en-GB','fr-FR')")[1].split('\n',1)[1])
TITLE=sys.argv[1]
d=H.parse('ws/main.html'); roots=d.xpath('//div[contains(@class,"prp-pages-output")]')
def inl(e):
    out=[html.escape(e.text or '',quote=False)]
    for c in e:
        if c.tag=='i' or (c.tag=='span' and c.get('lang')): out.append('<i>'+inl(c)+'</i>')
        elif c.tag=='br': out.append('<br/>')
        elif c.tag in('style','link','sup') or 'pagenum' in (c.get('class') or '') or 'ws-pagenum' in (c.get('class') or ''): pass
        else: out.append(inl(c))
        out.append(html.escape(c.tail or '',quote=False))
    return ''.join(out)
TAG=re.compile(r'(</?i>|<br/>)')
def ty(s):
    s=re.sub(r'\s+',' ',s.replace('\xa0',' ').replace(' ',' ').replace('﻿','')).strip()
    r=[]
    for p in TAG.split(s):
        r.append(p if TAG.fullmatch(p or 'x') else fr(p))
    x=''.join(r); x=re.sub(r'&(amp|lt|gt) ;',r'&\1;',x)
    x=re.sub(r'<i>\s*</i>','',x); x=re.sub(r'</i>(\s*)<i>',r'\1',x)
    return re.sub(r'^(<br/>\s*)+|(\s*<br/>)+$','',x).strip()
def sc(t):
    t=t.strip().rstrip('.').strip(); return t[:1]+t[1:].lower() if t.isupper() else t
ded=[];chs=[];started=False;cur=None
def new(t): 
    global cur; cur={'t':t,'it':[]}; chs.append(cur)
for root in roots:
    for e in root:
        cls=e.get('class') or ''; st=e.get('style') or ''
        if e.tag in('style','link','meta','hr','figure') or 'ws-noexport' in cls or 'headertemplate' in cls: continue
        txt=e.text_content().strip()
        if e.tag=='h2': started=True; continue
        if not started or not txt: continue
        if e.tag=='h3' or e.tag=='h4':
            new(sc(txt)); continue
        if e.tag=='div' and 'ws-p' in cls and not chs:
            for c in e:
                s=c.get('style') or ''; tx=c.text_content().strip()
                if not tx: continue
                if 'center' in s: ded.append(('h',ty(inl(c))))
                elif 'right' in s or 'margin-left' in s: ded.append(('s',ty(inl(c))))
                else: ded.append(('p',ty(inl(c))))
            continue
        if e.tag=='div' and 'center' in st and not chs and not any(k=='p' for k,_ in ded) and len(txt)<120:
            ded.append(('h',ty(inl(e)))); continue
        if cur is None and ded and e.tag=='div' and 'right' in st: ded.append(('s',ty(inl(e)))); continue
        if cur is None: new(None)
        if e.tag=='div' and 'right' in st: cur['it'].append(('date',ty(inl(e)))); continue
        if e.tag=='div' and 'center' in st: cur['it'].append(('c',ty(inl(e)))); continue
        if e.tag=='div' and 'margin-left' in st:
            ps=e.xpath('./p') or [e]; cur['it'].append(('letter',[ty(inl(p)) for p in ps if p.text_content().strip()])); continue
        if e.tag=='div': print('DIV?',st,txt[:80]); continue
        cur['it'].append(('p',ty(inl(e))))
shutil.rmtree('src',ignore_errors=True); os.makedirs('src/text'); os.makedirs('src/css')
def render(items):
    o=[]
    for k,x in items:
        if k=='p': o.append('<p>%s</p>'%x)
        elif k=='c': o.append('<p class="bb-center">%s</p>'%x)
        elif k=='letter': o.append('<blockquote class="bb-letter">%s</blockquote>'%''.join('<p>%s</p>'%y for y in x))
        elif k=='date': o.append('<p class="bb-sign bb-dateline">%s</p>'%x)
    return '\n'.join(o)
spine=[];toc=[]
if ded:
    b=''.join({'h':'<p class="bb-center">%s</p>','s':'<p class="bb-sign">%s</p>','p':'<p class="bb-dedtext">%s</p>'}[k]%x for k,x in ded)
    x=HDR.format(t='Dédicace',b='<section id="dedicace" epub:type="dedication" role="doc-dedication" class="bb-ded">\n%s\n</section>'%b)
    etree.fromstring(x.encode()); open('src/text/dedicace.xhtml','w').write(x); spine.append('dedicace.xhtml')
ROM=['I','II','III','IV','V','VI','VII','VIII','IX','X','XI','XII','XIII','XIV','XV']
for i,c in enumerate(chs,1):
    fn='cap-%02d.xhtml'%i
    if c['t'] is None:
        h='<h2>%s</h2>'%html.escape(TITLE,quote=False); t=TITLE
    else:
        m=re.match(r'^([IVXL]+)\.\s*(.*)$',c['t'])
        if m:
            r,tt=m.group(1),m.group(2); tt=tt[:1].upper()+tt[1:]
            h='<hgroup><h2 epub:type="ordinal z3998:roman">%s</h2><p epub:type="title">%s</p></hgroup>'%(r,html.escape(tt,quote=False)); t='%s. %s'%(r,tt)
        else: h='<h2>%s</h2>'%html.escape(c['t'],quote=False); t=c['t']
    x=HDR.format(t=html.escape(t,quote=False),b='<section id="cap-%02d" epub:type="chapter" role="doc-chapter">\n%s\n%s\n</section>'%(i,h,render(c['it'])))
    etree.fromstring(x.encode()); open('src/text/'+fn,'w').write(x); spine.append(fn); toc.append({'t':t,'h':'text/'+fn,'c':[]})
json.dump(spine,open('src/spine.json','w'),indent=1); json.dump(toc,open('src/toc.json','w'),indent=1,ensure_ascii=False)
open('src/lang','w').write('fr-FR')
for f in ('core.css','local.css'):
    s='../fr011/src/css/'+f
    if os.path.exists(s): shutil.copy(s,'src/css/'+f)
print('ded',len(ded),'chapters',len(chs),[len(c['it']) for c in chs])
