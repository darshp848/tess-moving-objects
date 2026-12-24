import sys,requests,time,os
def q(fn,s):
    if os.path.exists(fn): return open(fn).read()
    for i in range(15):
        try:
            r=requests.get('https://datalab.noirlab.edu/tap/sync',params=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',MAXREC=50000,QUERY=s),timeout=100).text
            if r.startswith('ra'): open(fn,'w').write(r); return r
        except requests.RequestException: r=''
        time.sleep(8)
    print('fail',r[:300]); sys.exit()
