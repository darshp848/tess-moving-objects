"""Full DECam CCDs from the public Legacy Surveys viewer, with data quality planes. Cached in /home/user/pairA_data/ccd."""
import os, gzip, io, re, numpy as np, arch, warnings
from astropy.io import fits; from astropy.wcs import WCS
warnings.filterwarnings('ignore'); D = '/home/user/pairA_data/ccd/'
RX = re.compile(r'CCD (\S+) (\S+) (\d+) (\w+) , ([\d.]+) sec \(x,y ~ (-?\d+),(-?\d+)\).*?(c4d_\d{6}_\d{6}\w*).*?MJD ([\d.]+)')


def listing(ra, dec, lay):
    s = arch.get('https://www.legacysurvey.org/viewer/exposures/', dict(ra=f'{ra:.5f}', dec=f'{dec:.5f}', layer=lay), timeout=90).text
    return [dict(filt=m[1], expnum=m[2], ccd=m[3], exptime=float(m[4]), x=int(m[5]), y=int(m[6]), name=m[7], key=m[7][:17], mjd=float(m[8]), lay=lay, id=f'decam-{m[2]}-{m[3]}') for m in (q.groups() for q in RX.finditer(re.sub(r'\s+', ' ', re.sub('<[^>]*>', ' ', s))))]


def raw(kind, lay, cid):
    f = f'{D}{lay}_{cid}_{kind}.fits'
    if not os.path.exists(f):
        b = arch.get(f'https://www.legacysurvey.org/viewer/{kind}-data/{lay}/{cid}', timeout=120).content; b = gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b
        open(f + '.tmp', 'wb').write(b); os.rename(f + '.tmp', f)
    return fits.open(f)


def ccd(lay, cid, dq=True):
    h = raw('image', lay, cid)[-1]; a = np.asarray(h.data, 'f4'); q = None
    if dq:
        try: q = np.asarray(raw('dq', lay, cid)[-1].data).astype('i4')
        except Exception as e: q = None
    return a, WCS(h.header), h.header, q
