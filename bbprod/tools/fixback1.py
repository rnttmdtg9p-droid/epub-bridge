import re,glob,os
# repair endnote backlinks to point at the file that really holds id="noteref-N"
loc={}
for f in glob.glob('src/text/*.xhtml'):
    if f.endswith('endnotes.xhtml'): continue
    for m in re.finditer(r'id="(noteref-[^"]+)"',open(f,encoding='utf-8').read()): loc[m.group(1)]=os.path.basename(f)
E='src/text/endnotes.xhtml'; s=open(E,encoding='utf-8').read(); n=0
def r(m):
    global n
    f,i=m.group(1),m.group(2)
    if i in loc and loc[i]!=f: n+=1; return f'href="{loc[i]}#{i}"'
    return m.group(0)
s=re.sub(r'href="([^"#]+\.xhtml)#(noteref-[^"]+)"',r,s); open(E,'w',encoding='utf-8').write(s); print('fixed',n)
