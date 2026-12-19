import re,json,os,shutil,glob,html as H
from lxml import etree
exec(open('../../tools/hdr.py').read()); HDR=HDR.replace('en-GB','it-IT')
R=[]
for f in sorted(glob.glob('tr/c*.txt')):
    for l in open(f):
        if l.strip():
            i,k,t=l.rstrip('\n').split('\t',2); m=re.match(r'(\d+)([a-z]?)$',i); R.append(((int(m.group(1)),m.group(2)),k,t.strip()))
R.sort()
NT={t.split('|',1)[0]:t.split('|',1)[1] for _,k,t in R if k=='N'}
notes={}; nk=[0]
def fmt(t):
    x=H.escape(t,quote=False)
    for a in ('i','/i','br/'): x=x.replace(f'&lt;{a}&gt;',f'<{a}>')
    x=x.replace("'",'’')
    def nr(m):
        nk[0]+=1; notes[str(nk[0])]=fmt(NT[m.group(1)]); return f'@@N{nk[0]}@@'
    return re.sub(r'@N(\d+)',nr,x)
blocks=[]; cur=None
for _,k,t in R:
    if k=='N': continue
    if k=='CH':
        r,ti=t.split('|',1); cur={'r':r,'t':ti,'b':[]}; blocks.append(cur); continue
    if k=='F':
        fn,alt=t.split('|',1); cur['b'].append(f'<figure class="bb-orig"><img src="../images/{fn}" alt="{H.escape(alt.replace(chr(39),"’"))}"/></figure>'); continue
    if k=='C': cur['b'].append('<p class="bb-inscription">'+fmt(t)+'</p>'); continue
    if k=='V': cur['b'].append('<p class="bb-verse">'+fmt(t)+'</p>'); continue
    if k=='D': cur['b'].append('<p class="bb-dateline">'+fmt(t)+'</p>'); continue
    if k=='S': cur['b'].append('<p class="bb-signature">'+fmt(t)+'</p>'); continue
    cur['b'].append('<p>'+fmt(t)+'</p>')
assert nk[0]==len(NT),(nk[0],len(NT))
shutil.rmtree('src',ignore_errors=True); os.makedirs('src/text'); os.makedirs('src/css')
shutil.copytree('../fr161/src/images','src/images')
spine=[];toc=[]
for cn,c in enumerate(blocks,1):
    ff=f'chapter-{cn:02d}.xhtml'; tt=f"{c['r']}. {fmt(c['t'])}"
    b=(f'<section id="chapter-{cn:02d}" epub:type="chapter" role="doc-chapter">\n<hgroup>\n<h2 epub:type="ordinal z3998:roman">{c["r"]}</h2>\n'
       f'<p epub:type="title">{fmt(c["t"])}</p>\n</hgroup>\n'+'\n'.join(c['b'])+'\n</section>')
    x=HDR.format(t=re.sub('<[^>]+>','',tt),b=b); etree.fromstring(re.sub(r'@@N\d+@@','',x).encode()); open('src/text/'+ff,'w').write(x); spine.append(ff)
    toc.append({'t':re.sub('<[^>]+>','',tt),'h':'text/'+ff,'c':[]})
json.dump(spine,open('src/spine.json','w'),indent=1); json.dump(toc,open('src/toc.json','w'),indent=1,ensure_ascii=False)
open('src/lang','w').write('it-IT'); shutil.copy('../../tools/core.css','src/css/core.css')
open('src/css/local.css','w').write('''p.bb-inscription{text-indent:0;text-align:center;font-style:italic;margin:1em 2em}
p.bb-dateline{text-align:right;text-indent:0;font-style:italic;margin-top:1em}
p.bb-signature{text-align:right;text-indent:0;margin-right:10%}
p.bb-verse{text-indent:0;margin:1em 0 1em 2.5em;text-align:left;font-style:italic}
figure.bb-orig{margin:1em auto;text-align:center;page-break-inside:avoid}
figure.bb-orig img{max-width:100%;height:auto}
''')
json.dump(notes,open('notes.json','w'),ensure_ascii=False,indent=1)
print(len(spine),len(notes),sum(len(' '.join(c['b']).split()) for c in blocks))
