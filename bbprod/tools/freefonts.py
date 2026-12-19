import json,glob,re,sys
t=open('/tmp/claude-0/W/gfmeta.json').read(); d=json.loads(t[t.find('{'):])
U=set()
for f in glob.glob('keep/*/cover/spec.json')+glob.glob('b/*/cover/spec.json')+glob.glob('keep/*/spec.json'):
    try: x=json.load(open(f))
    except Exception: continue
    for y in x.get('fonts',[]): U.add(y.split(':')[0].replace('+',' ').lower())
mem=' '.join(open(p).read().lower() for p in glob.glob('/tmp/claude/memory/team/silo/english-collection-released-*.md'))
cat=sys.argv[1] if len(sys.argv)>1 else 'Serif'
print([f['family'] for f in d['familyMetadataList'] if f['category']==cat and 'latin' in f.get('subsets',[]) and f['family'].lower() not in U and f['family'].lower() not in mem and not re.search(r'Noto|Code|Mono|Barcode|Bitcount|Edu |Baloo|Anek',f['family'])])
