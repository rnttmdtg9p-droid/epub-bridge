#!/usr/bin/env python3
"""patch_epub.py IN OUT : fix glued words after italics and Latin/Cyrillic lookalike letters; no other change."""
import re,sys,zipfile,shutil
import pymorphy3
M=pymorphy3.MorphAnalyzer()
def okglue(it,nxt):
    w=re.match(r'[А-Яа-яЁё]+',nxt)
    last=re.findall(r'[А-Яа-яЁё]+',it)
    if w and last and M.word_is_known((last[-1]+w.group(0)).lower()) and len(last[-1])<=4: return False
    return bool(w) and len(w.group(0))>=2 and M.word_is_known(w.group(0).lower()) and (not last or M.word_is_known(last[-1].lower()) or len(last[-1])>=5)

L2C={'a':'а','c':'с','e':'е','o':'о','p':'р','x':'х','y':'у','B':'В','H':'Н','K':'К','M':'М','T':'Т','A':'А','C':'С','E':'Е','O':'О','P':'Р','X':'Х','Y':'У','i':'і','I':'І'}
C2L={v:k for k,v in L2C.items() if k not in 'iI'}
def fixtok(w,st):
    cy=len(re.findall('[А-Яа-яЁё]',w)); la=len(re.findall('[A-Za-z]',w))
    if not cy or not la: return w
    if cy>=la and all((not ch.isascii()) or ch in L2C for ch in w if ch.isalpha()):
        st['c']+=1; return ''.join(L2C.get(ch,ch) for ch in w)
    if la>cy and all(ch.isascii() or ch in C2L for ch in w if ch.isalpha()):
        st['l']+=1; return ''.join(C2L.get(ch,ch) for ch in w)
    return w
def fixx(x,st):
    def G(m):
        if okglue(m.group(1),x[m.end()-1:m.end()+25]): st['g']+=1; return m.group(1)+' '+m.group(2)
        return m.group(0)
    x=re.sub(r'((?<![А-Яа-яЁёA-Za-z0-9\-])<i>[^<]{2,300}</i>)([А-Яа-яЁё])',G,x)
    x=re.sub(r'([.,;:!?»…)])(<i>)(?=[А-Яа-яЁё])',lambda m:(st.__setitem__('g',st['g']+1) or m.group(1)+' '+m.group(2)),x)
    parts=re.split(r'(<[^>]+>)',x)
    for i in range(0,len(parts),2): parts[i]=re.sub(r'[A-Za-zА-Яа-яЁё]+',lambda m:fixtok(m.group(0),st),parts[i])
    return ''.join(parts)
if __name__=='__main__':
    src,dst=sys.argv[1:3]; zi=zipfile.ZipFile(src); st={'c':0,'l':0,'g':0}
    zo=zipfile.ZipFile(dst,'w')
    for it in zi.infolist():
        d=zi.read(it.filename)
        if re.search(r'text/.*\.xhtml$',it.filename) and not re.search(r'bb-(credits|edition|author|more|contents|colophon|afterword|title|cover)',it.filename):
            d=fixx(d.decode('utf8'),st).encode('utf8')
        zo.writestr(it,d,compress_type=zipfile.ZIP_STORED if it.filename=='mimetype' else zipfile.ZIP_DEFLATED)
    zo.close(); print(src.split('/')[-1][:40],st)
