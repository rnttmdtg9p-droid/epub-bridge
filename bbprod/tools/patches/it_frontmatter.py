#!/usr/bin/env python3
"""Normalise delivered Italian EPUBs to the line-2 front matter, nav labels and essay.
usage: patch.py OUTDIR EPUB...
"""
import sys, os, re, zipfile, json

CANON = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tpl_it', 'text', 'afterword.xhtml'), 'rb').read()

REPL = [
    ('>Cubierta<', '>Copertina<'),
    ('>Portada<', '>Frontespizio<'),
    ('Collezione italiana', 'Collana italiana'),
    ('collezione Boundary Bay Classics', 'collana Boundary Bay Classics'),
    ('è una collezione di Boundary Bay', 'è una collana di Boundary Bay'),
    ('Pagina del titolo', 'Frontespizio'),
    ('Informazioni su questa edizione', 'Nota sull’edizione'),
    ('Nota all’edizione', 'Nota sull’edizione'),
    ('Informazioni sull’autore', 'L’autore'),
    ('Esplora il catalogo', 'Scopri il catalogo'),
    ('(libro elettronico)', '(libro digitale)'),
    ('. Create per questa edizione', '. Realizzate per questa edizione'),
    ('. Creata per questa edizione', '. Realizzata per questa edizione'),
]
FRONT_PUNCT = ('bb-credits', 'bb-edition', 'bb-author', 'bb-colophon')


def fix_text_punct(s):
    # French-style space before ; : ! ? in front-matter text nodes only
    def sub(m):
        return re.sub(r'[   ]+([;:!?])', r'\1', m.group(0))
    return re.sub(r'>[^<]+<', sub, s)


def patch(src, dst):
    zin = zipfile.ZipFile(src)
    log = {}
    zout = zipfile.ZipFile(dst, 'w')
    for info in zin.infolist():
        data = zin.read(info.filename)
        n = info.filename
        new = data
        if n == 'OEBPS/text/bb-afterword.xhtml':
            new = CANON
        elif n in ('OEBPS/nav.xhtml', 'OEBPS/toc.ncx', 'OEBPS/content.opf') or (n.startswith('OEBPS/text/bb-') and n.endswith('.xhtml')):
            s = data.decode('utf-8')
            for a, b in REPL:
                s = s.replace(a, b)
            if any(k in n for k in FRONT_PUNCT):
                s = fix_text_punct(s)
            new = s.encode('utf-8')
        if new != data:
            log[n] = True
        zi = zipfile.ZipInfo(n, date_time=info.date_time)
        zi.compress_type = zipfile.ZIP_STORED if n == 'mimetype' else zipfile.ZIP_DEFLATED
        zi.external_attr = info.external_attr
        zout.writestr(zi, new)
    zout.close()
    return sorted(log)


if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    rep = {}
    for f in sys.argv[2:]:
        rep[os.path.basename(f)] = patch(f, os.path.join(out, os.path.basename(f)))
    json.dump(rep, open(os.path.join(out, 'patchlog.json'), 'w'), indent=1, ensure_ascii=False)
    print(len(rep), 'patched')
