"""English Collection cover compositor.
usage: python3 cover_en.py SPEC.json OUT.jpg [--html OUT.html]
SPEC: {
 "art": "path to art (any size, portrait)", "art_pos": "50% 50%",
 "fonts": ["Playfair+Display:ital,wght@0,400;0,900", ...]   (Google Fonts css2 family specs)
 "title": "line1|line2", "title_css": {...}, "title_box": {css for the block},
 "author": "Name", "author_css": {...},
 "subtitle": optional, "subtitle_css": {...},
 "shade": optional CSS background for an overlay layer (e.g. linear-gradient(...)),
 "logo": {"color": "#fff", "x": 80, "y": 2780, "h": 120, "anchor": "left|center|right"},
 "pub": {"text": "Boundary Bay Publishing", "css": {...}},
 "extra_html": optional
}
All coordinates are in cover pixels (1950 x 2993)."""
import json,sys,os,asyncio
from PIL import Image
W,Hh=1950,2993
spec=json.load(open(sys.argv[1])); out=sys.argv[2]
_art = spec.get('art')   # 12-24: a missing art file rendered a blank page silently (Sender Blank 3510/569)
if not _art or not os.path.isfile(_art):
    sys.exit(f"cover_en: art file not found: {_art!r} (relative to {os.getcwd()}); fix spec.json 'art' or run from the book dir")
TOOLS=os.path.dirname(os.path.abspath(__file__))
def css(d): return ';'.join(f'{k}:{v}' for k,v in (d or {}).items())
_txt=' '.join(str(spec.get(k) or '') for k in ('title','author','subtitle','translator'))
import unicodedata as _ud; _txt=_ud.normalize('NFC',_txt)
if any('\u0400'<=c<='\u04ff' or '\u0300'<=c<='\u036f' for c in _txt):   # Cyrillic: Google families without it fall back silently (Russian covers, 2026-12-23); Tagalog g̃ = g + U+0303 (2027-01-02)
    sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from fontcover import missing as _miss
    _bad=[(f.split(':')[0].replace('+',' '),''.join(_miss(f,_txt))) for f in spec.get('fonts',[])]
    _bad=[b for b in _bad if b[1]]
    if _bad: sys.exit('COVER FONT LACKS GLYPHS (Cyrillic / combining tilde): '+'; '.join(f'{n} misses {m}' for n,m in _bad)+' -> pick fonts with Cyrillic (fontcover.py)')
fonts=''.join(f'<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family={f}&display=block">' for f in spec.get('fonts',[]))
L=spec['logo']; lh=L.get('h',120); col=L.get('color','#FCC761')
# logo geometry from bb-cover-logo spec: icon 82x105, text block; height ref 105 (icon), wordmark to the right
s=lh/105.0
logo_w=(1212-787)*s
anchor=L.get('anchor','left')
lx=L['x'] - (logo_w/2 if anchor=='center' else (logo_w if anchor=='right' else 0))
logo=f'''<svg xmlns="http://www.w3.org/2000/svg" style="position:absolute;z-index:10;left:{lx}px;top:{L['y']}px;overflow:visible" width="{logo_w}" height="{lh}" viewBox="787 2648 {1212-787} 105">
<path d="M787 2689 A41 41 0 0 1 869 2689 L869 2733 Q840 2731 828 2753 Q816 2731 787 2733 Z" fill="{col}"/>
<text x="900" y="2698" font-family="Figtree" font-weight="400" font-size="53" fill="{col}" textLength="312" lengthAdjust="spacingAndGlyphs">boundary bay</text>
<text x="901" y="2737" font-family="Figtree" font-weight="400" font-size="37" fill="{col}">classics</text>
</svg>'''
if L.get('shadow'): logo=logo.replace('style="','style="filter:drop-shadow('+L['shadow']+');',1)
title='<br/>'.join(spec['title'].split('|'))
sub=f'<div class="sub" style="{css(spec.get("subtitle_css"))}">{spec["subtitle"]}</div>' if spec.get('subtitle') else ''
P=spec.get('pub',{})
html=f'''<!doctype html><html><head><meta charset="utf-8">{fonts}
<style>
@font-face {{ font-family: Figtree; src: url(file://{TOOLS}/fonts/Figtree.ttf); font-weight: 300 900; }}
html,body{{margin:0;padding:0;width:{W}px;height:{Hh}px;overflow:hidden;background:{spec.get('bg','#000')}}}
.art{{position:absolute;left:0;top:0;width:{W}px;height:{Hh}px;object-fit:cover;object-position:{spec.get('art_pos','50% 50%')};{css(spec.get('art_css'))}}}
.shade{{position:absolute;left:0;top:0;width:{W}px;height:{Hh}px;background:{spec.get('shade','none')}}}
.tb{{position:absolute;{css(spec.get('title_box'))}}}
.title{{{css(spec.get('title_css'))}}}
.author{{{css(spec.get('author_css'))}}}
.pub{{position:absolute;{css(P.get('css'))}}}
</style></head><body>
<img class="art" src="file://{os.path.abspath(spec['art'])}">
<div class="shade"></div>
{spec.get('under_html','')}
<div class="tb"><div class="title">{title}</div>{sub}<div class="author">{spec['author']}</div></div>
{logo}
<div class="pub">{P.get('text','Boundary Bay Publishing')}</div>
{spec.get('extra_html','')}
</body></html>'''
if '--html' in sys.argv: open(sys.argv[sys.argv.index('--html')+1],'w').write(html)
import subprocess
tmp=os.path.abspath(out+'.html'); open(tmp,'w').write(html)
r=subprocess.run(['node',os.path.join(TOOLS,'shot.js'),tmp,os.path.abspath(out+'.png'),str(W),str(Hh)],capture_output=True,text=True)
print(r.stdout.strip(),r.stderr[-500:]); os.remove(tmp)
im=Image.open(out+'.png').convert('RGB'); assert im.size==(W,Hh),im.size
im.save(out,'JPEG',quality=92,subsampling=0,optimize=True); os.remove(out+'.png')
print('cover',out,Image.open(out).size,Image.open(out).mode)
