"""As ccds.py, for tables too large for memory: the gz file is read in blocks of rows. Also a coarse check that the place is on the chip."""
import sys, csv, json, gzip, numpy as np, pred, time
from pathlib import Path; from astropy.io import fits; from astropy.wcs import WCS; from astropy.time import Time
f = sys.argv[1]; t0 = time.time(); z = gzip.open(f, 'rb')
def head():
    b = b''
    while True:
        b += z.read(2880)
        if any(b[k:k+80].startswith(b'END' + b' ' * 10) for k in range(len(b) - 2880, len(b), 80)): return fits.Header.fromstring(b.decode('latin1'))
head(); H = head(); n = H['NAXIS2']; dt = np.dtype([(H[f'TTYPE{i}'], (lambda t: (lambda k, c: f'S{k}' if c == 'A' else {'L': 'i1', 'B': 'u1', 'I': '>i2', 'J': '>i4', 'K': '>i8', 'E': '>f4', 'D': '>f8'}[c] if k == 1 else ({'L': 'i1', 'B': 'u1', 'I': '>i2', 'J': '>i4', 'K': '>i8', 'E': '>f4', 'D': '>f8'}[c], (k,)))(int(t[:-1] or 1), t[-1]))(H[f'TFORM{i}'].strip())) for i in range(1, H['TFIELDS'] + 1)]); low = {c.lower(): c for c in dt.names}; assert dt.itemsize == H['NAXIS1'], (dt.itemsize, H['NAXIS1'])
PA = {}
for o in sys.argv[2:]: P = list(csv.DictReader(open(pred.R / f'work/{o}_path.csv'))); PA[o] = (Time([p['utc'] for p in P]).mjd, np.degrees(np.unwrap(np.radians([float(p['ra']) for p in P]))), np.array([float(p['dec']) for p in P]), np.array([float(p['dmag']) for p in P]))
out = []; B = 400000; done = 0; keep = ('image_filename', 'image_hdu', 'camera', 'expnum', 'ccdname', 'filter', 'fwhm', 'exptime', 'ccdzpt', 'galdepth', 'psfdepth', 'ccd_cuts')
while done < n:
    k = min(B, n - done); d = np.frombuffer(z.read(k * dt.itemsize), dt); done += k; mjd, ra, de = [d[low[c]].astype(float) for c in ('mjd_obs', 'ra', 'dec')]
    for o, (m, r0, q0, dm0) in PA.items():
        r, q, dm = np.interp(mjd, m, r0), np.interp(mjd, m, q0), np.interp(mjd, m, dm0)
        for i in np.where((abs(((ra - r + 180) % 360 - 180) * np.cos(np.radians(q))) < .25) & (abs(de - q) < .25))[0]:
            G = lambda c: float(d[low[c]][i]); w = WCS(naxis=2); w.wcs.crval = [G('crval1'), G('crval2')]; w.wcs.crpix = [G('crpix1'), G('crpix2')]; w.wcs.cd = [[G('cd1_1'), G('cd1_2')], [G('cd2_1'), G('cd2_2')]]; w.wcs.ctype = ['RA---TAN', 'DEC--TAN']; x, y = w.all_world2pix([[r[i], q[i]]], 1)[0]; W, Hh = G('width'), G('height')
            if -10 < x < W + 10 and -10 < y < Hh + 10: out.append(dict(obj=o, utc=Time(mjd[i], format='mjd').isot[:19], mjd=float(mjd[i]), ra=float(r[i] % 360), dec=float(q[i]), dmag=float(dm[i]), x=float(x), y=float(y), W=W, H=Hh, **{c: (v.decode().strip() if isinstance(v := d[low[c]][i], bytes) else float(v)) for c in keep if c in low}))
    print(done, n, len(out), '%.0f s' % (time.time() - t0), flush=True)
json.dump(out, open(f'/tmp/w/q/ccds_{Path(f).name[:-8]}.json', 'w'), indent=0); print('DONE')
