"""CFHT cutouts from CADC -> one FITS per CCD that holds the place, and the exposure list for single.py. cfht_prep.py PLACES.json CFHTDIR SINGLEDIR OUT.json"""
import sys, json, numpy as np, requests, time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from astropy.io import fits
from astropy.wcs import WCS
P = [p for p in json.load(open(sys.argv[1])) if p['filt'].startswith('r.')]; D, O = Path(sys.argv[2]), Path(sys.argv[3]); hits = []
def get(p):
    f = D / f"{p['exp']}.fits"
    for k in range(4):
        if f.exists() and f.stat().st_size > 1e5: return
        try:
            r = requests.get('https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/caom2ops/sync', params=dict(ID=f"cadc:CFHT/{p['exp']}p.fits.fz", CIRCLE=f"{p['ra']:.5f} {p['dec']:.5f} 0.09"), timeout=(10, 100))
            if r.status_code == 200: f.write_bytes(r.content); return
            print(p['exp'], r.status_code, r.text[:100].replace('\n', ' ')); return
        except requests.RequestException: time.sleep(2)
with ThreadPoolExecutor(4) as ex: list(ex.map(get, P))
for p in P:
    f = D / f"{p['exp']}.fits"
    if not f.exists() or f.stat().st_size < 1e5: print(p['exp'], 'place not on the camera'); continue
    H = fits.open(f); got = 0
    for h in H[1:]:
        if h.data is None: continue
        x, y = WCS(h.header).all_world2pix([p['ra']], [p['dec']], 0); ny, nx = h.data.shape
        if 30 < x[0] < nx - 30 and 30 < y[0] < ny - 30:
            n = f"cfht {p['exp']}-{h.name}-r"; fits.HDUList([fits.PrimaryHDU(), fits.ImageHDU(h.data.astype('f4'), h.header)]).writeto(O / (n.replace(' ', '_') + '.fits'), overwrite=True); hits.append(dict(ccd=n, layer='cfht', filt='r', exptime=p['exptime'], mjd=float(h.header['MJD-OBS']), mid=float(h.header['MJD-OBS']) + float(h.header['EXPTIME']) / 2 / 86400, ra=p['ra'], dec=p['dec'], sig=[.1, .1])); got = 1; print(p['exp'], h.name, 'place at', x.round(), y.round(), 'time check', round((hits[-1]['mid'] - p['mid']) * 86400, 1), 's')
    if not got: print(p['exp'], 'place in a gap or off the CCDs')
json.dump(hits, open(sys.argv[4], 'w'), indent=0)
