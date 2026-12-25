"""Chips of the Legacy Surveys DECam tables that hold the error region (+-3 sigma along the long axis) of A33, A34, A35. Streams the gz. ccdscan.py TABLE.fits.gz OUT.json"""
import os, sys, json, gzip, time, numpy as np
from astropy.io import fits
S = os.environ['S']; Z = np.load(S + '/q/path.npz'); mj = Z['jd'] - 2400000.5; PA = {o: np.c_[np.degrees(np.unwrap(np.radians(Z[o][:, 0]))), Z[o][:, 1:]] for o in ('A33', 'A34', 'A35')}
z = gzip.open(sys.argv[1], 'rb'); t0 = time.time()
def head():
    b = b''
    while True:
        b += z.read(2880)
        if any(b[k:k+80].startswith(b'END' + b' ' * 10) for k in range(len(b) - 2880, len(b), 80)): return fits.Header.fromstring(b.decode('latin1'))
head(); H = head(); n = H['NAXIS2']; M = {'L': 'i1', 'B': 'u1', 'I': '>i2', 'J': '>i4', 'K': '>i8', 'E': '>f4', 'D': '>f8'}
def ty(t): k, c = int(t[:-1] or 1), t[-1]; return f'S{k}' if c == 'A' else M[c] if k == 1 else (M[c], (k,))
dt = np.dtype([(H[f'TTYPE{i}'].lower(), ty(H[f'TFORM{i}'].strip())) for i in range(1, H['TFIELDS'] + 1)]); assert dt.itemsize == H['NAXIS1']; out = []; done = 0; print(n, dt.names, flush=True)
while done < n:
    k = min(200000, n - done); d = np.frombuffer(z.read(k * dt.itemsize), dt); done += k; t, ra, de = (d[c].astype(float) for c in ('mjd_obs', 'ra', 'dec'))
    for o, P in PA.items():
        q = np.stack([np.interp(t, mj, P[:, c]) for c in range(P.shape[1])], 1); c = np.cos(np.radians(q[:, 1])); lim = .2 + np.minimum(3 * q[:, 2] / 3600, 3); near = np.where((abs(((ra - q[:, 0] + 180) % 360 - 180) * c) < lim) & (abs(de - q[:, 1]) < lim) & (q[:, 7] < 25))[0]
        for i in near:
            g = lambda a: float(d[a][i]); s = np.linspace(-3, 3, 61) * q[i, 2] / 3600; pa = np.radians(q[i, 4]); r = np.radians(q[i, 0] + s * np.sin(pa) / c[i]); dd = np.radians(q[i, 1] + s * np.cos(pa)); r0, d0 = np.radians(g('crval1')), np.radians(g('crval2')); w = np.sin(d0) * np.sin(dd) + np.cos(d0) * np.cos(dd) * np.cos(r - r0); x = np.degrees(np.cos(dd) * np.sin(r - r0) / w); y = np.degrees((np.cos(d0) * np.sin(dd) - np.sin(d0) * np.cos(dd) * np.cos(r - r0)) / w); I = np.linalg.inv([[g('cd1_1'), g('cd1_2')], [g('cd2_1'), g('cd2_2')]]); X = I[0, 0] * x + I[0, 1] * y + g('crpix1'); Y = I[1, 0] * x + I[1, 1] * y + g('crpix2'); on = (X > 5) & (X < g('width') - 5) & (Y > 5) & (Y < g('height') - 5)
            if on.any(): st = lambda a: d[a][i].decode().strip(); f, sg = g('fwhm'), g('sig1') if 'sig1' in dt.names else 0; out.append(dict(obj=o, mjd=float(t[i]), band=st('filter'), exptime=g('exptime'), expnum=int(d['expnum'][i]), ccd=st('ccdname'), image=st('image_filename').split('/')[-1], fwhm=round(f * .262, 2), zpt=round(g('ccdzpt'), 3), lim5=round(22.5 - 2.5 * np.log10(5 * sg * np.sqrt(4 * np.pi) * f / 2.355), 2) if sg > 0 else None, share=round(float(np.average(on, weights=np.exp(-np.linspace(-3, 3, 61)**2 / 2))), 3), ra=round(q[i, 0] % 360, 6), dec=round(q[i, 1], 6), sig=round(q[i, 2], 2), m=round(q[i, 7], 2)))
    if done % 2000000 < 200000: print(done, n, len(out), '%.0f s' % (time.time() - t0), flush=True)
json.dump(out, open(sys.argv[2], 'w'), indent=0); print('DONE', len(out))
