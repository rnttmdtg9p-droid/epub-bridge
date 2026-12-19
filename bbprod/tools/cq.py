import sys,json,time,urllib.request,urllib.parse
def api(params,host='commons.wikimedia.org'):
    params=dict(params,format='json')
    u=f'https://{host}/w/api.php?'+urllib.parse.urlencode(params)
    for i in range(6):
        try:
            r=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'BBClassicsBuild/1.0 (book production)'}),timeout=60)
            return json.load(r)
        except Exception as e:
            time.sleep(5*(i+1))
    raise SystemExit('fail '+u)
if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='cat':
        d=api({'action':'query','list':'categorymembers','cmlimit':200,'cmtitle':'Category:'+sys.argv[2]})
        for x in d['query']['categorymembers']: print(x['title'])
    elif mode=='search':
        d=api({'action':'query','list':'search','srnamespace':6,'srlimit':40,'srsearch':sys.argv[2]})
        for x in d['query']['search']: print(x['title'])
    elif mode=='info':
        d=api({'action':'query','prop':'imageinfo','iiprop':'url|size|extmetadata','titles':sys.argv[2]})
        for p in d['query']['pages'].values():
            ii=p['imageinfo'][0]; m=ii['extmetadata']
            print(ii['url'],ii['width'],ii['height']); [print(k,str(m.get(k,{}).get('value',''))[:300]) for k in ('ImageDescription','Artist','DateTimeOriginal','LicenseShortName')]
