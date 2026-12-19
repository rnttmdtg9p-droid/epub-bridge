import sys,time,json,subprocess,urllib.parse
UA="BBBot/1.0 (publisher tools)"
def get(url,out=None):
    for i in range(8):
        a=['curl','-s','-L','-A',UA,'-w','%{http_code}',url]+(['-o',out] if out else [])
        r=subprocess.run(a,capture_output=True)
        code=r.stdout[-3:].decode() if out else None
        if out:
            if code=='200': return True
        else:
            s=r.stdout.decode('utf-8','replace')
            if s.strip().startswith('{') or s.strip().startswith('['): return s
        time.sleep(20)
    return None
if __name__=='__main__':
    lang,title=sys.argv[1],sys.argv[2]
    s=get(f'https://{lang}.wikipedia.org/api/rest_v1/page/summary/{urllib.parse.quote(title)}')
    d=json.JSONDecoder().raw_decode(s.strip())[0]; print(d.get('originalimage',{}).get('source'),d.get('thumbnail',{}).get('source'))
