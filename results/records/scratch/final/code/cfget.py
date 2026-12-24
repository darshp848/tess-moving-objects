import sys,numpy as np,requests,time; sys.path.insert(0,'/home/user/review2'); import eph,fit
from astropy.io import fits; import io
x=np.load('/home/user/review2/state_b.npy'); C=np.load('/home/user/review2/cov_b.npy')
for i,m in (('3029596o',60518.148),('3029597o',60518.1489),('3180548o',60844.2603),('3180548p',60844.2603),('3029596p',60518.148)):
    p,c=eph.eph([m],site='cfht',x=x,cov=C); print(i,p,np.sqrt(np.diag(c[0])))
    r=requests.get('https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/caom2ops/sync',params=dict(ID=f'cadc:CFHT/{i}.fits.fz',CIRCLE=f'{p[0,0]:.5f} {p[0,1]:.5f} 0.03'),headers={'User-Agent':'python-astro-client/1.0'},timeout=(15,90))
    print(r.status_code,len(r.content),r.content[:150] if not r.ok else '')
    if r.ok:
        open(f'../cfht/{i}.fits','wb').write(r.content); h=fits.open(io.BytesIO(r.content)); 
        for q in h: print(q.name,q.data.shape if q.data is not None else None,{k:q.header.get(k) for k in ('MJD-OBS','EXPTIME','FILTER','OBJECT','PI_NAME','REL_DATE','AIRMASS','DATE-OBS','UTC-OBS','GAIN','RDNOISE','CRUNID','IQFINAL')})
