import json,re,shutil,os
figs=json.load(open('figs.json'))
shutil.copytree('images','src/images',dirs_exist_ok=True)
for f,m in figs.items():
    p='src/text/'+f; s=open(p).read(); n=[-1]
    def rep(mm):
        n[0]+=1
        add=''.join(f'\n<figure class="bb-orig"><img src="../images/{fn}" alt="Incisione di Nicola Sanesi per l’edizione illustrata del 1884"/></figure>' for fn in m.get(str(n[0]),[]))
        return mm.group(0)+add
    s=re.sub(r'<p>(.*?)</p>',rep,s); open(p,'w').write(s)
open('src/css/local.css','a').write('figure.bb-orig{margin:1em auto;text-align:center;page-break-inside:avoid}\nfigure.bb-orig img{max-width:100%;height:auto}\n')
print('placed',sum(len(v) for m in figs.values() for v in m.values()))
