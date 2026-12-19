# mkcov.py DIR "Title\nLines" "Author" "TitleFont" "TitleFontSpec" "AuthorFont" "AuthorFontSpec" pos(top|bottom) titletop fontsize [authorstyle italic|caps]
import sys,json
from PIL import Image; import numpy as np
d,title,author,tf,tfs,af,afs,pos,ttop,fs=sys.argv[1:11]; style=sys.argv[11] if len(sys.argv)>11 else 'italic'
im=np.asarray(Image.open(f'{d}/cover/art.png').convert('RGB')).astype(float); h=im.shape[0]; y=np.arange(h)/h
f=np.clip((0.12-y)/0.12,0,1)*0.45
if pos=='bottom': f=f+np.clip((y-0.62)/0.22,0,1)*0.72
else: f=np.maximum(f,np.clip((0.40-y)/0.32,0,1)*0.55)
Image.fromarray((im*(1-f)[:,None,None]).clip(0,255).astype('uint8')).save(f'{d}/cover/art2.png')
s=json.load(open('/home/user/W/b/fr219/cover/spec.json'))
s['fonts']=[tfs,afs]; s['title']=title.replace('\\n','\n'); s['author']=author
s['title_box']={"left":"124px","top":ttop+"px","width":"1800px","text-align":"center"}
s['title_css'].update({"font-family":f"'{tf}'","font-size":fs+"px"})
s['author_css'].update({"font-family":f"'{af}'","top":"-120px"})
if style=='caps': s['author_css'].update({"font-style":"normal","text-transform":"uppercase","letter-spacing":"8px","font-size":"56px","font-weight":afs.split('@')[-1] if '@' in afs else "400"})
else: s['author_css'].update({"font-style":"italic","font-size":"70px"})
s['pub']['css']['font-family']=f"'{af}'"; s['bg']="#0d0c0a"
json.dump(s,open(f'{d}/cover/spec.json','w'),ensure_ascii=False)
