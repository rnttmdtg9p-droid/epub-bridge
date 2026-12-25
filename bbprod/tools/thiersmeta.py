import json,sys,re,shutil
N=int(sys.argv[1]); PG=sys.argv[2]; YEAR=sys.argv[3] if len(sys.argv)>3 else ''
ORD=['','premier','deuxième','troisième','quatrième','cinquième','sixième','septième','huitième','neuvième','dixième','onzième','douzième','treizième','quatorzième','quinzième','seizième','dix-septième','dix-huitième','dix-neuvième','vingtième']
toc=json.load(open('src/toc.json'))
L=[t['t'] for t in toc if t['t'].startswith('Livre')]
SP=[re.split(r'\s:\s',t,maxsplit=1) for t in L]; nums=[a.replace('Livre ','').strip() for a,b in SP]; tit=[b for a,b in SP]
U=['','un','deux','trois','quatre','cinq','six','sept','huit','neuf','dix','onze','douze','treize','quatorze','quinze','seize','dix-sept','dix-huit','dix-neuf']
T={20:'vingt',30:'trente',40:'quarante',50:'cinquante',60:'soixante'}
def card(n):
    if n<20: return U[n]
    t,u=n//10*10,n%10
    if t==70 or t==60 and n>=60 and n<80 and n%20>=10: pass
    if n>=60: base,r=60,n-60; return 'soixante'+('' if r==0 else (' et ' if r in(1,11) else '-')+U[r])
    return T[t]+('' if u==0 else (' et ' if u==1 else '-')+U[u])
def ordw(n):
    if n==1: return 'premier'
    c=card(n)
    if c.endswith('cinq'): c+='u'
    elif c.endswith('neuf'): c=c[:-1]+'v'
    elif c.endswith('e'): c=c[:-1]
    return c+'ième'
O={ordw(n):n for n in range(1,70)}; O['second']=2
def rom(n):
    r='';
    for v,l in [(50,'L'),(40,'XL'),(10,'X'),(9,'IX'),(5,'V'),(4,'IV'),(1,'I')]:
        while n>=v: r+=l; n-=v
    return r
first,last=rom(O[nums[0]]),rom(O[nums[-1].replace(' et dernier','')])
sub='Tome %s · %s' % (ORD[N], tit[0] if len(tit)==1 else '%s — %s'%(tit[0],tit[-1]))
figs=__import__('glob').glob('src/images/thiers-*.jpg')
m={"author":"Adolphe Thiers","file_as":"Thiers, Adolphe","title":"Histoire du Consulat et de l’Empire",
 "subtitle":'Tome %s : livres %s à %s'%(ORD[N],first,last) if len(L)>1 else 'Tome %s : livre %s'%(ORD[N],first),
 "territory":None,
 "source":"Histoire du Consulat et de l’Empire, faisant suite à l’Histoire de la Révolution française, par M. A. Thiers, tome %s, Paris, Paulin%s (transcription du Projet Gutenberg, eBook n° %s)"%(ORD[N],(', '+YEAR) if YEAR else '',PG),
 "subjects":["Histoire","France","Consulat","Premier Empire","Napoléon"],
 "credits":"Texte de l’édition originale publiée chez Paulin, d’après la transcription du Projet Gutenberg."}
if len(figs)>0:
    m['illus_credit']='<p><strong>Illustrations.</strong> Gravures sur acier de l’édition originale (Paulin), domaine public. <strong>Couverture.</strong> Créée pour cette édition par Boundary Bay Publishing.</p>'
json.dump(m,open('meta.json','w'),ensure_ascii=False,indent=1)
open('cover_sub.txt','w').write(sub)
lst=' ; '.join('livre %s, « %s »'%(a,b) for a,b in zip(nums,tit))
open('desc.html','w').write('<p>Monument de l’historiographie du XIXe siècle, l’<i>Histoire du Consulat et de l’Empire</i> d’Adolphe Thiers raconte en vingt tomes l’aventure de Napoléon Bonaparte, du lendemain du 18 brumaire à Sainte-Hélène, avec une clarté de narrateur et une précision d’administrateur qui lui valurent un immense succès.</p><p>Ce tome %s réunit : %s.</p>'%(ORD[N],lst))
il=' Les illustrations sont les gravures sur acier de l’édition originale.' if len(figs)>0 else ''
open('ed.html','w').write('<p>Adolphe Thiers publia l’<i>Histoire du Consulat et de l’Empire</i> chez Paulin de 1845 à 1862, en vingt volumes, comme suite à son <i>Histoire de la Révolution française</i>. Cette édition suit la division originale en tomes et en livres ; chaque livre s’ouvre sur le sommaire de l’auteur, et les manchettes de l’original, qui résument le récit en marge, sont reproduites en petits caractères. Le texte est celui de l’édition originale, d’après la transcription du Projet Gutenberg.%s</p><p>Note au lecteur : Thiers écrit en homme d’État de la monarchie de Juillet et en admirateur, souvent critique, de Napoléon ; ses jugements sur la guerre, les peuples étrangers, les colonies et l’esclavage sont ceux de son temps et sont présentés tels quels.</p><p>Couverture, conception et textes éditoriaux © 2026 Boundary Bay Publishing.</p>'%il)
shutil.copy('/home/user/W/b/fr132-1/portrait.jpg','portrait.jpg') if N!=1 else None
for f in ['portrait.json','auth.html']:
    if N!=1: shutil.copy('/home/user/W/b/fr132-1/'+f,f)
print(m['subtitle'],'|',sub)
