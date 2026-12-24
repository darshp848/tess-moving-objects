import zlib,sys,requests,numpy as np,time,re
from astropy.io import fits
u="https://portal.nersc.gov/cfs/cosmo/data/legacysurvey/dr10/survey-ccds-decam-dr10.fits.gz"
r=requests.get(u,stream=True,timeout=120,headers={'User-Agent':'astro-research-client/1.0'}); d=zlib.decompressobj(31); buf=b''; st=0; T0=time.time(); n=0; got=0; out=[]
K=['expnum','ccdname','filter','exptime','mjd_obs','fwhm','ra','dec','ccdskycounts','propid','seeing','airmass','pixscale_mean','ccdzpt','ccd_cuts','plver']
def hdr(b):
    i=0
    while True:
        if len(b)<i+2880: return None
        blk=b[i:i+2880]; i+=2880
        if any(blk[j:j+80].rstrip()==b'END' for j in range(0,2880,80)): return i
for c in r.iter_content(1<<20):
    got+=len(c); buf+=d.decompress(c)
    if st<2:
        while st<2:
            i=hdr(buf)
            if i is None: break
            H=fits.Header.fromstring(buf[:i].decode()); buf=buf[i:]; st+=1
        if st<2: continue
        names=[H[f'TTYPE{k+1}'] for k in range(H['TFIELDS'])]; print(names,H['NAXIS1'],H['NAXIS2'],flush=True); F=[H[f'TFORM{k+1}'] for k in range(H['TFIELDS'])]
        m={'L':'b','J':'>i4','E':'>f4','D':'>f8','I':'>i2','K':'>i8','B':'u1'}; dt=[]
        for a,f in zip(names,F):
            q=re.match(r'(\d*)([A-Z])',f); k=int(q[1] or 1); dt.append((a,f'S{k}') if q[2]=='A' else ((a,m[q[2]]) if k==1 else (a,m[q[2]],(k,))))
        dt=np.dtype(dt); assert dt.itemsize==H['NAXIS1'],(dt.itemsize); N=H['NAXIS2']; K=[k for k in K if k in names]
    k=min(len(buf)//dt.itemsize,N-n)
    if k*dt.itemsize>2e7 or n+k==N:
        a=np.frombuffer(buf[:k*dt.itemsize],dt); buf=buf[k*dt.itemsize:]; n+=k
        ra,de=np.radians(a['ra']),np.radians(a['dec']); e=np.radians(23.4393); b=np.degrees(np.arcsin(np.sin(de)*np.cos(e)-np.cos(de)*np.sin(e)*np.sin(ra))); s=(abs(b)<9)&(a['exptime']<=120)&(a['exptime']>=20)
        q=np.zeros(s.sum(),[(k,a.dtype[k].newbyteorder('=')) for k in K]); 
        for k_ in K: q[k_]=a[k_][s]
        out.append(q); print(n,N,got/1e6,time.time()-T0,flush=True)
        np.save('ccds.npy',np.concatenate(out)) if len(out)%20==0 or n==N else None
        if n==N: break
print('DONE',sum(map(len,out)))
