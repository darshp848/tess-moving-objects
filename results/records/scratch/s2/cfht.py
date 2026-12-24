import sys; sys.argv=['x','j44.npy']
from pred import *; import requests,os,time
os.makedirs('cf',exist_ok=True); f=np.load('j44.npy')
q=sky(f[:300],[obs(58706.5668,'cfht')],4.)[0]; ra0,de0=np.median(q,1); c=np.cos(np.radians(de0)); e=np.c_[(q[0]-ra0)*c,q[1]-de0]*3600; ev,U_=np.linalg.eigh(np.cov(e.T)); u=U_[:,1]; v=U_[:,0]; print('line PA',np.degrees(np.arctan2(u[0],u[1]))%180,np.sqrt(ev))
L,H=320,75; cs=[a*L*u+b*H*v for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]; ang=np.argsort([-np.arctan2(p[1],p[0]) for p in cs]); 
for order in (ang,ang[::-1]):
    poly=' '.join(f'{ra0+cs[i][0]/3600/c:.5f} {de0+cs[i][1]/3600:.5f}' for i in order); good=True
    for n in (2429596,2429597,2429598,2429599):
        fn=f'cf/{n}p.fits'
        if os.path.exists(fn): continue
        for k in range(3):
            try: r=requests.get('https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/caom2ops/sync',params=dict(ID=f'cadc:CFHT/{n}p.fits.fz',POLYGON=poly),timeout=(10,150)); break
            except requests.RequestException as x: r=None; time.sleep(3)
        if r is not None and r.ok and len(r.content)>5000: open(fn,'wb').write(r.content); print(n,len(r.content))
        else: print(n,r.status_code if r is not None else 'x',r.text[:100] if r is not None else ''); good=False
    if good: break
from astropy.io import fits
for n in (2429596,2429599):
    if os.path.exists(f'cf/{n}p.fits'):
        h=fits.open(f'cf/{n}p.fits'); print([ (x.name,x.data.shape if x.data is not None else None) for x in h]); g=h[-1].header; print({k:g.get(k) or h[0].header.get(k) for k in ('MJD-OBS','UTC-OBS','DATE-OBS','EXPTIME','FILTER','PHOT_C','AIRMASS','IQFINAL','OBJECT','UTIME','PHOTZP')})
