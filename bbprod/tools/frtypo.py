# French typography on text nodes of src/text/*.xhtml: A->À, dash spacing, nbsp before ;:!? and inside «».
import re,glob
NB=' '; NBS=' '
def fix(t):
    t=re.sub(r'\bA(?=[  ])','À',t)
    t=re.sub(r'\s*—\s*',' — ',t)
    t=re.sub(r'^ — ','— ',t)
    t=re.sub(r'(\S)[   ]?([;!?])',lambda m:m.group(1)+(NB if m.group(1) not in '!?;&' else '')+m.group(2),t)
    t=re.sub(r'(\w|[»)])[   ]?:(?!//)',lambda m:m.group(1)+NBS+':',t)
    t=re.sub(r'«[   ]*','«'+NBS,t)
    t=re.sub(r'[   ]*»',NBS+'»',t)
    t=re.sub(r'\.\.\.','…',t)
    return t
for f in glob.glob('src/text/*.xhtml'):
    s=open(f,encoding='utf-8').read()
    a=s.index('<body'); head,body=s[:a],s[a:]
    parts=re.split(r'(<[^>]+>)',body)
    out=[]
    prev_tag=''
    for p in parts:
        if p.startswith('<'): out.append(p); prev_tag=p; continue
        q=fix(p)
        if prev_tag.startswith('<p') and q.startswith(' — '): q=q[1:]
        out.append(q)
    open(f,'w',encoding='utf-8').write(head+''.join(out))
