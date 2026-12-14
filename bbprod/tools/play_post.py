import re,glob
n=0
for f in sorted(glob.glob('src/text/acte-*.xhtml')):
    s=open(f).read()
    lines=s.split('\n'); out=[];grp=[]
    def fl():
        global grp,n
        if len(grp)>=2:
            out.append('<p class="bb-verse">%s</p>'%'<br/>'.join(re.match(r'<p>(.*)</p>',g).group(1) for g in grp)); n+=1
        else: out.extend(grp)
        grp=[]
    for l in lines:
        m=re.match(r'^<p>(.*)</p>$',l)
        if m and len(re.sub('<[^>]+>','',m.group(1)))<62 and re.search(r'[,;:.!?]$',re.sub('<[^>]+>','',m.group(1))) and '—' not in m.group(1):
            grp.append(l)
        else:
            fl(); out.append(l)
    fl()
    open(f,'w').write('\n'.join(out))
print('verse groups',n)
