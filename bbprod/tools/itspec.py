# itspec.py TITLE AUTHOR BG TFONT TSIZE TCOLOR AFONT ACOLOR [TWEIGHT=400] [AWEIGHT=500] [AITALIC=1] -> cover/spec.json  (fonts: Google family names; TWEIGHT may be 700 etc.)
import json,sys,os
t,a,bg,tf,ts,tc,af,ac=sys.argv[1:9]
tw=sys.argv[9] if len(sys.argv)>9 else '400'; aw=sys.argv[10] if len(sys.argv)>10 else '500'; ai=(sys.argv[11] if len(sys.argv)>11 else '1')=='1'
s=json.load(open('/home/user/W/b/fr088/cover/spec.json'))
s['bg']=bg
s['fonts']=[tf+(':wght@%s'%tw if tw!='400' else ''), af+(':ital,wght@1,%s'%aw if ai else ':wght@%s'%aw)]
s['title']=t
s['title_css'].update({'font-family':"'%s'"%tf,'font-size':ts+'px','color':tc,'font-weight':tw})
s['author']=a
s['author_css'].update({'font-family':"'%s'"%af,'color':ac,'font-weight':aw,'font-size':'110px','font-style':'italic' if ai else 'normal'})
s['logo']['color']=tc
s['pub']['css'].update({'color':ac,'font-family':"'%s'"%af,'font-weight':aw})
os.makedirs('cover',exist_ok=True); json.dump(s,open('cover/spec.json','w'),ensure_ascii=False,indent=1)
