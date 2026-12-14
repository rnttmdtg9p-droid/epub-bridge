# pgnotes_es.py IN.html OUT.html notes.json : PG footnotes (a#FNanchor_X + a.fnanchor -> div.footnote) -> @@NFootnote_X@@ markers
import sys,re,json
h=open(sys.argv[1],encoding='utf-8').read(); notes={}
pos=[m.start() for m in re.finditer(r'<div class="footnote">',h)]
for k,p in enumerate(pos):
    depth=0; end=p
    for m in re.finditer(r'<div\b|</div>',h[p:]):
        depth+= 1 if m.group(0).startswith('<div') else -1
        if depth==0: end=p+m.end(); break
    chunk=h[p:end]
    i=re.search(r'id="Footnote_([\w]+)"',chunk).group(1)
    body=re.sub(r'^<div class="footnote"><p><a id="Footnote_[\w]+"></a>\s*<a href="#FNanchor_[\w]+" class="pginternal">(?:<span class="label">)?\[\w+\](?:</span>)?</a>','<p>',chunk.strip())
    body=re.sub(r'(</div>\s*)+$','',body)
    body=re.sub(r'<br\s*/?>','</p><p>',body); body=re.sub(r'</?(div|span)[^>]*>','',body)
    notes['Footnote_'+i]=body.strip()
spans=[]
for k,p in enumerate(pos):
    # end of this footnote div: match nested divs
    depth=0; j=p
    for m in re.finditer(r'<div\b|</div>',h[p:]):
        depth+= 1 if m.group(0).startswith('<div') else -1
        if depth==0: j=p+m.end(); break
    spans.append((p,j))
for p,j in reversed(spans): h=h[:p]+h[j:]
h,n=re.subn(r'<a id="FNanchor_([\w]+)"></a>\s*<a class="fnanchor pginternal" href="#Footnote_[\w]+">\[\w+\]</a>',lambda m:f'@@NFootnote_{m.group(1)}@@',h)
print(len(notes),'notes',n,'refs'); open(sys.argv[2],'w').write(h); json.dump(notes,open(sys.argv[3],'w'),ensure_ascii=False,indent=0)
