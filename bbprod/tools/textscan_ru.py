#!/usr/bin/env python3
"""Text defect scan for Russian EPUBs (gate add-on). usage: textscan_gate.py BOOK.epub [--lang ru]
Exit 1 on FAIL. Skips non-ru. Prints FAIL/WARN lines."""
import re,sys,zipfile,html
CY='А-Яа-яЁё'
def scan(path):
    z=zipfile.ZipFile(path); F={};W={}
    def add(d,k,v):
        d.setdefault(k,[]); 
        if len(d[k])<5: d[k].append(v)
    lang=re.search(r'<dc:language[^>]*>([^<]*)',z.read([n for n in z.namelist() if n.endswith('.opf')][0]).decode('utf8'))
    if not lang or not lang.group(1).lower().startswith('ru'): return None,None
    for n in z.namelist():
        if not re.search(r'text/.*\.xhtml$',n) or re.search(r'bb-(credits|edition|author|more|contents|colophon|afterword|title|cover)',n): continue
        x=z.read(n).decode('utf8'); body=x.split('<body',1)[-1]
        # glued after italic (italic span starting at a word boundary, followed by a letter)
        for m in re.finditer(r'(?<![A-Za-zА-Яа-яЁё0-9\-])<i>[^<]{1,300}</i>[А-Яа-яЁё]',body): add(F,'GLUED_AFTER_ITALIC',m.group(0)[-30:])
        for m in re.finditer(r'[.,;:!?»…)]<i>[А-Яа-яЁё]',body): add(F,'GLUED_BEFORE_ITALIC',m.group(0))
        t=html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'<br\s*/?>',' ',re.sub(r'</?(?:span|i|em|b|a|sup|small)\b[^>]*>','',body))))
        for m in re.finditer(r'\w+',t):
            w=m.group(0)
            if re.search('['+CY+']',w) and re.search('[A-Za-z]',w) and not re.search(r'[A-Za-z]{3,}',w): add(F,'LATIN_IN_CYRILLIC_WORD',w)
        for m in re.finditer(r'&lt;[^&]{0,60}&gt;',body): add(F,'ANGLE_MARKER',html.unescape(m.group(0)))
        for m in re.finditer(r'Исправлена опечатка|Оригинал здесь|Электронная библиотека|Прим\. ред|Примечание редакт|Викитек|Wikisource|lib\.ru|\[нрзб\]|OCR\b',t): add(F,'SOURCE_NOTE',t[max(0,m.start()-20):m.end()+20])
        for m in re.finditer(r'[а-яё]{2,}- [а-яё]{2,}',t):
            if m.group(0).split('- ')[1] not in('или','и','либо','да','а','но'): add(W,'HYPHEN_SPACE',m.group(0))
        for m in re.finditer(r'[а-яё][А-ЯЁ][а-яё]{2,}',t): add(W,'JOINED_CAPS',m.group(0))
        ps=[html.unescape(re.sub(r'<[^>]+>','',p)) for p in re.findall(r'<p>(.*?)</p>',body,re.S)]
        for a,b in zip(ps,ps[1:]):
            if len(a)>40 and re.search(r'[а-яё,]$',a.strip()) and re.match(r'[а-яё]',b.strip()): add(W,'BROKEN_PARAGRAPH',a[-25:]+' ¦ '+b[:20])
    return F,W
if __name__=='__main__':
    bad=0
    for f in [a for a in sys.argv[1:] if not a.startswith('--')]:
        F,W=scan(f)
        if F is None: print('SKIP not ru',f); continue
        for k,v in F.items(): print('FAIL',k,v); bad=1
        for k,v in W.items():
            if len(v)>=3 or k=='JOINED_CAPS' and False: print('WARN',k,v)
        if not F: print('PASS',f.split('/')[-1])
    sys.exit(bad)
