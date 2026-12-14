import re,glob,sys,os
d=sys.argv[1] if len(sys.argv)>1 else 'src'
loc={}
for f in glob.glob(d+'/text/*.xhtml'):
    for i in re.findall(r'id="(noteref-[^"]+)"',open(f).read()): loc[i]=os.path.basename(f)
e=d+'/text/endnotes.xhtml'; s=open(e).read()
s2=re.sub(r'href="[^"#]*#(noteref-[^"]+)"',lambda m:'href="%s#%s"'%(loc[m.group(1)],m.group(1)),s)
open(e,'w').write(s2); print('fixed',sum(1 for a,b in zip(s.split('href'),s2.split('href')) if a!=b))
