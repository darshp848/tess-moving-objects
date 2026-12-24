import sys,requests,time,io,csv
def tap(q,url='https://datalab.noirlab.edu/tap/sync',maxrec=100000):
    for k in range(4):
        try:
            r=requests.post(url,data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=q,MAXREC=maxrec),timeout=(10,280),headers={'User-Agent':'python-requests'})
            if r.ok and not r.text.lstrip().startswith('<'): return list(csv.DictReader(io.StringIO(r.text)))
            print('HTTP',r.status_code,r.text[:600]); 
            if r.status_code==400 or r.ok: return None
        except requests.RequestException as e: print(type(e).__name__)
        time.sleep(3*(k+1))
if __name__=='__main__':
    a=tap(sys.argv[1]); print(len(a) if a is not None else None)
    if a: print(','.join(a[0])); [print(','.join(str(v)[:60] for v in r.values())) for r in a[:int(sys.argv[2]) if len(sys.argv)>2 else 200]]
