# splitcont.py FILE.xhtml WORDS [BOUNDARY_REGEX [FORCE_REGEX]]  (inside b/frNNN) - split a long chapter file into continuation files
import sys,re,json
fn,W=sys.argv[1],int(sys.argv[2]); rx=sys.argv[3] if len(sys.argv)>3 else r'<p class="bb-dateline">|<hr class="bb-break"/>'
force=sys.argv[4] if len(sys.argv)>4 else None
s=open('src/text/'+fn).read()
head,rest=s.split('<section',1); sec_open,body=rest.split('>',1); body,tail=body.rsplit('</section>',1)
lines=body.split('\n'); chunks=[[]]; n=0
for l in lines:
    if (re.match(rx,l) and n>W) or (force and re.match(force,l) and n>0): chunks.append([]); n=0
    chunks[-1].append(l); n+=len(re.sub('<[^>]+>','',l).split())
chunks=[c for c in chunks if ''.join(c).strip()]
base=fn[:-6]; sid=re.search(r'id="([^"]+)"',sec_open).group(1)
out=[fn]
open('src/text/'+fn,'w').write(head+'<section'+sec_open+'>'+'\n'.join(chunks[0])+'\n</section>'+tail)
for j,c in enumerate(chunks[1:],2):
    f2=f'{base}-{j:02d}.xhtml'; out.append(f2)
    open('src/text/'+f2,'w').write(head+f'<section id="{sid}-{j}" class="bb-cont-sec">\n'+'\n'.join(c).strip('\n')+'\n</section>'+tail)
sp=json.load(open('src/spine.json')); i=sp.index(fn); sp[i:i+1]=out; json.dump(sp,open('src/spine.json','w'),indent=1)
print(len(chunks),[len(re.sub('<[^>]+>','',''.join(c)).split()) for c in chunks])
