import json,glob,re,sys
U=set()
for f in glob.glob('keep/*/cover/spec.json')+glob.glob('b/*/cover/spec.json')+glob.glob('keep/*/spec.json'):
    try: d=json.load(open(f))
    except Exception: continue
    for x in d.get('fonts',[]): U.add(x.split(':')[0].replace('+',' ').lower())
mem=' '.join(open(p).read().lower() for p in glob.glob('/tmp/claude/memory/team/silo/english-collection-released-*.md'))
for c in sys.argv[1:]:
    n=c.replace('+',' ').lower()
    print(('USED' if n in U or n in mem else 'free'),c)
