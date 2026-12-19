"""ncxfix.py IN.epub OUT.epub -- navPoints sharing a target get the same playOrder (EPUBCheck RSC-005)."""
import sys,zipfile,re
zi=zipfile.ZipFile(sys.argv[1]); zo=zipfile.ZipFile(sys.argv[2],'w')
for it in zi.infolist():
    d=zi.read(it.filename)
    if it.filename.endswith('.ncx'):
        s=d.decode(); pts=re.findall(r'<navPoint[^>]*playOrder="(\d+)"[^>]*>.*?<content src="([^"]+)"',s,flags=re.S)
        seen={}; order={}; n=0
        for po,src in pts:
            if src not in seen: n+=1; seen[src]=n
        it_=iter(pts)
        def rep(m):
            po,src=next(it_); return m.group(1)+f'playOrder="{seen[src]}"'
        s=re.sub(r'(<navPoint[^>]*?)playOrder="\d+"',rep,s); d=s.encode()
    zo.writestr(it,d,compress_type=zipfile.ZIP_STORED if it.filename=='mimetype' else zipfile.ZIP_DEFLATED)
zo.close()
