# sfmeta.py T : write meta/desc/ed/auth/portrait for San-Felice tome T (cwd = b/fr098-T)
import sys,json,shutil
T=int(sys.argv[1])
PG={1:17693,2:18401,3:18402,4:18586,5:18773,6:18826,7:58427,8:21017,9:21191}[T]
ROM=['','I','II','III','IV','V','VI','VII','VIII','IX'][T]
ed='Michel Lévy frères, 1864 (deuxième édition)' if T<=6 else 'Calmann Lévy, 1876'
json.dump({"author":"Alexandre Dumas","file_as":"Dumas, Alexandre","title":"La San-Felice","subtitle":"Tome %s"%ROM,"territory":None,
 "source":"La San-Felice, tome %s, Paris, %s (transcription du Projet Gutenberg, eBook n° %d)"%(ROM,ed,PG),
 "subjects":["Roman historique","Naples","Révolution napolitaine de 1799","Littérature française","XIXe siècle"],
 "credits":"Texte de l’édition %s, d’après la transcription du Projet Gutenberg."%ed.split(',')[0]},open('meta.json','w'),ensure_ascii=False,indent=1)
shutil.copy('/home/user/W/b/fr189/portrait.jpg','portrait.jpg'); shutil.copy('/home/user/W/b/fr189/portrait.json','portrait.json')
open('auth.html','w').write('<p>Alexandre Dumas (1802–1870) naquit à Villers-Cotterêts, fils du général Thomas Alexandre Dumas, né à Saint-Domingue. Arrivé à Paris en 1822, il triompha au théâtre avec <i>Henri III et sa cour</i> (1829) et <i>Antony</i>, puis devint le maître du roman-feuilleton avec <i>Les Trois Mousquetaires</i> et <i>Le Comte de Monte-Cristo</i> (1844).</p><p>En 1860, après avoir suivi Garibaldi dans l’expédition des Mille, il s’installa à Naples, où il dirigea les fouilles et les musées et fonda le journal <i>l’Indipendente</i>. C’est là qu’il écrivit, à partir des archives des Bourbons, <i>La San-Felice</i> (1864–1865), vaste fresque de la révolution napolitaine de 1799. Il mourut près de Dieppe en 1870 ; ses cendres reposent au Panthéon depuis 2002.</p>')
D={1:'Naples, 1798. Tandis que la reine Marie-Caroline et lady Hamilton fêtent Nelson, vainqueur d’Aboukir, la révolution gronde aux portes du royaume. Une nuit, la douce Luisa San-Felice, épouse d’un vieux savant qu’elle vénère, recueille dans son jardin un jeune officier blessé, Salvato Palmieri, envoyé du général Championnet.',
2:'Luisa veille en secret sur Salvato, qui se rétablit au palais de la reine Jeanne, tandis que la cour de Naples prépare la guerre contre la France et que le général Mack prend le commandement de l’armée napolitaine. Brigands, moines et conspirateurs entrent en scène.',
3:'Le roi Ferdinand marche sur Rome ; Championnet manœuvre ; la diplomatie et la guerre se nouent autour du château Saint-Ange. Pendant ce temps, à Naples, les amours de Luisa et de Salvato deviennent un secret de plus en plus dangereux.',
4:'La défaite de l’armée napolitaine précipite la fuite du roi et de la reine, que Nelson emmène vers la Sicile. Luisa, partagée entre le devoir et la passion, refuse de suivre son mari.',
5:'Naples livrée à elle-même : les lazzaroni se soulèvent, les patriotes s’emparent du château Saint-Elme, les Français de Championnet entrent dans la ville après trois journées de combat, et la République parthénopéenne est proclamée.',
6:'Le roi, réfugié à Palerme, prépare sa revanche ; le cardinal Ruffo débarque en Calabre et lève l’armée de la Sainte-Foi. À Naples, Luisa, qui a surpris le secret d’une conspiration royaliste, voit sa vie basculer.',
7:'Second volet du roman, publié sous le titre d’Emma Lyonna. Championnet est rappelé, la République se défend, l’armée catholique du cardinal Ruffo marche sur Naples, et la reine, à Palerme, attend l’heure de la vengeance.',
8:'Juin 1799 : les sanfédistes entrent dans Naples. Combats, massacres et capitulations se succèdent, tandis que Nelson, à l’instigation d’Emma Hamilton et de la reine, viole la parole donnée aux patriotes.',
9:'Dernier tome : le retour du roi, les tribunaux de la réaction, les exécutions des patriotes napolitains et le destin tragique de Luisa San-Felice, dont Dumas retrace la martyre d’après les documents de l’époque.'}
open('desc.html','w').write('<p>%s</p><p><i>La San-Felice</i>, l’un des derniers grands romans historiques d’Alexandre Dumas, est présentée dans cette édition en neuf tomes ; voici le tome %s.</p>'%(D[T],ROM))
note='<p>Le texte suit la transcription du Projet Gutenberg de l’édition %s. Les notes de l’auteur sont regroupées en fin de volume.'%ed
if T>=7: note+=' Les trois derniers tomes ont paru sous le titre d’<i>Emma Lyonna</i>, avec une numérotation des chapitres repartant de un ; nous avons rétabli la numérotation continue de l’édition en neuf volumes.'
note+='</p><p>Note au lecteur : roman d’une époque de guerre civile, <i>La San-Felice</i> évoque des combats, des massacres, des exécutions et des violences ; les relations des personnages historiques, telles que les rapportaient les pamphlets du temps, y sont évoquées sans aucune scène explicite.</p><p>Couverture, illustrations, conception et textes éditoriaux © 2026 Boundary Bay Publishing.</p>'
open('ed.html','w').write(note)
