import re,glob,sys
for f in sorted(glob.glob('src/text/cap-*.xhtml')):
    t=open(f,encoding='utf-8').read()
    t2=re.sub(r'(<h2>[^<]*</h2>\n)<p>(.*?)</p>',lambda m:m.group(1)+'<p class="bb-chapter-argument">'+m.group(2)+'</p>',t,count=1,flags=re.S)
    open(f,'w',encoding='utf-8').write(t2)
