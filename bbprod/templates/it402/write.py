import re,json,os,shutil,glob,html as H
from lxml import etree
exec(open('../../tools/hdr.py').read()); HDR=HDR.replace('en-GB','it-IT')
R=[]
for f in sorted(glob.glob('tr/c*.txt')):
    for l in open(f):
        if l.strip():
            i,k,t=l.rstrip('\n').split('\t',2); R.append((int(i),k,t.strip()))
R.sort()
NT={t.split('|',1)[0]:t.split('|',1)[1] for _,k,t in R if k=='N'}
notes={}; nk=[0]
def fmt(t):
    x=H.escape(t,quote=False)
    for a in ('i','/i','br/'): x=x.replace(f'&lt;{a}&gt;',f'<{a}>')
    x=re.sub(r'\*([^*]+)\*',r'<i>\1</i>',x)
    x=x.replace("'",'’')
    def nr(m):
        nk[0]+=1; notes[str(nk[0])]=fmt(NT[m.group(1)]); return f'@@N{nk[0]}@@'
    return re.sub(r'@N(\d+)',nr,x)
def iscap(s):
    s=re.sub(r'@N\d+','',s); return bool(re.search('[A-Z]',s)) and s==s.upper() and len(s)<60
def verse(t):
    L=t.split('|'); out=[]
    if len(L)>1 and iscap(L[0]): out.append('<p class="bb-poem-title">'+fmt(L[0])+'</p>'); L=L[1:]
    att=None
    if len(L)>1 and iscap(L[-1]): att=L[-1]; L=L[:-1]
    out.append('<p class="bb-verse">'+'<br/>'.join(fmt(l) for l in L)+'</p>')
    if att: out.append('<p class="bb-attrib">'+fmt(att)+'</p>')
    return '<div class="bb-poem">'+''.join(out)+'</div>'
FG=json.load(open('figs.json'))
blocks=[]; cur=None; pend=None; epi=None
for i,k,t in R:
    if k=='N': continue
    if k=='VOL': pend=int(t); continue
    if k=='CH': cur={'r':t,'b':[],'part':pend}; pend=None; blocks.append(cur); continue
    if k=='E': epi=t.split('|'); continue
    if k=='A' or (epi and k!='A'):
        if epi is not None:
            s='<div class="bb-epigraph" epub:type="epigraph">\n<p>'+'<br/>'.join(fmt(l) for l in epi)+'</p>\n'
            if k=='A': s+='<p class="bb-signature">'+fmt(t.upper())+'</p>\n'
            cur['b'].append(s+'</div>'); epi=None
            if k=='A': continue
    if k=='V': cur['b'].append(verse(t))
    elif k=='C': cur['b'].append('<p class="bb-center">'+fmt(t)+'</p>')
    elif k=='PN': cur['b'].append('<p class="bb-noindent">'+fmt(t)+'</p>')
    elif k=='L': cur['b'].append('<blockquote class="bb-letter"><p>'+fmt(t)+'</p></blockquote>')
    else: cur['b'].append('<p>'+fmt(t)+'</p>')
    for fn in FG.get(str(i),[]): cur['b'].append(f'<figure class="bb-orig"><img src="../images/{fn}" alt="Incisione dall’edizione francese del 1798"/></figure>')
assert nk[0]==len(NT),(nk[0],len(NT))
shutil.rmtree('src',ignore_errors=True); os.makedirs('src/text'); os.makedirs('src/css'); shutil.copytree('images','src/images')
PH='<?xml version="1.0" encoding="utf-8"?>\n<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" epub:prefix="z3998: http://www.daisy.org/z3998/2012/vocab/structure/" lang="it-IT" xml:lang="it-IT">\n<head><title>{t}</title></head>\n<body epub:type="bodymatter">\n<section id="part-{n}" epub:type="part" role="doc-part">\n<h2>{t}</h2>\n</section>\n</body>\n</html>\n'
VN={1:'Volume primo',2:'Volume secondo',3:'Volume terzo',4:'Volume quarto'}
spine=[];toc=[];part=None
for cn,c in enumerate(blocks,1):
    if c['part']:
        n=c['part']; pt=VN[n]; pf=f'part-{n}.xhtml'
        open('src/text/'+pf,'w').write(PH.format(t=pt,n=n)); spine.append(pf); part={'t':pt,'h':'text/'+pf,'c':[]}; toc.append(part)
    ff=f'chapter-{cn:02d}.xhtml'; tt=f"{part['t']}, capitolo {c['r']}"
    b=(f'<section id="chapter-{cn:02d}" epub:type="chapter" role="doc-chapter">\n<h2 epub:type="ordinal z3998:roman">{c["r"]}</h2>\n'+'\n'.join(c['b'])+'\n</section>')
    x=HDR.format(t=tt,b=b); etree.fromstring(re.sub(r'@@N\d+@@','',x).encode()); open('src/text/'+ff,'w').write(x); spine.append(ff)
    part['c'].append({'t':'Capitolo '+c['r'],'h':'text/'+ff,'c':[]})
json.dump(spine,open('src/spine.json','w'),indent=1); json.dump(toc,open('src/toc.json','w'),indent=1,ensure_ascii=False)
open('src/lang','w').write('it-IT'); shutil.copy('../../tools/core.css','src/css/core.css')
open('src/css/local.css','w').write('''figure.bb-orig{margin:1em auto;text-align:center;page-break-inside:avoid}
figure.bb-orig img{max-width:100%;height:auto}
div.bb-epigraph{margin:1em 8% 1.5em 12%;font-style:italic}
div.bb-epigraph p{text-indent:0;text-align:left}
div.bb-epigraph p.bb-signature{text-align:right;font-style:normal;font-variant:small-caps;letter-spacing:.05em}
div.bb-poem{margin:1em 0}
p.bb-poem-title{text-align:center;text-indent:0;font-variant:small-caps;letter-spacing:.06em;margin:1em 0 .5em}
p.bb-verse{text-indent:0;margin:0 0 .6em 2em;text-align:left;font-style:italic}
p.bb-attrib{text-align:right;text-indent:0;font-variant:small-caps;margin-right:8%}
p.bb-center{text-align:center;text-indent:0;letter-spacing:.06em;margin:1.2em 0}
p.bb-noindent{text-indent:0}
blockquote.bb-letter{margin:1em 6%}
blockquote.bb-letter p{text-indent:0;font-style:italic}
''')
json.dump(notes,open('notes.json','w'),ensure_ascii=False,indent=1)
print(len(spine),len(notes),sum(len(' '.join(c['b']).split()) for c in blocks))
