import re,json,html,os,shutil,math,sys
from lxml import etree
exec(open('/home/user/W/tools/hdr.py').read()); HDR=HDR.replace('en-GB','it-IT')
os.chdir(sys.argv[1]); TH0=int(sys.argv[2]) if len(sys.argv)>2 else 4500
B=json.load(open('blocks.json'))
SPFIX=json.load(open('spfix.json')) if os.path.exists('spfix.json') else {}
def inl(s,stage=False):
    s=s.replace("'",'’'); s=html.escape(s,False)
    if stage: s=re.sub(r'\*([^*]+)\*',r'</i>\1<i>',s)
    else: s=re.sub(r'\*([^*]+)\*',r'<i>\1</i>',s)
    s=s.replace('<i></i>','')
    return s
def stage(t): return ('<p class="bb-stage"><i>%s</i></p>'%inl(t,True)).replace('<i></i>','')
spine=[];toc=[]
def W(fn,t,b,typ='chapter',role='doc-chapter',intoc=True):
    sid=fn[:-6]
    x=HDR.format(t=html.escape(t,False),b='<section id="%s" epub:type="%s" role="%s">\n%s\n</section>'%(sid,typ,role,b))
    etree.fromstring(x.encode()); open('src/text/'+fn,'w').write(x); spine.append(fn)
    if intoc: toc.append({'t':t,'h':'text/'+fn,'c':[]})
shutil.rmtree('src',ignore_errors=True); os.makedirs('src/text'); os.makedirs('src/css')
i0=[i for i,b in enumerate(B) if b[0]=='A'][0]
cast=B[:i0]
cb=['<h2>Personaggi</h2>','<div class="bb-cast">']; tail=[]
for k,t,n in cast:
    if k=='T': continue
    if k=='D': tail.append(stage(t)); continue
    t=t.rstrip('.')
    m=re.match(r'^([^,]+)(,.*)?$',t)
    cb.append('<p><span class="bb-sc">%s</span>%s</p>'%(inl(m.group(1)),inl(m.group(2) or '')))
cb+=['</div>']+tail
W('personaggi.xhtml','Personaggi','\n'.join(cb),'z3998:dramatis-personae','doc-chapter')
acts=[]
for b in B[i0:]:
    if b[0]=='A': acts.append([b[1],[]]); continue
    acts[-1][1].append(b)
for ai,(an,bl) in enumerate(acts,1):
    out=[]; insp=False; first=True
    for j,(k,t,n) in enumerate(bl):
        if k=='T' and first and t[:1].isupper() and len(t)>30: out.append(('X',stage(t),0)); continue
        first=False
        if k=='S':
            nm=t.strip().rstrip('.'); nm=nm[0]+nm[1:].lower()
            out.append(('SC','<h3 class="bb-scene">%s</h3>'%nm,0)); insp=False; continue
        if k=='P':
            t=re.sub(r'\b([A-ZÀ-Ù])([A-ZÀ-Ù’]+)\b',lambda m:m.group(1)+m.group(2).lower(),t)
            out.append(('X','<p class="bb-scene-cast">%s</p>'%inl(t),0)); continue
        if k=='T':
            t=t.replace('*','')
            if re.match(r'^(Tela|Cala la tela)',t): out.append(('X','<p class="bb-center">%s</p>'%inl(t),0)); continue
            out.append(('X',stage(t),0)); insp=False; continue
        if k=='SPK':
            nm=SPFIX.get(t,[t,''])
            out.append(('SP','<p class="bb-speaker">%s</p>'%inl(nm[0]),0)); insp=True
            if nm[1]: out.append(('D',stage(nm[1]),0))
            continue
        if k=='D': out.append(('D' if insp else 'X',stage(t),0)); continue
        if k=='X':
            if not insp: print('stage-ified',ai,n,t[:60]); out.append(('X',stage(t),0)); continue
            out.append(('T','<p class="bb-speech">%s</p>'%inl(t),len(t.split()))); continue
        raise Exception(k)
    tot=sum(w for _,_,w in out); nf=max(1,round(tot/TH0)); TH=tot/nf
    files=[['<h2>%s</h2>'%an]]; words=0
    for k,h,w in out:
        if k=='SC' and words>=TH*0.8 and len(files)<nf: files.append([]); words=0
        files[-1].append(h); words+=w
    for fi,body in enumerate(files):
        fn='atto-%d%s.xhtml'%(ai,'' if fi==0 else '-%02d'%(fi+1))
        W(fn,an,'\n'.join(body),intoc=(fi==0))
    print(an,tot,nf,[len(f) for f in files])
json.dump(spine,open('src/spine.json','w'),indent=1); json.dump(toc,open('src/toc.json','w'),indent=1,ensure_ascii=False)
open('src/lang','w').write('it-IT'); shutil.copy('/home/user/W/tools/core.css','src/css/core.css')
css=open('/home/user/W/b/fr243/src/css/local.css').read()+'p.bb-center{text-align:center;text-indent:0;margin:1.2em 0;letter-spacing:.05em}\n'
open('src/css/local.css','w').write(css)
