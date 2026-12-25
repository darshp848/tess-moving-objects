"""C39, 6 January 2022: width against the stars, and the same places of the sky on other nights."""
import os, json, numpy as np, glist, gprep; from scipy.ndimage import shift; from scipy.optimize import least_squares
S = os.environ['S']; d = S + '/g96/cut/C39b/'; N = json.load(open(d + 'nights.json')); vx, vy = (113.995546 - 113.998491) / .04543, (17.043083 - 17.042231) / .04543; pl = lambda t: (113.995546 + vx * (t - 59585.36648), 17.043083 + vy * (t - 59585.36648)); w = []
for k in ('20220106_n16051', '20220106_fzkg62'):
    A = 0; V = 0; Qs = 0
    for v in N[k]['images']:
        z = np.load(d + v['name'] + '.npz'); D = z['d'].astype(float); ra, de = pl(v['t']); E, Nn = (ra - z['ra']) * np.cos(np.radians(float(z['de']))) * 3600, (de - z['de']) * 3600; x, y = z['cx'] @ [1, E, Nn], z['cy'] @ [1, E, Nn]; i, j = int(round(x)), int(round(y)); q = shift(D[j - 8:j + 9, i - 8:i + 9], (j - y, i - x), order=3)[3:14, 3:14]; A = A + q / float(v['sd_sub']) ** 2; V += 1 / float(v['sd_sub']) ** 2; Qs = Qs + z['psf'][2:13, 2:13] / float(v['sd_sub']) ** 2
    A, Q, sd = A / V, Qs / V, V ** -.5; yy, xx = np.mgrid[-5:6, -5:6]; c = np.hypot(xx, yy) < 4.6; g = lambda s: np.exp(-(xx ** 2 + yy ** 2) / 2 / s ** 2)
    def width(I, s): f = lambda p: ((p[0] * np.exp(-((xx - p[1]) ** 2 + (yy - p[2]) ** 2) / 2 / p[3] ** 2) + p[4] - I) / s)[c]; r = least_squares(f, [I.max(), 0, 0, 1., 0], bounds=([0, -3, -3, .3, -np.inf], [np.inf, 3, 3, 5, np.inf])); return abs(r.x[3]), np.sqrt(np.linalg.pinv(r.jac.T @ r.jac)[3, 3])
    a, e = width(A, sd); b, _ = width(Q, 1e-3); print(k, 'width against the stars %.2f +- %.2f' % (a / b, e / b))
# other nights at the same places of the sky
r0, d0 = pl(59585.34); L = [v for v in glist.ask(r0, d0, 59585.34 - 400, 59585.34 + 400, 2, 'ImageContainsArea') if '_2b_' in v['product_id'] and abs(v['mjd_start'] - 59585.3) > 1.5]; G = gprep.gaia(round(r0, 2), round(d0, 2), 6.); n = {}
for v in L: n.setdefault(int(v['mjd_start']), []).append(v)
print('other nights within 400 days', len(n)); 
class C0: mjd0 = 59000.; places = lambda s, t, site=None: (np.full(10, r0), np.full(10, d0))
gprep.MARG = 130; dd = S + '/g96/cut/C39e'; os.makedirs(dd, exist_ok=True); os.environ['REFGAP'] = '10'
for k in sorted(n, key=lambda k: abs(k - 59585))[:4]:
    im = [dict(name=v['product_id'].split(':')[-1], t=glist.fix((v['mjd_start'] + v['mjd_stop']) / 2, v['product_id'].split(':')[-1]), listed=v['mjd_start'], cut=v['cutout_url'].split('?')[0], f='x') for v in n[k]][:4]; o, i = gprep.night('C39', im, C0(), dd, print); r = {}
    for lab, t in (('30s place', 59585.32105), ('90s place', 59585.36648)):
        a = b = 0.
        for q in o:
            z = np.load(f"{dd}/{q['name']}.npz"); D = np.nan_to_num(z['d'].astype(float)); ra, de = pl(t); E, Nn = (ra - z['ra']) * np.cos(np.radians(float(z['de']))) * 3600, (de - z['de']) * 3600; x, y = z['cx'] @ [1, E, Nn], z['cy'] @ [1, E, Nn]; ii, jj = int(round(x)), int(round(y)); Q = shift(z['psf'], (y - jj, x - ii), order=3); m = D[jj - 7:jj + 8, ii - 7:ii + 8]; h = 10 ** (-.4 * (22 - float(z['zp']))); a += (m * Q).sum() * h / q['sd_sub'] ** 2; b += (Q ** 2).sum() * h ** 2 / q['sd_sub'] ** 2
        r[lab] = 'S/N %.1f (G 21.4 would give %.1f)' % (a / np.sqrt(b), 10 ** .24 * np.sqrt(b)) if b else None
    print(im[0]['name'], im[0]['t'], i.get('nref'), r, flush=True)
