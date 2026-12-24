import requests,io,csv,sys,json
H={'User-Agent':'python-astro-client/1.0'}
def tap(q,url='https://datalab.noirlab.edu/tap/sync',t=280):
    r=requests.post(url,data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=q,MAXREC=500000),headers=H,timeout=(20,t))
    if not r.ok or 'ERROR' in r.text[:300]: raise RuntimeError(r.text[:400])
    return list(csv.DictReader(io.StringIO(r.text)))
if __name__=='__main__':
    for l in tap(sys.argv[1])[:int(sys.argv[2]) if len(sys.argv)>2 else 60]: print(l)
