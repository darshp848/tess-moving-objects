"""Fetch the two missed Pan-STARRS nights by file name (the place lies at a skycell border). python ps1get3.py"""
import json, os, requests, time, numpy as np, ls1, places; from astropy.io import fits; from astropy.wcs import WCS
S = ls1.SP + '/'
for nm, orb, d, cell, L in (('s17', 's17_orbit8.json', 'x17', '1923.042', ('i.55019_45063', 'i.55019_46194')), ('p4', 'peak4_orbit3.json', 'x4', '2097.057', ('i.55873_56315', 'i.55873_57649'))):
    o = json.load(open('../../results/archive/' + orb)); J = []; os.makedirs(S + d, exist_ok=True)
    for n in L:
        a, b = n.split('.')[1].split('_'); jd = 2400000.5 + int(a) + int(b) / 1e5; p = places.places(o, [(jd, 'F51')], n=100)[0]; s = f'rings.v3.skycell.{cell}.wrp.{n}.fits'; J.append(dict(name=s, file='', jd=jd, filt=n[0], night=int(a), ra=p['ra'], dec=p['dec']))
        for ty in ('', '.mask'):
            fn = S + d + '/' + s.replace('.fits', ty + '.cut.fits'); u = f"https://ps1images.stsci.edu/rings.v3.skycell/{cell.replace('.', '/')}/{s.replace('.fits', ty + '.fits')}"
            if os.path.exists(fn): continue
            for k in range(4):
                try:
                    r = requests.get(u, timeout=(15, 120)); r.raise_for_status(); open(fn + '.tmp', 'wb').write(r.content); H = fits.open(fn + '.tmp'); q = H[1 if H[0].header.get('NAXIS', 0) == 0 else 0]; h = q.header.copy(); x, y = WCS(q.header).all_world2pix(p['ra'], p['dec'], 0); print(s, ty, q.data.shape, 'place at', round(float(x), 1), round(float(y), 1), flush=True)
                    x0, y0 = max(0, int(x) - 1000), max(0, int(y) - 1000); c = q.data[y0:y0 + 2000, x0:x0 + 2000]; h['CRPIX1'] -= x0; h['CRPIX2'] -= y0; fits.PrimaryHDU(np.asarray(c, dtype=np.int32 if ty else np.float32), h).writeto(fn, overwrite=True); H.close(); os.remove(fn + '.tmp'); break
                except Exception as e: print(type(e).__name__, str(e)[:100]); time.sleep(2)
    json.dump(J, open(S + d + '/list.json', 'w'), indent=0)
