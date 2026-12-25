"""All chips of the 12 exposures of September 2018 (table 2) that hold part of the wide region: region = 3000 draws of the orbit with errors 1.5 times as large."""
import os, sys, json, numpy as np, gzip; sys.argv = ['x', os.environ['S'] + '/cat/decam-dr11.fits.gz', 'x']
import core, ours; from astropy.io import fits; from astropy.time import Time
S = os.environ['S']; EX = {770001, 771013, 771864, 771865, 771866, 771867, 771868, 770000, 769109, 769111, 769118, 774165}
src = open('ccdscan.py').read(); a = src.index('def head():'); b = src.index("out = []; done = 0"); z = gzip.open(sys.argv[1], 'rb'); exec(src[a:b].rstrip().rstrip(';')); rows = []; done = 0
while done < n: k = min(200000, n - done); d = np.frombuffer(z.read(k * dt.itemsize), dt); done += k; m = np.isin(d['expnum'], list(EX)); rows.append(d[m].copy())
d = np.concatenate(rows); O = json.load(open(S + '/ours0.json'))['A34']; rng = np.random.default_rng(0); V = np.array(O['cov']) * 1.5**2; D = np.sqrt(np.diag(V)); P = np.array(O['p']) + rng.multivariate_normal(np.zeros(6), V / np.outer(D, D), 3000) * D; out = []
for ex in sorted(EX):
    q = d[d['expnum'] == ex]; mjd = float(q['mjd_obs'][0]) + float(q['exptime'][0]) / 172800; t = core.utc2tdb([mjd + 2400000.5]); ob = core.ground([mjd + 2400000.5], 'W84'); U = np.array([core.look(core.tostate(p, np.array(O['F']), np.array(O['o0'])), O['epoch'], t, ob, core.P, core.MASS)[0] for p in P]); ra = np.degrees(np.arctan2(U[:, 1], U[:, 0])) % 360; de = np.degrees(np.arcsin(U[:, 2] / np.linalg.norm(U, axis=1)))
    for i in range(len(q)):
        g = lambda c: float(q[c][i]); from astropy.wcs import WCS; w = WCS(naxis=2); w.wcs.ctype = ['RA---TAN', 'DEC--TAN']; w.wcs.crval = [g('crval1'), g('crval2')]; w.wcs.crpix = [g('crpix1'), g('crpix2')]; w.wcs.cd = [[g('cd1_1'), g('cd1_2')], [g('cd2_1'), g('cd2_2')]]; x, y = w.all_world2pix(np.c_[ra, de], 1).T; on = (x > 10) & (x < g('width') - 10) & (y > 10) & (y < g('height') - 10)
        if on.mean() > .001: out.append(dict(ex=int(ex), ccd=q['ccdname'][i].decode().strip(), band=q['filter'][i].decode().strip(), zp=round(g('ccdzpt'), 3), exp=g('exptime'), mid=mjd, share=round(float(on.mean()), 4)))
json.dump(out, open(S + '/q/c34.json', 'w'), indent=0); from collections import defaultdict; e = defaultdict(list); [e[(o['ex'], o['band'])].append(o['share']) for o in out]; print(len(out), {k: (len(v), round(sum(v), 2)) for k, v in e.items()})
