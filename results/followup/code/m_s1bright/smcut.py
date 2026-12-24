"""SkyMapper cutouts: get(id, ra, dec, size deg) -> data, WCS, header; matched-filter S/N map tied to Gaia-like SkyMapper field stars."""
import requests,os,io,time,hashlib,numpy as np,warnings; warnings.filterwarnings('ignore'); from astropy.io import fits; from astropy.wcs import WCS
C='/home/user/s1bright_data/cut/'; os.makedirs(C,exist_ok=True)
def get(i,ra,de,size=.12):
    f=C+f'sm_{i}_{ra:.4f}_{de:.4f}_{size}.fits'
    if not os.path.exists(f):
        for k in range(4):
            try:
                r=requests.get('https://api.skymapper.nci.org.au/public/siap/dr4/get_image',params=dict(image=i,format='fits',pos=f'{ra:.5f},{de:.5f}',size=f'{size/np.cos(np.radians(de)):.4f},{size}'),timeout=(10,120),headers={'User-Agent':'python-requests'})
                if r.ok and r.content[:6]==b'SIMPLE': open(f,'wb').write(r.content); break
                e=r.status_code,r.text[:200]
            except requests.RequestException as x: e=type(x).__name__
            time.sleep(2+k)
        else: raise RuntimeError(str(e))
    h=fits.open(f); k=0 if h[0].data is not None else 1; return h[k].data.astype(float),WCS(h[k].header),h[k].header
