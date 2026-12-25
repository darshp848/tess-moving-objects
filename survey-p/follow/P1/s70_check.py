"""P1 in TESS Sector 70 camera 1 CCD 3, second program. Rule: s70_rule.md. Own reader and star subtraction (tess_check.py); path from the search orbit."""
import sys, json, time, io, numpy as np
from pathlib import Path; from concurrent.futures import ThreadPoolExecutor
H = Path('/home/user/tess-moving-objects'); sys.path[:0] = [str(H), str(H / 'survey-p/follow/P1'), str(H / 'survey-p/follow/P4second'), str(H / 'survey-p')]
import tess_check as tc
D = '/home/user/p1data/'; tc.URL = 'https://stpubdata.s3.amazonaws.com/tess/public/mast/tess-s0070-1-3-cube.fits'; tc.X0, tc.X1, tc.Y0, tc.Y1 = 650, 770, 1110, 1455; tc.NT = 10730


def peak(): d = json.load(open(H / 'results/part-p/s0070_1_3.json')); return [p for p in d['peaks']['fwd'] if abs(p['x'] - 706.3187) < .01][0], d['tref']


tc.peak = peak


def horizons(a, b, center):
    import requests
    for k in range(6):
        r = requests.get('https://ssd.jpl.nasa.gov/api/horizons.api', params=dict(format='text', COMMAND="'-95'", OBJ_DATA="'NO'", MAKE_EPHEM="'YES'", EPHEM_TYPE="'VECTORS'", CENTER=f"'500@{center}'", START_TIME=f"'JD{a}'", STOP_TIME=f"'JD{b}'", STEP_SIZE="'1h'", VEC_TABLE="'1'", CSV_FORMAT="'YES'", REF_PLANE="'FRAME'", OUT_UNITS="'AU-D'"), timeout=60).text
        if '$$SOE' in r: return np.array([[float(l.split(',')[k]) for k in (0, 2, 3, 4)] for l in r.split('$$SOE')[1].split('$$EOE')[0].strip().split('\n')])
        time.sleep(3)


def spline(a, b, c):
    from scipy.interpolate import CubicSpline; f = Path(D) / f'h_{a}_{c}.npy'
    if not f.exists(): np.save(f, horizons(a, b, c))
    A = np.load(f); return CubicSpline(A[:, 0], A[:, 1:])


def path(t):
    from search import geom
    p, tref = peak(); s = spline(2460206.5, 2460235.5, 10); obs = lambda q: s(np.asarray(q) + 2457000.); T = geom.Tile(tc.wcs(), p['tx'] + 128, p['ty'] + 128, np.asarray(t), obs, tref); return T.path(p['delta'], p['va'], p['vb']) + [p['x'], p['y']]


tc.path = path


