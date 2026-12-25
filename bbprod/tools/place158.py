import sys,re,os,shutil
# usage: place158.py place.tsv  (lines: folio<TAB>chron-NNN<TAB>alt)  run in book dir
SRC='/mnt/project-files/french-expansion/ws/img/158/'
os.makedirs('src/images',exist_ok=True)
for ln in open(sys.argv[1],encoding='utf-8'):
    ln=ln.rstrip('\n')
    if not ln.strip(): continue
    fo,ch,alt=ln.split('\t')
    img='fouquet-%s.jpg'%fo
    if not os.path.exists('src/images/'+img):
        from PIL import Image
        im=Image.open(SRC+fo+'.jpg').convert('RGB')
        if im.width>1400: im=im.resize((1400,round(im.height*1400/im.width)),Image.LANCZOS)
        im.save('src/images/'+img,quality=85)
    fn='src/text/%s.xhtml'%ch
    s=open(fn,encoding='utf-8').read()
    if img in s: continue
    ps=[m.start() for m in re.finditer(r'<p(?: class="(?!bb-dateline|bb-subtitle)[^"]*")?>',s)]
    assert len(ps)>=2,(ch,len(ps))
    i=ps[max(1,len(ps)//2)]
    fig='<figure class="bb-orig"><img src="../images/%s" alt="%s"/></figure>\n'%(img,alt.replace('"','&quot;'))
    s=s[:i]+fig+s[i:]
    open(fn,'w',encoding='utf-8').write(s)
    print('placed',fo,ch,len(ps))
