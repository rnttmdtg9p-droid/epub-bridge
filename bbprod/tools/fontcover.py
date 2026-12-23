"""Check that Google Fonts families really contain the glyphs of a text (Cyrillic covers fall back silently otherwise).
usage: python3 fontcover.py "Family+Name:wght@400" "TEXT" [...more families]   -> exit 1 if a family lacks glyphs
Also used by cover_en.py: any spec font whose family is used for title/author/subtitle is checked against that text
when the text has non-Latin letters."""
import sys,re,io,urllib.request,urllib.parse,urllib.error
from fontTools.ttLib import TTFont
UA='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36'
def missing(spec,text):
    chars=''.join(sorted({c for c in text if c.strip() and c not in '|'}))
    url='https://fonts.googleapis.com/css2?family='+spec+'&text='+urllib.parse.quote(chars)
    css=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':UA}),timeout=30).read().decode()
    have=set()
    for u in re.findall(r'url\((https://[^)]+)\)',css):
        try: f=TTFont(io.BytesIO(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':UA}),timeout=30).read()))
        except urllib.error.HTTPError: continue   # Google answers 400 when the family has none of the requested glyphs
        have|=set(f.getBestCmap() or {})
    return [c for c in chars if ord(c) not in have]
if __name__=='__main__':
    text=sys.argv[2]; bad=0
    for sp in [sys.argv[1]]+sys.argv[3:]:
        m=missing(sp,text)
        print(sp.split(':')[0].replace('+',' '),'OK' if not m else 'MISSING '+''.join(m)); bad|=bool(m)
    sys.exit(1 if bad else 0)
