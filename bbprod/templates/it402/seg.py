import re,json,html,os
t=open('dl/en.html',encoding='utf-8').read()
t=t[t.find('<a id="part01"'):]
t=t[:t.find('*** END OF')] if '*** END OF' in t else t
t='<h2>'+t
items=[];nn=[0]
def clean(x):
    x=re.sub(r'<i>','\x01',x); x=re.sub(r'</i>','\x02',x)
    x=html.unescape(re.sub('<[^>]+>','',x)); x=re.sub(r'\s+',' ',x).strip()
    return x.replace('\x01','<i>').replace('\x02','</i>')
first_after_ch=False
for m in re.finditer(r'<(p|h2)([^>]*)>(.*?)</\1>',t,re.S):
    tag,cl,x=m.group(1),m.group(2),m.group(3)
    if tag=='h2':
        x=clean(x)
        mm=re.match(r'VOLUME (\d)',x)
        if mm: items.append([len(items),'VOL',mm.group(1)]); continue
        mm=re.match(r'CHAPTER ([IVXL]+)',x); items.append([len(items),'CH',mm.group(1)]); first_after_ch=True; continue
    if 'footnote' in cl:
        x=clean(x)
        if 'repetition seems' in x: continue
        x=re.sub(r'^\(\*Note:\s*','',x); x=re.sub(r'\)$','',x)
        nn[0]+=1
        # attach marker to the previous item: replace last '*'
        for j in range(len(items)-1,-1,-1):
            if '*' in items[j][2]:
                s=items[j][2]; k=s.rfind('*'); items[j][2]=s[:k]+f'@N{nn[0]}'+s[k+1:]; break
        items.append([len(items),'N',f'{nn[0]}|{x}']); continue
    if 'poem' in cl or 'letter' in cl:
        ls=[clean(l) for l in re.split(r'<br\s*/?>',x)]
        ls=[l for l in ls if l]
        if 'letter' in cl: items.append([len(items),'L','|'.join(ls)]); continue
        typ='E' if first_after_ch else 'V'
        if typ=='E' and ls and re.match(r"^[A-Z][A-Z .’'\-]+$",ls[-1]) and len(ls)>1:
            items.append([len(items),'E','|'.join(ls[:-1])]); items.append([len(items),'A',ls[-1]])
        else: items.append([len(items),typ,'|'.join(ls)])
        continue
    x=clean(x)
    if not x: continue
    first_after_ch=False
    if 'center' in cl: items.append([len(items),'C',x]); continue
    items.append([len(items),'PN' if 'noindent' in cl else 'P',x])
json.dump(items,open('items.json','w'),ensure_ascii=False)
os.makedirs('en',exist_ok=True)
ch=[];cur=[];w=0
for it in items:
    cur.append(it); w+=len(it[2].split())
    if w>2500 and it[1] in('P','PN'): ch.append(cur);cur=[];w=0
if cur: ch.append(cur)
for n,c in enumerate(ch): open(f'en/c{n:03d}.txt','w').write('\n'.join(f'{a}\t{b}\t{c_}' for a,b,c_ in c)+'\n')
from collections import Counter
print(len(items),len(ch),sum(len(i[2].split()) for i in items),Counter(i[1] for i in items))
