# covfam.py DIR FAMILY "Title|Lines" "Author" TF TFSPEC AF AFSPEC [opts json]
# families: broadside (cream header band, art below), cloth (cloth ground + inset art + gold stamping),
#           lowleft (full-bleed, title bottom-left with rule), plain (full-bleed, no shade, dark text top-left)
import sys,json,subprocess,os
d,fam,title,author,tf,tfs,af,afs=sys.argv[1:9]; o=json.loads(sys.argv[9]) if len(sys.argv)>9 else {}
art=os.path.abspath(f'{d}/cover/art.png')
s={"art":art,"fonts":[tfs,afs],"title":title,"author":author,"logo":{"color":"#FCC761","x":975,"y":150,"h":50,"anchor":"center"},
   "pub":{"text":"Boundary Bay Publishing","css":{"left":"0px","width":"1950px","text-align":"center","top":"225px","font-size":"30px","letter-spacing":"8px","color":"#efd8a8","font-family":f"'{af}'"}}}
W,H=1950,2993
if fam=='broadside':
    hb=o.get('band',1050); ink=o.get('ink','#1d1712'); red=o.get('red','#9b1c1c'); paper=o.get('paper','#efe6d2')
    s['bg']=paper; s['art_css']={'top':f'{hb}px','height':f'{H-hb}px'}
    s['under_html']=f'<div style="position:absolute;left:0;top:0;width:{W}px;height:{hb}px;background:{paper}"></div><div style="position:absolute;left:110px;right:110px;top:{hb-70}px;border-top:6px solid {ink}"></div><div style="position:absolute;left:110px;right:110px;top:{hb-52}px;border-top:2px solid {ink}"></div>'
    s['logo'].update(color=o.get('logo','#a87b2c'))
    s['pub']['css'].update(color=ink)
    s['title_box']={'left':'110px','top':f"{o.get('ttop',430)}px",'width':'1730px','text-align':'center'}
    s['title_css']={'font-family':f"'{tf}'",'font-size':f"{o.get('fs',230)}px",'line-height':'1.0','color':red,'letter-spacing':o.get('ls','4px'),'text-transform':o.get('tt','none'),'font-weight':o.get('fw','400')}
    s['author_css']={'position':'absolute','left':'0','width':'1730px','top':'-115px','font-size':'64px','color':ink,'font-family':f"'{af}'",'font-style':o.get('as','italic'),'letter-spacing':'3px'}
elif fam=='cloth':
    cl=o.get('cloth','#1f3a2e'); gold=o.get('gold','#d9b464')
    s['bg']=cl; ix,iy,iw,ih=o.get('inset',[275,1150,1400,1550])
    s['art_css']={'left':f'{ix}px','top':f'{iy}px','width':f'{iw}px','height':f'{ih}px','border-radius':o.get('radius','50%'),'border':f'10px solid {gold}','box-shadow':'0 0 0 18px '+cl+', 0 0 0 24px '+gold}
    s['shade']=f'repeating-linear-gradient(45deg, rgba(255,255,255,.025) 0 3px, rgba(0,0,0,.03) 3px 6px)'
    s['under_html']=f'<div style="position:absolute;left:70px;top:70px;right:70px;bottom:70px;border:5px solid {gold}"></div><div style="position:absolute;left:95px;top:95px;right:95px;bottom:95px;border:2px solid {gold}"></div>'
    s['logo'].update(color=gold); s['pub']['css'].update(color=gold)
    s['title_box']={'left':'150px','top':f"{o.get('ttop',470)}px",'width':'1650px','text-align':'center'}
    s['title_css']={'font-family':f"'{tf}'",'font-size':f"{o.get('fs',220)}px",'line-height':'1.02','color':gold,'letter-spacing':o.get('ls','6px'),'text-transform':o.get('tt','none'),'text-shadow':'0 2px 0 rgba(0,0,0,.45)','font-weight':o.get('fw','400')}
    s['author_css']={'position':'absolute','left':'0','width':'1650px','top':'-120px','font-size':'62px','color':gold,'font-family':f"'{af}'",'font-style':o.get('as','italic'),'letter-spacing':'4px'}
elif fam=='lowleft':
    col=o.get('col','#f3e2bd')
    s['shade']=o.get('shade','linear-gradient(to bottom, rgba(0,0,0,0) 55%, rgba(0,0,0,.78) 88%), linear-gradient(to bottom, rgba(0,0,0,.55), rgba(0,0,0,0) 12%)')
    s['title_box']={'left':'140px','bottom':f"{o.get('bottom',330)}px",'width':'1650px','text-align':'left'}
    s['title_css']={'font-family':f"'{tf}'",'font-size':f"{o.get('fs',210)}px",'line-height':'1.0','color':col,'letter-spacing':o.get('ls','1px'),'text-transform':o.get('tt','none'),'border-top':f'6px solid {col}','padding-top':'40px','text-shadow':'0 4px 20px rgba(0,0,0,.8)','font-weight':o.get('fw','400')}
    s['author_css']={'margin-top':'36px','font-size':'66px','color':col,'font-family':f"'{af}'",'font-style':o.get('as','italic'),'letter-spacing':'3px','text-shadow':'0 2px 10px rgba(0,0,0,.8)'}
elif fam=='plain':
    col=o.get('col','#3a2616')
    s['title_box']={'left':f"{o.get('left',140)}px",'top':f"{o.get('ttop',430)}px",'width':f"{o.get('w',1650)}px",'text-align':o.get('align','left')}
    s['title_css']={'font-family':f"'{tf}'",'font-size':f"{o.get('fs',210)}px",'line-height':'1.0','color':col,'letter-spacing':o.get('ls','0px'),'text-shadow':'0 2px 18px rgba(255,250,235,.85)','font-weight':o.get('fw','400'),'text-transform':o.get('tt','none')}
    s['author_css']={'position':'absolute','left':'0','width':f"{o.get('w',1650)}px",'top':'-115px','font-size':'64px','color':col,'font-family':f"'{af}'",'font-style':o.get('as','italic'),'text-shadow':'0 1px 8px rgba(255,250,235,.9)'}
    s['logo'].update(color=o.get('logo','#8a6428')); s['pub']['css'].update(color=col)
if o.get('author_below'):
    s['author_css'].pop('position',None); s['author_css'].pop('top',None); s['author_css']['margin-top']='40px'
json.dump(s,open(f'{d}/cover/spec.json','w'),ensure_ascii=False)
r=subprocess.run(['python3','/home/user/W/tools/cover_en.py',f'{d}/cover/spec.json',f'{d}/cover/cover.jpg'],capture_output=True,text=True); print(r.stdout[-200:],r.stderr[-300:])
