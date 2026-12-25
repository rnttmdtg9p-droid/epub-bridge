# beuchot_fr.py : build src/ from PG Beuchot-edition Voltaire etext (dl/pg.html) using cfg.json
# cfg: {"sections":[{"t":"Title","fn":"x.xhtml","type":"preface|chapter|foreword","from":"id00022","to":"id00028","h":"display title or null"}],
#       "omit":[["start text","end text"],...], "replace":[["a","b"],...]}
import re,json,html,os,shutil,sys
from lxml import etree
exec(open('/home/user/W/tools/hdr.py').read()); HDR=HDR.replace('en-GB','fr-FR')
exec(open('/home/user/W/b/fr225/build.py').read().split('def ital')[0].split('HDR.replace')[1].split('\n',1)[1])
ESC=lambda s:s.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
C=json.load(open('cfg.json')); t=re.sub(r'\s+',' ',open('dl/pg.html').read())
for a,b in C.get('replace',[]): t=t.replace(a,b)
for a,b in C.get('omit',[]):
    i=t.find(a); j=t.find(b,i)
    assert i>0 and j>0,(a,b); t=t[:i]+t[j+len(b):]
els=re.findall(r'<(p|h\d) id="(id\d+)"[^>]*>(.*?)</\1>',t,re.S)
ids=[e[1] for e in els]
def F(s):
    s=html.unescape(s); s=re.sub(r'\s+',' ',s).strip()
    s=re.sub(r'\[(\w+)\]',lambda m:'@@N%s@@'%m.group(1),s)
    parts=re.split(r'(<[^>]+>|@@N[^@]+@@)',s)
    x=''.join(p if p.startswith(('<','@@')) else fr(ESC(p)) for p in parts)
    x=re.sub(r'&(amp|lt|gt) ;',r'&\1;',x); x=re.sub(r'<(/?)i>',r'<\1i>',x)
    return x.replace('Oeuvres','Œuvres').strip()
notes={}; spine=[]; toc=[]
shutil.rmtree('src',ignore_errors=True); os.makedirs('src/text'); os.makedirs('src/css')
for si,S in enumerate(C['sections']):
    a=ids.index(S['from']); b=ids.index(S['to'])
    B=[]
    for tag,i,s in els[a:b+1]:
        raw=s
        m=re.match(r'\s*\[(\w+)\]\s*(.*)$',html.unescape(raw),re.S)
        if m:
            k='s%d_%s'%(si,m.group(1)); notes[k]=F(m.group(2)); continue
        if tag!='p': continue
        if '<br>' in raw and len(re.findall('<br>',raw))>=2:
            L=[F(x) for x in raw.split('<br>') if x.strip()]
            B.append('<blockquote class="bb-poem"><p class="bb-verse">%s</p></blockquote>'%'<br/>'.join(L)); continue
        x=F(raw)
        if re.fullmatch(r'[—\- ]+',re.sub('<[^>]+>','',x)) : B.append('<hr class="bb-break"/>'); continue
        B.append('<p>%s</p>'%x)
    body='\n'.join(B)
    body=re.sub(r'@@N(\w+)@@',lambda m:'@@Ns%d_%s@@'%(si,m.group(1)),body)
    typ=S.get('type','chapter'); role={'chapter':'doc-chapter','preface':'doc-preface','foreword':'doc-foreword'}[typ]
    hd=S.get('h') or ESC(S['t'])
    sec='<section id="%s" epub:type="%s" role="%s">\n<h2>%s</h2>\n%s\n</section>'%(S['fn'][:-6],typ,role,hd,body)
    x=HDR.format(t=ESC(S['t']),b=sec); etree.fromstring(x.encode())
    open('src/text/'+S['fn'],'w').write(x); spine.append(S['fn']); toc.append({'t':S['t'],'h':'text/'+S['fn'],'c':[]})
json.dump(notes,open('notes.json','w'),ensure_ascii=False,indent=0)
json.dump(spine,open('src/spine.json','w'),indent=1); json.dump(toc,open('src/toc.json','w'),indent=1,ensure_ascii=False)
open('src/lang','w').write('fr-FR'); shutil.copy('/home/user/W/tools/core.css','src/css/core.css')
open('src/css/local.css','w').write('blockquote.bb-poem{margin:1em 2em}\np.bb-verse{text-indent:0;text-align:left}\nhr.bb-break{border:0;text-align:center;margin:1em 0}\nhr.bb-break:after{content:"* * *"}\np.bb-sub{text-align:center;text-indent:0;font-style:italic;margin:0 0 1.5em}\n')
print(spine,len(notes),'notes')
