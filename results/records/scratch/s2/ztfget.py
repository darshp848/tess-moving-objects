from orb import *; import requests,re,os,time
from concurrent.futures import ThreadPoolExecutor
lo,hi=float(sys.argv[1]),float(sys.argv[2]); os.makedirs('ztf',exist_ok=True)
L=[r for r in json.load(open(sys.argv[3])) if r['archive']=='ztf' and lo<=r['day']<=hi]; size=sys.argv[4]
def one(a):
    r,kind=a; m=re.match(r'(ztf_(\d{4})(\d{4})(\d{6})_.*)_sciimg',r['image']); fn=f"ztf/{m[1]}_{kind}"
    if os.path.exists(fn): return 'have'
    url='https://irsa.ipac.caltech.edu/ibe/data/ztf/products/sci/%s/%s/%s/%s_%s'%(m[2],m[3],m[4],m[1],kind); e=''
    for k in range(12):
        try:
            q=requests.get(url,params=dict(center=f"{r['ra']:.6f},{r['dec']:.6f}",size=size+'arcsec',gzip='false') if 'psf' not in kind else None,timeout=(8,25))
            if q.ok and q.content[:6]==b'SIMPLE': open(fn,'wb').write(q.content); return 'ok'
            e=f'{q.status_code} {q.text[:60]}'
            if q.status_code==404: break
        except requests.RequestException as x: e=type(x).__name__
        time.sleep(1+k*.5)
    return r['image']+kind+e
J=[(r,k) for r in L for k in ('scimrefdiffimg.fits.fz','diffimgpsf.fits','sciimg.fits')]; import collections
with ThreadPoolExecutor(6) as ex: 
    n=0
    for z in ex.map(one,J):
        n+=1
        if z not in('ok','have'): print(z,flush=True)
        if n%20==0: print(n,len(J),time.strftime('%T'),flush=True)
