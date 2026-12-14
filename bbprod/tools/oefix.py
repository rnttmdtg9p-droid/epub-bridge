import re,glob,sys
pairs=[(r'\bcoeur','cœur'),(r'\bCoeur','Cœur'),(r'oeil','œil'),(r'Oeil','Œil'),(r'soeur','sœur'),(r'Soeur','Sœur'),(r'manoeuv','manœuv'),(r'oeuvr','œuvr'),(r'Oeuvr','Œuvr'),(r'\b(b|B)oeuf','\\1œuf'),(r'\boeuf','œuf'),(r'\bvoeu','vœu'),(r'noeud','nœud'),(r'moeurs','mœurs'),(r'choeur','chœur'),(r'\bmoelle','moelle')]
for f in glob.glob('src/text/*.xhtml')+['src/toc.json']:
    s=open(f,encoding='utf-8').read()
    for a,b in pairs: s=re.sub(a,b,s)
    open(f,'w',encoding='utf-8').write(s)
