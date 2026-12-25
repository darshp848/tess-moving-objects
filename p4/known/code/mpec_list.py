import requests, sys, time; from pathlib import Path; from concurrent.futures import ThreadPoolExecutor
O=Path(sys.argv[1]); B='0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'; s=requests.Session(); s.headers['User-Agent']='research-script/1.0'
def one(a):
    h,n=a; c=f'K26{h}{B[n//10]}{n%10}'; f=O/(c+'.html')
    if f.exists(): return 200
    for t in range(4):
        try:
            r=s.get(f'https://www.minorplanetcenter.net/mpec/K26/{c}.html',timeout=40)
            if r.status_code==200: f.write_bytes(r.content); return 200
            if r.status_code==404: return 404
            if r.status_code==403: print('refused',c); return 403
        except Exception as x: pass
        time.sleep(5*(t+1))
    print('failed',c,flush=True); return 0
with ThreadPoolExecutor(4) as p:
    for h in 'VWXY':
        n=1; ok=0
        while n<600:
            R=list(p.map(one,[(h,k) for k in range(n,n+20)])); ok+=R.count(200); n+=20
            if R.count(200)==0 or 403 in R: break
        print(h,ok,'to',n,flush=True)
