"""DECam CCDs from the Legacy Surveys viewer: load, zero point, catalogue of peaks in sky coordinates."""
import requests,gzip,os,io,re,json,time,numpy as np,warnings; warnings.filterwarnings('ignore'); from astropy.io import fits; from astropy.wcs import WCS; import det
C='/home/user/s1bright_data/ccd/'; os.makedirs(C,exist_ok=True)
def load(c):
    f=C+c+'.fits'
    if not os.path.exists(f):
        for k in range(4):
            try:
                r=requests.get(f'https://www.legacysurvey.org/viewer/image-data/ls-dr10/{c}',timeout=(10,150),headers={'User-Agent':'python-requests'}); b=r.content; b=gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b
                if b[:6]==b'SIMPLE': open(f,'wb').write(b); break
                e=r.status_code,b[:100]
            except Exception as x: e=type(x).__name__
            time.sleep(3+k)
        else: raise RuntimeError(f'{c} {e}')
    h=fits.open(f)[-1]; return h.data.astype(float),WCS(h.header),h.header
def exps(ra,de):
    for k in range(4):
        try: s=requests.get('https://www.legacysurvey.org/viewer/exposures/',params=dict(ra=f'{ra:.5f}',dec=f'{de:.5f}',layer='ls-dr10'),timeout=(10,90),headers={'User-Agent':'python-requests'}).text; return sorted(set(re.findall(r'/viewer/ccd/ls-dr10/(decam-\d+-\w+)\.xhtml.*?(c4d_\d{6}_\d{6})',s)))
        except requests.RequestException: time.sleep(2)
    return []
