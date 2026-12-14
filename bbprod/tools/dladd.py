import sys,re,json
p,n,t,a,f,u,s=sys.argv[1:8]
x=open(p).read()
m=re.search(r'const BOOKS=(\[.*?\]);',x,re.S)
e="{n:%s,t:%s,a:%s,f:%s,c:%s,u:%s,s:%s}"%tuple(json.dumps(v,ensure_ascii=False).replace('"',"'") if "'" not in v else json.dumps(v,ensure_ascii=False) for v in (n,t,a,f,n+'.jpg',u,s))
arr=m.group(1)
assert f not in arr
arr=(arr[:-1]+','+e+']') if arr.strip()!='[]' else '['+e+']'
x=x[:m.start(1)]+arr+x[m.end(1):]
open(p,'w').write(x); print('ok')
