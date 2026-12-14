# pgnotes_it.py : in b/itNNN: PG html footnotes (div.footnote + a.fnanchor refs) -> @@N<id>@@ markers in dl/pg.html + notes.json ; empty div.footnotes (with h3 NOTE:/NOTE) removed
import re,json
h=open('dl/pg.html',encoding='utf-8').read(); notes={}
def grab(m):
    b=m.group(0); i=re.search(r'<a id="(Footnote_[^"]+)"',b)
    if not i: return b
    body=re.sub(r'<a id="Footnote[^"]*"></a>','',b); body=re.sub(r'<a [^>]*href="#FNanchor[^>]*>.*?</a>','',body,flags=re.S)
    body=re.sub(r'^<div class="footnote">|</div>$','',body.strip()).strip(); notes[i.group(1)]=body; return ''
h=re.sub(r'<div class="footnote">.*?</div>',grab,h,flags=re.S)
h=re.sub(r'<div class="footnotes">\s*(?:<h\d[^>]*>[^<]*</h\d>)?\s*</div>','',h)
h,n=re.subn(r'(?:<a id="FNanchor[^"]*"></a>)?<a [^>]*href="#(Footnote_[^"]+)"[^>]*>(?:<span class="label">)?\[[^\]]*\](?:</span>)?</a>',lambda m:'@@N'+m.group(1)+'@@',h)
print(len(notes),'notes',n,'refs',len(re.findall('@@N',h)))
open('dl/pg.html','w',encoding='utf-8').write(h); json.dump(notes,open('notes.json','w'),ensure_ascii=False,indent=1)
