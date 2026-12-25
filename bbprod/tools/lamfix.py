import json,re,glob,html
FX=[(r'\s*\[\d+\]',''),(r'\biie\b','IIe'),(r'gœthe','Gœthe'),(r'Hugo, : Souvenir','Hugo : souvenir'),(r'Hugo,\s*$','Hugo'),
 (r'dans Le désert','dans le désert'),(r'chef — D’œuvre','chef-d’œuvre'),(r'M\. De\b','M. de'),(r'\((première|deuxième|troisième|quatrième|cinquième) partie\.\)',r'(\1 partie)'),
 (r'et Le vrai',r'et le vrai'),(r'ou Le danger','ou le danger'),(r'Sur Le caractère','Sur le caractère'),(r'Erckmann Chatrian','Erckmann-Chatrian'),
 (r'^I\. — ',''),(r'(?<=: )I\. — ',''),(r'cours familier','Cours familier'),(r'\bpartie\.\)',r'partie)'),(r'\s*\.\s*$',''),(r'ou les pèlerines','ou les Pèlerines'),
 (r'Fior d’Aliza chapitre premier','Fior d’Aliza'),(r'Littérature russe Ivan','Littérature russe. Ivan'),(r'cosmopolite les voyageurs','cosmopolite. Les voyageurs'),
 (r'jeunesse la marquise','jeunesse. La marquise'),(r'Staël suite','Staël (suite)'),(r'la peinture Léopold','la peinture. Léopold'),(r'Ossian fils','Ossian, fils')]
def fx(t):
    for a,b in FX: t=re.sub(a,b,t)
    return t.strip()
toc=json.load(open('src/toc.json'))
for e in toc: e['t']=fx(e['t'])
json.dump(toc,open('src/toc.json','w'),ensure_ascii=False,indent=1)
for f in glob.glob('src/text/*.xhtml'):
    s=open(f).read()
    s=re.sub(r'(<title>)(.*?)(</title>)',lambda m:m.group(1)+fx(m.group(2))+m.group(3),s)
    s=re.sub(r'(<p epub:type="title">)(.*?)(</p>)',lambda m:m.group(1)+fx(m.group(2))+m.group(3),s)
    s=re.sub(r'(<h2>)(.*?)(</h2>)',lambda m:m.group(1)+fx(m.group(2))+m.group(3),s)
    # unclassed verse paragraphs
    s=re.sub(r'<p>((?:(?!</p>).)*?<br/>(?:(?!</p>).)*?<br/>(?:(?!</p>).)*?<br/>(?:(?!</p>).)*)</p>',lambda m:'<p class="bb-verse">'+re.sub(r'<br/>\s+','<br/>',m.group(1))+'</p>',s)
    open(f,'w').write(s)
