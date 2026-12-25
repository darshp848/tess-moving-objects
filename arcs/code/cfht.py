"""CFHT MegaCam cutouts (public, CADC) at the predicted place at mid-exposure; adds them to $W/view.json for m1.py. usage: cfht.py OBJ EXPNUMp ... [--new: orbit with arcs/positions.json]"""
import sys, os, json, urllib.request, numpy as np, pred, prep, warnings; warnings.filterwarnings('ignore')
from astropy.io import fits; from astropy.time import Time; from astropy.wcs import WCS
W = prep.W; o = sys.argv[1]; new = '--new' in sys.argv; ks = [k for k in sys.argv[2:] if k[0] != '-']; s, f = pred.fit(o, new); H = {q['name'] + 'p': q for q in json.load(open(f'/tmp/w/q/hold_{o}.json')) if q['coll'] == 'CFHT'}
vf = W + 'view.json'; View = json.load(open(vf)) if os.path.exists(vf) else {}
for k in ks:
    q = H[k]; fn = f'{W}img/{k}.fits'
    if not os.path.exists(fn): b = urllib.request.urlopen(f"https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/caom2ops/sync?ID=cadc:CFHT/{k}.fits.fz&CIRCLE={q['ra']:.5f}%20{q['dec']:.5f}%200.14", timeout=100).read(); open(fn, 'wb').write(b)
    h = fits.open(fn); h0 = h[0].header
    if isinstance(h0.get('SHUTOPEN'), str): a, b = Time(h0['SHUTOPEN'], scale='utc'), Time(h0['SHUTCLOS'], scale='utc'); mid = (a + (b - a) / 2).isot
    else: mid = (Time(h0['DATE-OBS'].strip() + 'T' + h0['UTC-OBS'].strip().zfill(11), scale='utc') + float(h0['EXPTIME']) / 2 / 86400).isot
    ra, de, C = pred.at(s, f, [mid], ['T14']); e = np.sqrt(np.linalg.eigvalsh(C[0])); done = False
    for x in h:
        if x.data is None or x.data.ndim != 2 or 'CTYPE1' not in x.header: continue
        px, py = map(float, WCS(x.header).all_world2pix(ra[0], de[0], 0)); ny, nx = x.data.shape
        if 5 < px < nx - 5 and 5 < py < ny - 5: View[k] = dict(cfht=True, id=k, field=k, chip=x.name, stn='T14', band=str(h0['FILTER'])[0], gain=float(x.header['GAIN']), scale=.186, sat=45000., target=o, ra=float(ra[0]), dec=float(de[0]), err=[float(e[1]), float(e[0])], mid=mid, airmass=h0.get('AIRMASS')); prep.cats(k, float(ra[0]), float(de[0]), .2); done = True; print(k, mid[:19], h0['FILTER'], h0['EXPTIME'], x.name, 'xy %.0f %.0f of %d %d' % (px, py, nx, ny), 'place %.5f %.5f' % (ra[0], de[0]), 'err', np.round(e[::-1], 2), 'shutter', h0.get('SHUTOPEN'), 'airmass', h0.get('AIRMASS'), flush=True)
    if not done: print(k, mid[:19], 'place not on a chip', [(x.name, x.data.shape) for x in h if x.data is not None])
old = json.load(open(vf)) if os.path.exists(vf) else {}; old.update({k: View[k] for k in View if k not in old or k in (ks if 'ks' in globals() else ids)}); json.dump(old, open(vf, 'w'), indent=0)    # merge: another run may have added frames
