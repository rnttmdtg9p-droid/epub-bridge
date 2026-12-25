import json,sys,re,shutil
N=int(sys.argv[1]); PG=sys.argv[2]; YEAR=1856+(N-1)//2
U=['','un','deux','trois','quatre','cinq','six','sept','huit','neuf','dix','onze','douze','treize','quatorze','quinze','seize','dix-sept','dix-huit','dix-neuf']
def card(n):
    if n<20: return U[n]
    t,u=n//10*10,n%10
    T={20:'vingt'}
    return T[t]+('' if u==0 else (' et ' if u==1 else '-')+U[u])
def ordw(n):
    if n==1: return 'premier'
    c=card(n)
    if c.endswith('cinq'): c+='u'
    elif c.endswith('neuf'): c=c[:-1]+'v'
    elif c.endswith('e'): c=c[:-1]
    return c+'ième'
ORD=ordw(N)
toc=json.load(open('src/toc.json'))
R=[re.match(r'Entretien ([IVXLC]+)',t['t']).group(1) for t in toc if re.match(r'Entretien [IVXLC]+',t['t'])]
subs=[]
for t in toc:
    m=re.match(r'Entretien [IVXLC]+ : (.*)',t['t'])
    s=m.group(1) if m else (t['t'] if not t['t'].startswith('Entretien') and t['t']!='Notes' else None)
    if s:
        s=re.sub(r'\s*\((?:première|deuxième|troisième|quatrième|\d+e) partie\)|\s*\(suite\)','',s).strip(' .')
        if s not in subs: subs.append(s)
rng='entretiens %s à %s'%(R[0],R[-1]) if len(R)>1 else 'entretien %s'%R[0]
m={"author":"Alphonse de Lamartine","file_as":"Lamartine, Alphonse de","title":"Cours familier de littérature",
 "subtitle":'Tome %s : %s'%(ORD,rng),"territory":None,
 "source":"Cours familier de littérature : un entretien par mois, par M. A. de Lamartine, tome %s, Paris, chez l’auteur, %d (transcription du Projet Gutenberg, eBook n° %s)"%(ORD,YEAR,PG),
 "subjects":["Littérature","Critique littéraire","Histoire de la littérature","Essais"],
 "credits":"Texte de l’édition originale publiée par l’auteur, d’après la transcription du Projet Gutenberg."}
json.dump(m,open('meta.json','w'),ensure_ascii=False,indent=1)
open('cover_sub.txt','w').write('Tome %s · %s'%(ORD,rng[0].upper()+rng[1:]))
lst=' ; '.join(subs)
open('desc.html','w').write('<p>Ruiné après 1848, Lamartine se fit pendant treize ans, de 1856 à sa mort, le professeur d’un immense auditoire : chaque mois, son <i>Cours familier de littérature</i> apportait à ses abonnés un « entretien » où le poète mêlait la critique, l’histoire, les traductions et les souvenirs personnels, de l’Inde antique à ses contemporains.</p><p>Ce tome %s, publié en %d, réunit les %s%s.</p>'%(ORD,YEAR,rng,(' : '+lst) if lst else ''))
extra={21:' Le récit <i>Fior d’Aliza</i>, qui commence dans ce tome, raconte l’amour de deux cousins toscans très jeunes et les avances d’un capitaine des sbires envers l’héroïne, adolescente ; rien n’y est explicite.',
 22:' Le récit <i>Fior d’Aliza</i>, qui s’achève dans ce tome, raconte l’amour de deux cousins toscans très jeunes et les avances d’un capitaine des sbires envers l’héroïne, adolescente ; rien n’y est explicite.'}
il=' Les illustrations ont été créées pour cette édition.'
open('ed.html','w').write('<p>Lamartine publia le <i>Cours familier de littérature</i> à compte d’auteur, par livraisons mensuelles réunies en vingt-huit volumes de 1856 à 1869. Cette édition suit la division originale en tomes et en entretiens ; les intertitres numérotés de l’original sont conservés, et les notes de l’auteur sont regroupées en fin de volume. Le texte est celui de l’édition originale, d’après la transcription du Projet Gutenberg, avec l’orthographe du temps (« poëte »).%s</p><p>Note au lecteur : Lamartine juge les littératures, les peuples, les religions et les femmes avec les idées et le vocabulaire de son siècle ; ces passages sont présentés tels quels.%s</p><p>Couverture, illustrations, conception et textes éditoriaux © 2026 Boundary Bay Publishing.</p>'%(il,extra.get(N,'')))
if N!=1:
    for f in ['portrait.jpg','portrait.json','auth.html']: shutil.copy('/home/user/W/b/fr134-1/'+f,f)
print(m['subtitle'])
