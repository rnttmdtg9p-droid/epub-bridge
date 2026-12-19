# wplay_it.py DIR : blocks.json + cfg.json -> src/ (play XHTML, BB play classes)
import re,json,html,os,shutil,sys
from lxml import etree
D=sys.argv[1]; os.chdir(D)
exec(open('../../tools/hdr.py').read()); HDR=HDR.replace('en-GB','it-IT')
B=json.load(open('blocks.json')); C=json.load(open('cfg.json')); NM=C['NM']
for k,v in C.get('fix',{}).items():
    if v is None: B[int(k)]=None
    else: B[int(k)]=v
B=[b for b in B if b is not None]
def inl(s):
    s=s.replace("'",'’'); s=re.sub(r'\*([^*]+)\*',r'<i>\1</i>',s); return s
def dirs(s):
    s=inl(s)
    s=re.sub(r'\((?!<i>)([^()<]*)\)',r'(<i>\1</i>)',s)          # plain (dir) -> italic
    s=re.sub(r'\(<i>([^()]*?)</i>\)',r'<i>(\1)</i>',s)          # (<i>x</i>) -> <i>(x)</i>
    return s
spine=[];toc=[]
def W(fn,t,b,typ='chapter',role='doc-chapter',intoc=True):
    sid=fn[:-6]
    x=HDR.format(t=html.escape(t,False),b='<section id="%s" epub:type="%s" role="%s">\n%s\n</section>'%(sid,typ,role,b))
    etree.fromstring(x.encode()); open('src/text/'+fn,'w').write(x); spine.append(fn)
    if intoc: toc.append({'t':t,'h':'text/'+fn,'c':[]})
shutil.rmtree('src',ignore_errors=True); os.makedirs('src/text'); os.makedirs('src/css')
cast=[b[1] for b in B if b[0]=='CAST']; sets=[b[1] for b in B if b[0]=='SET']
def castline(c):
    m=re.match(r'^(.*?)(,.*)$',c)
    if C.get('cast_html'): return c
    return '<p><span class="bb-sc">%s</span>%s</p>'%(re.sub(r'</?i>','',m.group(1)),m.group(2)) if m else '<p><span class="bb-sc">%s</span></p>'%c.rstrip('.')
cb=['<h2>Personaggi</h2>','<div class="bb-cast">']+[castline(c) if not c.startswith('<p') else c for c in C.get('cast',cast)]+['</div>']+['<p class="bb-stage"><i>%s</i></p>'%re.sub(r'</?i>','',s) for s in sets]
W('personaggi.xhtml','Personaggi','\n'.join(cb),'z3998:dramatis-personae','doc-chapter')
acts=[];cur=None
for b in B:
    if b[0]=='A': cur=[b[1],[]]; acts.append(cur); continue
    if cur: cur[1].append(b)
AN={'ATTO PRIMO':'Atto primo','ATTO SECONDO':'Atto secondo','ATTO TERZO':'Atto terzo','ATTO QUARTO':'Atto quarto','ATTO QUINTO':'Atto quinto'}
ORD={'I':'prima','II':'seconda','III':'terza','IV':'quarta','V':'quinta','VI':'sesta','VII':'settima','VIII':'ottava','IX':'nona','X':'decima','XI':'undicesima','XII':'dodicesima','XIII':'tredicesima','XIV':'quattordicesima','XV':'quindicesima'}
for ai,(an,bl) in enumerate(acts,1):
    an=AN.get(an.upper(),an); body=['<h2>%s</h2>'%an]
    for b in bl:
        k=b[0]
        if k=='S':
            t=b[1].strip().rstrip('.'); m=re.match(r'SCENA\s+([IVX]+)$',t,re.I)
            t='Scena '+ORD[m.group(1).upper()] if m else t[0]+t[1:].lower()
            body.append('<h3 class="bb-scene">%s</h3>'%t)
            if b[2]: body.append('<p class="bb-scene-cast">%s</p>'%inl(b[2]))
            continue
        if k=='D': body.append('<p class="bb-stage">%s</p>'%(dirs(b[1]) if b[1].startswith('(') else '<i>%s</i>'%re.sub(r'</?i>','',inl(b[1])))); continue
        if k=='T':
            t=b[1].rstrip('.'); t=t[0]+t[1:].lower(); body.append('<p class="bb-center">%s.</p>'%t); continue
        if k=='SP':
            nm=NM.get(b[1],b[1])
            body.append('<p class="bb-speaker">%s</p>'%nm)
            body.append('<p class="bb-speech">%s</p>'%dirs(b[2])); continue
        raise Exception(b)
    W('atto-%d.xhtml'%ai,an,'\n'.join(body))
json.dump(spine,open('src/spine.json','w'),indent=1); json.dump(toc,open('src/toc.json','w'),indent=1,ensure_ascii=False)
open('src/lang','w').write('it-IT'); shutil.copy('../../tools/core.css','src/css/core.css')
css=open('../fr243/src/css/local.css').read()+'p.bb-center{text-align:center;text-indent:0;margin:1.5em 0;letter-spacing:.05em}\n'
open('src/css/local.css','w').write(css)
print(spine, sorted(set(NM.get(b[1],b[1]) for b in B if b[0]=='SP')))
