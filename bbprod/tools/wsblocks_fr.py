# wsblocks_fr.py KEY1 KEY2 ... : run inside b/frNNN; extracts ws/KEY.html via fr004 build.py blocks() -> blocks.json + notes.json
import json,sys
exec(open('../fr004/build.py').read().split('B={}')[0])
B={}
for k in sys.argv[1:]: B[k]=blocks(k+'.html',k)
json.dump(B,open('blocks.json','w'),ensure_ascii=False,indent=0); json.dump(notes,open('notes.json','w'),ensure_ascii=False,indent=0)
print({k:len(v) for k,v in B.items()},len(notes))