def look():
    from search import prf
    z = np.load(D + 'cube.npz'); c, t = z['c'], z['t']; p, _ = peak(); q = path(t); print('path ends', q[[0, -1]].round(1).tolist(), 'given', p['ends'], 'bins', len(t)); A = prf.model(70, 1, 3, 706, 1273); Q = tc.paths3(t); cc, K = tc.kern(Q, t, A); d, var = tc.clean(c); d = d.astype('f4'); np.savez(D + 'c70.npz', d=d, var=var); T = len(t); I = np.arange(T); W = {'all': slice(None), 'first half': I < T // 2, 'second half': I >= T // 2, 'odd hours': I % 2 == 1, 'even hours': I % 2 == 0}; W.update({f'part {k+1}/8': (I * 8 // T) == k for k in range(8)})
    m = mask(t); print('masked share', m.mean().round(3)); v2 = np.where(m, 1e12, var).astype('f4')
    for nm, v in (('plain', var), ('known asteroids V<20.5 masked', v2)):
        N, G = tc.sums(d, v, cc, K); print('==', nm, flush=True)
        for k, s in W.items(): print('  ', tc.summary(N, G, s, tag=k), flush=True)
        s = N[:, 26, 26] / np.sqrt(np.maximum(G[:, 26, 26], 1e-9)); o = np.argsort(s); k = np.ones(T, bool); n = T // 10; k[o[:n]] = k[o[-n:]] = False; print('   without best and worst tenth', tc.summary(N, G, k))
        if nm == 'plain': np.savez(D + 's70sums.npz', N=N, G=G, t=t); ns = tc.summary(N, G)['noise']
    b = T - 1 - I; cr, Kr = tc.kern([x[::-1] for x in Q], t, A); print('backwards', tc.summary(*tc.sums(d, var, cr, Kr)), flush=True)
    g = np.arange(-1.5, 1.51, .25); N, G = tc.fine(d, var, Q, t, A, g); w = tc.wcs(); out = []
    for n in (1, 3):
        for k in range(n): s = (I * n // T) == k; o, e, sn = tc.where_(N, G, g, s, ns); tm = t[s].mean(); P = path(np.array([tm]))[0]; r = w.all_pix2world([P + o], 0)[0]; print(f'{n}:{k+1} BTJD {tm:.4f} offset px {o.round(2)} +- {e.round(2)} S/N {sn:.1f} RA {r[0]:.5f} Dec {r[1]:.5f}', flush=True); out.append((n, tm, *r, *e, sn))
    np.save(D + 'p70.npy', out)
    picture(t)
    for npc in (2, 10): a, b = tc.clean(c, npc); print(npc, 'low-rank parts (information)', tc.summary(*tc.sums(a, b, cc, K)), flush=True)


def tracks():
    from scipy.interpolate import CubicSpline
    for o in json.load(open(H / 'known/s0070_c1_ccd3.json')):
        a = np.array(o.get('track') or [])
        if len(a) >= 4: s = CubicSpline(a[:, 0], a[:, 1:]); yield o, (lambda t, s=s, a=a: np.where(((t > a[0, 0] - .05) & (t < a[-1, 0] + .05))[:, None], s(t), np.nan)), True
        else: yield o, (lambda t, o=o: np.stack([o['x'] + o['vx'] * (t - o['btjd_mid']), o['y'] + o['vy'] * (t - o['btjd_mid'])], 1)), False


def mask(t, vmax=20.5):
    m = np.zeros((len(t), tc.Y1 - tc.Y0, tc.X1 - tc.X0), bool); v, u = np.mgrid[tc.Y0:tc.Y1, tc.X0:tc.X1]
    for o, f, tr in tracks():
        if o['V'] > vmax or not tr: continue
        s = f(t); r = 3 + max(0, 16 - o['V'])
        for k in np.where((s[:, 0] > tc.X0 - 9) & (s[:, 0] < tc.X1 + 9) & (s[:, 1] > tc.Y0 - 9) & (s[:, 1] < tc.Y1 + 9))[0]: m[k] |= np.hypot(u - s[k, 0], v - s[k, 1]) < r
    return m


def chain():
    t = np.arange(3208.4, 3233.9, 1 / 24); P = path(t); L = list(tracks()); print('listed', len(L), 'with track', sum(q[2] for q in L)); C = []; B = []; light = 0
    maps = {f'{a}->{b} {n}': (np.where((P[:, 0] >= 512 * a) & (P[:, 0] < 512 * a + 512), (P[:, 0] - 512 * a if n == 'shifted' else 511 - P[:, 0] + 512 * a) + 512 * b, np.nan), P[:, 1]) for a in range(4) for b in range(4) if a != b for n in ('shifted', 'mirrored')}; maps['whole CCD mirrored'] = (2047 - P[:, 0], P[:, 1])
    for o, f, tr in L:
        q = f(t); e = np.hypot(*(q - P).T); h = int(np.nansum(e < 2))
        if h: C.append((round(float(t[np.nanargmin(e)]), 1), o['name'], o['V'], round(float(np.nanmin(e)), 1), h, 'track' if tr else 'straight line')); light += 10**(-.4 * (o['V'] - 21.5)) * h
        if o['V'] < 16:
            sp = [int(np.nansum(np.hypot(q[:, 0] - X, q[:, 1] - Y) < 3)) for X, Y in maps.values()]; row = int(np.nansum(abs(q[:, 1] - P[:, 1]) < 3)); B.append((o['name'], o['V'], round(o['vx'], 1), round(o['vy'], 1), 'hours on a mirrored or shifted path', max(sp), 'hours in the same row', row))
    print('within 2 px:', len(C), 'hours', sum(c[4] for c in C), 'of', len(t), '; mean light as V', round(21.5 - 2.5 * np.log10(max(light / len(t), 1e-9)), 2)); [print('  ', c) for c in sorted(C)]; print('V < 16:'); [print('  ', b) for b in sorted(B, key=lambda b: b[1])]


def picture(t):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    z = np.load(D + 's70sums.npz'); N, G = z['N'], z['G']; I = np.arange(len(t)) * 8 // len(t); f, a = plt.subplots(2, 5, figsize=(12, 5.2)); a = a.ravel()
    for i, ax in enumerate(a[:9]): m = tc.score(N, G, slice(None) if i == 0 else I == i - 1)[0]; ax.imshow(m, origin='lower', extent=(-26.5, 26.5, -26.5, 26.5), cmap='gray', vmin=-4, vmax=14 if i == 0 else 8); ax.set_title('whole sector' if i == 0 else f'part {i} of 8', fontsize=9)
    a[9].plot(t, np.cumsum(N[:, 26, 26]) / G[:, 26, 26].sum()**.5); a[9].set_title('running S/N (formal)', fontsize=9); plt.tight_layout(); plt.savefig(H / 'survey-p/follow/P1/s70_check.png', dpi=80)


def orbit():
    import ground as g; from scipy.optimize import least_squares; from scipy.stats import chi2
    A = [(3563.56, 1.18207, 9.62236, 5.2), (3571.90, .61832, 9.40646, 3.6), (3580.29, .02475, 9.18809, 3.7)]; p7 = [q for q in np.load(D + 'p70.npy') if q[0] == 3]; R = [(q[1], q[2], q[3], 20.6 * np.hypot(.5 * (q[4] + q[5]), .1)) for q in p7] + [(a, b, c, np.hypot(d, 2.06)) for a, b, c, d in A]; R = np.array(R); Sp = {0: spline(2460206.5, 2460235.5, 0), 1: spline(2460557.5, 2460586.5, 0)}; O = []; T = []
    for bt, ra, de, _ in R:
        s = Sp[int(bt > 3400)]; n = np.array([np.cos(np.radians(de)) * np.cos(np.radians(ra)), np.cos(np.radians(de)) * np.sin(np.radians(ra)), np.sin(np.radians(de))]); jd = bt + 2457000.; jd = jd - s(jd) @ n / g.C; T.append(jd); O.append(s(jd))
    O, T = np.array(O), np.array(T); ra, de, sg = R[:, 1], R[:, 2], R[:, 3]; t0 = 2460400.5; g.T0 = t0
    def res(y): q = g.radec(y, t0, O, T); return np.r_[g.wrap(q[:, 0] - ra) * np.cos(np.radians(de)) / sg, (q[:, 1] - de) / sg] * 3600
    u = lambda k: np.array([np.cos(np.radians(de[k])) * np.cos(np.radians(ra[k])), np.cos(np.radians(de[k])) * np.sin(np.radians(ra[k])), np.sin(np.radians(de[k]))]); sc = np.r_[[.1] * 3, [1e-4] * 3]; best = []
    for d1 in (7., 8.5, 10., 12.):
        for d2 in (7., 8.5, 10., 12.):
            a, b = O[1] + d1 * u(1), O[4] + d2 * u(4); v = (b - a) / (T[4] - T[1]); y = np.r_[a + v * (t0 - T[1]), v]
            try: s = least_squares(lambda p: res(y + p * sc), np.zeros(6), x_scale='jac', max_nfev=60); best.append((2 * s.cost, y + s.x * sc))
            except Exception as e: print(repr(e)[:60])
    best.sort(key=lambda q: q[0]); print('starts, chi2:', [round(b[0], 1) for b in best]); c2, y = best[0]; nf = 2 * len(R) - 6; print('best chi2', round(c2, 2), 'for', nf, 'chance', chi2.sf(c2, nf).round(3), 'errors arcsec', sg.round(1)); print('residuals arcsec', (res(y) * np.r_[sg, sg]).round(1))
    J = least_squares(lambda p: res(y + p * sc), np.zeros(6), x_scale='jac', max_nfev=5); C = np.linalg.pinv(J.jac.T @ J.jac); rg = np.random.default_rng(2); L = np.linalg.cholesky(C + 1e-14 * np.eye(6)); x = J.x; lp = -J.cost; S = []; ac = 0
    for k in range(6000):                                 # Metropolis walk, so that curved errors are followed
        q = x + .9 * L @ rg.normal(size=6); l = -.5 * (res(y + q * sc)**2).sum()
        if np.log(rg.uniform()) < l - lp: x, lp = q, l; ac += 1
        if k > 500: S.append(g.elem(y + x * sc))
    S = np.array(S); print('walk accepted', ac / 6000, 'unbound share', np.mean(S[:, 1] >= 1)); E = g.elem(y)
    for n, i in zip(('a', 'e', 'i', 'node', 'q', 'r at JD 2460400.5'), range(6)): print(f'  {n}: {E[i]:.3f}, 95% {np.percentile(S[:, i], 2.5):.3f} to {np.percentile(S[:, i], 97.5):.3f}')


def plate():
    """WCS against Gaia stars (Harvard copy) in the rows read."""
    import requests; out = []; w = tc.wcs()
    for x, y in ((710, 1200), (710, 1370)):
        ra, de = w.all_pix2world([[x, y]], 0)[0]
        for k in range(5):
            r = requests.get(f'https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I/355/gaiadr3&-c={ra:.4f}{de:+.4f}&-c.rm=35&-out=RA_ICRS,DE_ICRS,pmRA,pmDE,RPmag&-out.max=50000&RPmag=%3C14.5', timeout=60).text; q = [l.split('\t') for l in r.splitlines() if l[:1].isdigit()]
            if len(q) > 3: break
            time.sleep(3)
        out += [[float(v) if v.strip() else 0. for v in l] for l in q]
    G = np.unique(np.array(out), axis=0); tc.gaia = lambda: G; tc.wcscheck()


if __name__ == '__main__': [getattr(tc, a, None)() if a in ('head', 'get') else globals()[a]() for a in sys.argv[1:]]
