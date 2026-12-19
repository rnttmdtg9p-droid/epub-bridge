#!/usr/bin/env python3
"""Fix German EPUBs whose endnotes page kept the Italian label/lang (pgfn_it.py / parts_it.py bug).
usage: de_endnotes_lang.py IN.epub OUT.epub   (rewrites endnotes.xhtml, nav.xhtml, toc.ncx, bb-contents.xhtml)"""
import sys, zipfile, re
src, dst = sys.argv[1], sys.argv[2]
zi = zipfile.ZipFile(src); zo = zipfile.ZipFile(dst, 'w')
for it in zi.infolist():
    d = zi.read(it.filename); n = it.filename
    if n.endswith('endnotes.xhtml'):
        s = d.decode()
        s = s.replace('lang="it-IT" xml:lang="it-IT"', 'lang="de" xml:lang="de"')
        s = s.replace('<title>Note</title>', '<title>Anmerkungen</title>')
        s = s.replace('<span class="bb-chapter-title">Note</span>', '<span class="bb-chapter-title">Anmerkungen</span>')
        d = s.encode()
    elif re.search(r'text/part-\d+\.xhtml$', n):
        d = d.decode().replace('lang="it-IT" xml:lang="it-IT"', 'lang="de" xml:lang="de"').encode()
    elif n.endswith(('nav.xhtml', 'bb-contents.xhtml')):
        d = re.sub(r'(endnotes\.xhtml#endnotes-title">)Note(</a>)', r'\1Anmerkungen\2', d.decode()).encode()
    elif n.endswith('toc.ncx'):
        d = re.sub(r'<text>Note</text>(</navLabel><content src="text/endnotes\.xhtml)', r'<text>Anmerkungen</text>\1', d.decode()).encode()
    zo.writestr(it, d, compress_type=zipfile.ZIP_STORED if n == 'mimetype' else zipfile.ZIP_DEFLATED)
zo.close()
