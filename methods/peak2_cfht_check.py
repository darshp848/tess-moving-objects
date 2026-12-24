"""Second plate solution of the seven CFHT exposures: every start offset is tried and the one with most Gaia matches wins.
Needs the review folder (cfht.py, orb.py, downloaded images) as working directory.  python peak2_cfht_check.py FIGURE.png OUT.json"""
import sys, os; sys.path.insert(0, os.getcwd())
import numpy as np, json, cfht, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
A0 = {x['exp']: x for x in json.load(open('cfht_astrometry.json'))}; B = {}


def resolve(b):
    h = b['hd']; g = cfht.gaia(round(b['ra'], 3), round(b['de'], 3)); yr = (b['jd'] - 2457389.0) / 365.25; ga = g[:, 0] + g[:, 2] * yr / 3.6e6 / np.cos(np.radians(g[:, 1])); gd = g[:, 1] + g[:, 3] * yr / 3.6e6
    x, y = cfht.tan(ga, gd, h['CRVAL1'], h['CRVAL2']); gx, gy = h['CRPIX1'] - 1 + x / 3600 / h['CD1_1'], h['CRPIX2'] - 1 + y / 3600 / h['CD2_2']; tx, ty = cfht.tan(ga, gd, b['ra'], b['de'])
    S = b['stars']; T = cKDTree(S[:, :2]); M = np.c_[tx, ty, np.ones(len(tx))]; best = (0,)
    for ox in np.arange(-90, 90.1, 1.5):
        for oy in np.arange(-90, 90.1, 1.5):
            d, k = T.query(np.c_[gx + ox, gy + oy], distance_upper_bound=2.5); n = int(np.isfinite(d).sum())
            if n > best[0]: best = (n, ox, oy)
    q = np.c_[gx + best[1], gy + best[2]]
    for tol in (4., 2., 1.2, 1.):
        d, k = T.query(q, distance_upper_bound=tol); ok = np.isfinite(d); L = np.linalg.lstsq(M[ok], S[k[ok], :2], rcond=None)[0]; q = M @ L
    b['A'] = [L[:, 0], L[:, 1]]; r = S[k[ok], :2] - q[ok]; b['rms'] = float(np.sqrt((r ** 2).sum(1).mean()) * .187); b['nmatch'] = int(ok.sum()); return b


g = np.linspace(-1.5, 1.5, 31) ; e0, n0 = np.meshgrid(g, g); out = []
for o in A0: B[o] = resolve(cfht.solve(o, log=lambda *a: None))
for o, b in B.items():
    x, y = cfht.tan(A0[o]['ra'], A0[o]['dec'], b['ra'], b['de']); im = cfht.sample(b, e0 + x, n0 + y)
    if o < '1119':       # the star 1.5 arcsec away: subtract the mean of the three g images of the other night
        im = im / 1.; t = []
        for p in ('1119092', '1119093', '1119094'): u, v = cfht.tan(A0[o]['ra'], A0[o]['dec'], B[p]['ra'], B[p]['de']); t.append(cfht.sample(B[p], e0 + u, n0 + v))
        im = im - np.mean(t, 0)
    m = np.hypot(e0, n0) < 1.; f = least_squares(lambda p: p[0] * np.exp(-((e0[m] - p[1]) ** 2 + (n0[m] - p[2]) ** 2) / 2 / p[3] ** 2) + p[4] - im[m], [np.nanmax(im[m]), 0, 0, .35, 0], loss='soft_l1', f_scale=20).x
    out.append(dict(exp=o, filt=A0[o]['filt'], jd=b['jd'], nstars=b['nmatch'], rms=round(b['rms'], 3), ra=float(A0[o]['ra'] + f[1] / 3600 / np.cos(np.radians(b['de']))), dec=float(A0[o]['dec'] + f[2] / 3600), minus_review=[round(float(f[1]), 3), round(float(f[2]), 3)], offset_from_prediction=[round(float(x + f[1]), 3), round(float(y + f[2]), 3)])); print(out[-1])
if len(sys.argv) > 2: json.dump(out, open(sys.argv[2], 'w'), indent=1)
P = {q['exp']: q for q in out}; g = np.linspace(-8, 8, 107); E, N = np.meshgrid(g, g); fig, ax = plt.subplots(2, 7, figsize=(17.5, 5.6))
for r, c in enumerate(['1118978', '1119094']):
    ra0, de0 = P[c]['ra'] - (.0009 if r else 0), P[c]['dec']
    for k, o in enumerate(P):
        b = B[o]; u, v = cfht.tan(ra0, de0, b['ra'], b['de']); im = cfht.sample(b, E + u, N + v); s = 1.4826 * np.nanmedian(abs(im - np.nanmedian(im))); a = ax[r, k]
        a.imshow((im - np.nanmedian(im)) / s, origin='lower', extent=[-8, 8, -8, 8], vmin=-3, vmax=12, cmap='gray_r'); x, y = cfht.tan(P[o]['ra'], P[o]['dec'], ra0, de0)
        if abs(x) < 8 and abs(y) < 8: a.add_patch(plt.Circle((x, y), 1.5, fill=False, color='tab:red', lw=1.5))
        a.set_xlim(8, -8); a.set_xticks([]); a.set_yticks([])
        if r == 0: a.set_title(f"{'20' if o < '1119' else '21'} Sep 2009, {A0[o]['filt']}\n{(b['jd'] % 1 * 24 + 12) % 24:.2f} h UT", fontsize=10)
    ax[r, 0].set_ylabel(['sky patch of 20 September', 'sky patch of 21 September'][r])
fig.suptitle('CFHT exposures. Each row shows one patch of sky, 16 x 16 arcsec, east left. Red circle: the object. Stars stay in place.', fontsize=11); fig.tight_layout(); fig.savefig(sys.argv[1], dpi=80)
