import sys,json,time,urllib.request,urllib.parse
def get(url):
    for i in range(12):
        try:
            r=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'BBBot/1.0 (bb)'}),timeout=60); return r.read()
        except Exception as e:
            time.sleep(5*(i+1))
    raise SystemExit('fail '+url)
if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='search':
        for q in sys.argv[2:]:
            u='https://fr.wikisource.org/w/api.php?action=query&list=prefixsearch&pslimit=15&format=json&pssearch='+urllib.parse.quote(q)
            print('==',q); [print(' ',x['title']) for x in json.loads(get(u))['query']['prefixsearch']]; time.sleep(3)
    elif mode=='page':
        t,out=sys.argv[2],sys.argv[3]
        open(out,'wb').write(get('https://fr.wikisource.org/wiki/'+urllib.parse.quote(t.replace(' ','_'))))
