HDR='''<?xml version="1.0" encoding="utf-8"?>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" epub:prefix="z3998: http://www.daisy.org/z3998/2012/vocab/structure/" lang="en-GB" xml:lang="en-GB">
<head><title>{t}</title></head>
<body epub:type="bodymatter">
{b}
</body>
</html>
'''
EL=re.compile(r"(^|[\s(\[—-])'(?=(?:em|longshore\w*|ud|ee|ll|ere|n|cause|tain|taint|twixt|twor|tis|twas|ad|ticularly|bout|gainst)\b)",re.I)
def smart(t):
    t=EL.sub(r'\1’',t)
    t=re.sub(r'(^|[\s(\[—-])"',r'\1“',t); t=t.replace('"','”')
    t=re.sub(r"(^|[\s(\[—-])'",r"\1‘",t); t=t.replace("'",'’')
    return t
def sm(x):
    parts=re.split(r'(<[^>]+>)',x); out=[]; prev=''
    for p in parts:
        if p.startswith('<'): out.append(p); continue
        if prev and p[:1] in '"\'' and not prev[-1:].isspace(): out.append(smart(prev[-1:]+p)[1:])
        else: out.append(smart(p))
        if p: prev=p
    return ''.join(out)

shutil.rmtree
