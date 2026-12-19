import re,json,html
def ap(s): return s.replace("'",'’')
def mvlead(x):
    m=re.match(r'^((?:@@N\d+@@\s*)+)(\S+)(.*)$',x,re.S)
    if m: return m.group(2)+m.group(1).strip()+m.group(3)
    return x
def fixsub(t):
    for a,b in [('saint-denis','Saint-Denis'),('france','France'),('dagobert','Dagobert'),('louis le débonnaire','Louis le Débonnaire'),('jusqu’a ','jusqu’à '),('chroniques de','Chroniques de'),('philippe','Philippe'),('louis','Louis'),('charles','Charles'),('jean','Jean'),('ier','Ier')]: t=t.replace(a,b)
    return t
def emit(files,livres,NOTES,DTITLE='Dissertation sur les Chroniques de Saint-Denis'):
    miss=set()
    def _dm(m):
        if m.group(1) in NOTES: return m.group(0)
        miss.add(m.group(1)); return ''
    for f in files: f['b']=[re.sub(r'@@N(\d+)@@',_dm,x) for x in f['b']]
    if miss: print('dropped markers without note',sorted(miss,key=int))
    # fix leading markers on first paragraph of each file
    for f in files:
        for i,x in enumerate(f['b']):
            if x.startswith('<p>'):
                f['b'][i]='<p>'+mvlead(x[3:]); 
                if i>3: break
        for i,x in enumerate(f['b']):
            if x.startswith('<p>@@N'): f['b'][i]='<p>'+mvlead(x[3:])
    HD='''<?xml version="1.0" encoding="utf-8"?>
    <html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" lang="fr-FR" xml:lang="fr-FR">
    <head><title>{t}</title></head>
    <body epub:type="{bt}">
    <section id="{id}" epub:type="{et}" role="{ro}">
    '''
    E='\n</section>\n</body>\n</html>\n'
    spine=[];toc=[];ci=0;li=0
    starts={l['i']:l for l in livres}
    partnode=None
    for idx,f in enumerate(files):
        if idx in starts:
            li+=1; l=starts[idx]; l['t']=ap(l['t']); fn='livre-%d.xhtml'%li
            open('src/text/'+fn,'w').write('<?xml version="1.0" encoding="utf-8"?>\n<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" lang="fr-FR" xml:lang="fr-FR">\n<head><title>%s</title></head>\n<body epub:type="bodymatter">\n<section id="livre-%d" epub:type="part" role="doc-part">\n<h2>%s</h2>\n</section>\n</body>\n</html>\n'%(l['t'],li,l['t']))
            spine.append(fn); partnode={'t':l['t'],'h':'text/'+fn,'c':[]}; toc.append(partnode)
        if f['k']=='pre':
            fn='dissertation.xhtml'; t='Dissertation'
            hd='<h2>Dissertation</h2>\n<p class="bb-subtitle">%s</p>'%html.escape(fixsub(ap(f['sub'] or '')).rstrip('.'),False)
            open('src/text/'+fn,'w').write(HD.format(t=t,id=fn[:-6],bt='frontmatter',et='preface',ro='doc-preface')+hd+'\n'+'\n'.join(f['b'])+E)
            spine.append(fn); toc.append({'t':DTITLE,'h':'text/'+fn,'c':[]}); continue
        if f['k']=='pro':
            fn='prologue.xhtml'
            open('src/text/'+fn,'w').write(HD.format(t='Prologue',id=fn[:-6],bt='bodymatter',et='prologue',ro='doc-prologue')+'<h2>Prologue</h2>\n'+'\n'.join(f['b'])+E)
            spine.append(fn); toc.append({'t':'Prologue','h':'text/'+fn,'c':[]}); continue
        ci+=1; fn='chron-%03d.xhtml'%ci; tt=f['t'] or ''
        hd='<hgroup>\n<p class="bb-chapter-num">%s</p>\n<h2>%s</h2>\n</hgroup>'%(f['r'],tt) if f['r'] else '<h2>%s</h2>'%tt
        if f['y']: hd+='\n<p class="bb-dateline">%s</p>'%re.sub(r'^Annee',r'Année',f['y'][0]+f['y'][1:].lower())
        plain=re.sub('<[^>]+>','',tt)
        open('src/text/'+fn,'w').write(HD.format(t=html.escape(('%s. %s'%(f['r'],plain)) if f['r'] else plain,False).replace('&amp;amp;','&amp;'),id=fn[:-6],bt='bodymatter',et='chapter',ro='doc-chapter')+hd+'\n'+'\n'.join(f['b'])+E)
        spine.append(fn); node={'t':('%s. %s'%(f['r'],plain)) if f['r'] else plain,'h':'text/'+fn,'c':[]}
        (partnode['c'] if partnode else toc).append(node)
    json.dump(spine,open('src/spine.json','w')); json.dump(toc,open('src/toc.json','w'),ensure_ascii=False)
    json.dump(NOTES,open('notes.json','w'),ensure_ascii=False,indent=1)
    print(len(files),'files',len(livres),'livres',len(NOTES),'notes',[f['r'] for f in files if f['k']=='ch' and not f['t']][:10])
