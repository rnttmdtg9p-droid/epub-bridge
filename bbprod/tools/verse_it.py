# verse_it.py MODE : dl/pg.html (ws-export verse, §V§ paragraphs with <br/> lines) -> cleaned stanzas. MODE oct (ottava rima with stanza numerals) | free (chunk by sentences) | keep (just strip line numbers)
import re,sys
mode=sys.argv[1] if len(sys.argv)>1 else 'keep'
t=open('dl/pg.html',encoding='utf-8').read()
def clean_line(l):
    l=l.strip()
    l=re.sub(r'^\d+(?=\D)','',l); l=re.sub(r'(?<=[^\d\s])\d+$','',l)
    return l.strip()
def lines_of(inner):
    out=[]
    for l in inner.split('<br/>'):
        parts=re.split(r'(?<=[^\d\s])\d{1,4}(?=[A-ZÀ-Ý‘’“«"])',l)
        for p in parts:
            c=clean_line(p)
            if c and not re.fullmatch(r'C\.[IVXL]+\.',c): out.append(c)
    return out
def roman(l): return re.fullmatch(r'[IVXLC]+\.',re.sub(r'<[^>]+>','',l).strip()) is not None
secs=re.split(r'(?=<h3>)',t); out=[secs[0]]
for s in secs[1:]:
    head=re.match(r'<h3>.*?</h3>\n?',s).group(0); rest=s[len(head):]
    items=re.split(r'(?<=</p>)\n',rest)
    res=[head.rstrip('\n')]; buf=[]
    def flush():
        global buf
        if not buf: return
        if mode=='oct':
            st=[];cur=None
            for l in buf:
                if roman(l): cur=[]; st.append(cur); continue
                if cur is None: cur=[]; st.append(cur)
                cur.append(l)
            for x in st:
                if len(x)>=16 and len(x)%8==0:
                    for i in range(0,len(x),8): res.append('<p>§V§'+'<br/>'.join(x[i:i+8])+'</p>')
                else:
                    res.append('<p>§V§'+'<br/>'.join(x[:8] if len(x)>8 else x)+'</p>')
        elif mode=='free':
            cur=[]
            for l in buf:
                cur.append(l)
                pl=re.sub(r'<[^>]+>','',l)
                if (len(cur)>=8 and re.search(r'[.!?:»]$',pl)) or len(cur)>=22:
                    res.append('<p>§V§'+'<br/>'.join(cur)+'</p>'); cur=[]
            if cur: res.append('<p>§V§'+'<br/>'.join(cur)+'</p>')
        else:
            res.append('<p>§V§'+'<br/>'.join(buf)+'</p>')
        buf=[]
    for it in items:
        m=re.match(r'<p>§V§(.*)</p>$',it.strip(),re.S)
        if m: buf+=lines_of(m.group(1))
        else:
            if it.strip(): flush(); res.append(it)
    flush()
    out.append('\n'.join(res)+'\n')
open('dl/pg.html','w',encoding='utf-8').write(''.join(out))
