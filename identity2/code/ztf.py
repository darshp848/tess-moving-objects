"""ZTF test of RULES-A13.  ztf.py list|cut NAME SEASON ;  ztf.py test NAME"""
import sys, json, os, csv, io, time, warnings, numpy as np, requests, core
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from numba import njit, prange
SES = requests.Session(); W = core.DL.parent / 'work/ztf'; HALF = 260; warnings.filterwarnings('ignore')
def cloud(nm): z = np.load(W / f'{nm}_cloud.npz'); return {k: z[k] for k in z.files}
@njit(parallel=True, cache=True)
def states(P, F, o0):
    out = np.empty((len(P), 6))
    for i in prange(len(P)): out[i] = core.tostate(P[i], F, o0)
    return out
@njit(parallel=True, cache=True)
def seen(X, t0, t, ob, P, M, c, e, n):
    """Offsets E, N (arcsec) of every orbit from the centres c (unit vectors with their east and north)."""
    o = np.empty((len(X), len(t), 2), np.float32)
    for i in prange(len(X)):
        D = core.look(X[i], t0, t, ob, P, M)
        for k in range(len(t)): z = D[k] @ c[k]; o[i, k, 0] = (D[k] @ e[k]) / z * 206264.806; o[i, k, 1] = (D[k] @ n[k]) / z * 206264.806
    return o
def centre(C, mjd):
    jd = np.atleast_1d(mjd) + 2400000.5; X = states(C.get('best', C['P'][:1]), C['F'], C['o0']); D = core.look(X[0], float(C['t0']), core.utc2tdb(jd), core.ground(jd, 'I41'), core.P, core.MASS); D /= np.linalg.norm(D, axis=1)[:, None]; return np.degrees(np.arctan2(D[:, 1], D[:, 0])) % 360, np.degrees(np.arcsin(D[:, 2]))
WIN = {'1': (0, [(-45, 45)]), '2': (1, [(-45, 45)]), '3a': (0, [(-130, -45), (45, 130)]), '3b': (0, [(200, 480)]), '3c': (1, [(-130, -45), (45, 130)])}
def lister(nm, s):
    s = str(s); C = cloud(nm); mid = C['mid'][WIN[s][0]] - 2400000.5; R = {}; bad = []
    def one(d):
        ra, de = centre(C, mid + d); q = dict(POS=f'{ra[0]:.5f},{de[0]:.5f}', ct='csv', WHERE=f'obsjd>{mid + d - 4 + 2400000.5:.4f} AND obsjd<{mid + d + 4 + 2400000.5:.4f}')
        c = W / f'q_{nm}_{s}_{d:.0f}.csv'
        if c.exists(): return d, list(csv.DictReader(io.StringIO(c.read_text())))
        for k in range(60):                                  # the service drops many connections: be patient, keep what arrived
            try:
                r = SES.get('https://irsa.ipac.caltech.edu/ibe/search/ztf/products/sci', params=q, timeout=(10, 90), headers={'User-Agent': 'research-client'})
                if r.ok and 'obsjd' in r.text: c.write_text(r.text); return d, list(csv.DictReader(io.StringIO(r.text)))
            except requests.RequestException: pass
            time.sleep(3)
        return d, None
    with ThreadPoolExecutor(4) as p:
        for d, L in p.map(one, np.concatenate([np.arange(a + 4, b + 4, 8.) for a, b in WIN[s][1]])):
            if L is None: bad.append(float(d)); continue
            for x in L:
                j = float(x['obsjd']) - 2400000.5
                if any(a <= j - mid <= b for a, b in WIN[s][1]) and int(x['infobits']) < 33554432: im = f"ztf_{x['filefracday']}_{int(x['field']):06d}_{x['filtercode']}_c{int(x['ccdid']):02d}_o_q{x['qid']}_sciimg.fits"; R[im] = dict(image=im, mjd=j, day=j - mid, filt=x['filtercode'], exptime=float(x['exptime']), maglim=float(x['maglimit']))
    g = {}; [g.setdefault((int(r['mjd']), r['filt']), []).append(r) for r in R.values() if r['maglim'] > 20]; rows = sorted((r for v in g.values() for r in sorted(v, key=lambda r: -r['maglim'])[:8]), key=lambda r: r['mjd'])
    json.dump(dict(rows=rows, listed=len(R), no_answer=bad), open(W / f'{nm}_{s}_list.json', 'w')); print(nm, s, 'listed', len(R), 'kept', len(rows), {f: sum(r['filt'] == f for r in rows) for f in ('zg', 'zr', 'zi')}, 'nights', len({int(r['mjd']) for r in rows}), 'no answer', bad)
def cut(nm, s, secs=100):
    sys.path.insert(0, str(core.DL.parent / 'linker/tools/b')); import ztf_stack as Z
    C = cloud(nm); g = W / f'{nm}_frozen.npz'
    g = W / f'{nm}_frozen13.npz' if s == '3b' else g
    if str(s)[0] == '3': C['best'] = np.load(g)['p'][:1]           # cut around the frozen orbit
    rows = json.load(open(W / f'{nm}_{s}_list.json'))['rows']; d = W / f'{nm}_{s}'; d.mkdir(exist_ok=True); t0 = time.time(); todo = [r for r in rows if not (d / (r['image'] + '.npz')).exists()]
    def one(r):
        if time.time() - t0 > secs: return 0
        t = r['mjd'] + r['exptime'] / 2 / 86400; ra, de = centre(C, t); f = d / (r['image'] + '.npz')
        try: a, b = Z.load(r, ra[0], de[0], HALF)
        except Exception as e:
            net = isinstance(e, (requests.RequestException, OSError)) or 'irsa.ipac' in repr(e) or 'HTTP' in repr(e)
            if net and '404' not in repr(e) and 'HTTP 500' not in repr(e): return 0
            np.savez(f, bad=repr(e)[:200]); return 1
        z = a / np.sqrt(np.maximum(b, 1e-12)); g = b > .3 * np.median(b[b > 0]) if (b > 0).any() else b > 0
        if g.mean() < .3: np.savez(f, bad='mostly empty'); return 1
        n = 1.48 * np.median(np.abs(z[g])); m = np.abs(z) > 5 * n
        if not 1 / 1.6 < n < 1.6: np.savez(f, bad=f'noise {n:.2f}'); return 1
        np.savez(f, psi=np.where(m, 0, a / n**2).astype('f4'), phi=np.where(m, 0, b / n**2).astype('f4'), t=t, ra=ra[0], de=de[0], n=n); return 1
    with ThreadPoolExecutor(int(os.environ.get('NCUT', 2))) as p: k = sum(p.map(one, todo))
    left = sum(not (d / (r['image'] + '.npz')).exists() for r in rows); print(nm, s, 'done now', k, 'left', left, flush=True); return left
def loadcut(nm, s):
    rows = json.load(open(W / f'{nm}_{s}_list.json'))['rows']; Q = []; bad = {}
    for r in rows:
        f = W / f'{nm}_{s}' / (r['image'] + '.npz')
        if not f.exists(): bad['missing'] = bad.get('missing', 0) + 1; continue
        z = np.load(f)
        if 'bad' in z.files: k = str(z['bad'])[:40]; bad[k] = bad.get(k, 0) + 1; continue
        Q.append((r, z['psi'], z['phi'], float(z['t']), float(z['ra']), float(z['de'])))
    psi, phi = np.array([q[1] for q in Q]), np.array([q[2] for q in Q]); w = np.median(phi, (1, 2))
    for _ in range(50):                                     # no image over 15% of the weight
        c = np.minimum(1, .15 * w.sum() / w); w = w * c; psi *= c[:, None, None]; phi *= c[:, None, None]
        if (c > .999).all(): break
    t = np.array([q[3] for q in Q]) + 2400000.5; u = core.unit(np.array([q[4] for q in Q]), np.array([q[5] for q in Q])); S = core.Set(core.utc2tdb(t), core.ground(t, 'I41'), u, np.ones(len(t))); return dict(rows=[q[0] for q in Q], psi=psi, phi=phi, S=S, bad=bad)
def tracks(C, P, D): S = D['S']; return seen(states(P, C['F'], C['o0']), float(C['t0']), S.t, S.obs, core.P, core.MASS, S.u, S.E, S.N)
@njit(cache=True, fastmath=True)
def one_sn(T, psi, phi, sx, sy):
    a = 0.; b = 0.; H = psi.shape[1] // 2; m = psi.shape[1] - 1
    for k in range(T.shape[0]):
        x = T[k, 0] + sx + H; y = T[k, 1] + sy + H; i = int(x); j = int(y)
        if x < 0 or y < 0 or i >= m or j >= m: continue
        f = x - i; g = y - j; p = (1 - g) * (1 - f); q = (1 - g) * f; r = g * (1 - f); s = g * f
        a += p * psi[k, j, i] + q * psi[k, j, i + 1] + r * psi[k, j + 1, i] + s * psi[k, j + 1, i + 1]; b += p * phi[k, j, i] + q * phi[k, j, i + 1] + r * phi[k, j + 1, i] + s * phi[k, j + 1, i + 1]
    return a / np.sqrt(b) if b > 0 else -9.
@njit(cache=True, fastmath=True)
def search(T, psi, phi, sx, sy, refine, seed):
    """Best S/N over the orbits; then 6 rounds of 60 random steps for the best 20. Returns S/N, orbit index, steps taken as pairs."""
    n = len(T); z = np.empty(n)
    for i in range(n): z[i] = one_sn(T[i], psi, phi, sx, sy)
    k = np.argsort(-z)[:20]; best = z[k[0]]; bt = T[k[0]].copy(); lin = np.zeros((20, 0))
    if not refine: return best, bt
    np.random.seed(seed)
    for q in k:
        cur = T[q].copy(); cz = z[q]
        for s in (.5, .3, .2, .1, .06, .03):
            for _ in range(60):
                i, j = np.random.randint(n), np.random.randint(n); y = cur + np.float32(s) * (T[i] - T[j]); v = one_sn(y, psi, phi, sx, sy)
                if v > cz: cz = v; cur = y
        if cz > best: best = cz; bt = cur
    return best, bt
@njit(parallel=True, cache=True)
def shifted(T, psi, phi, sh, refine):
    out = np.empty(len(sh))
    for i in prange(len(sh)): out[i] = search(T, psi, phi, sh[i, 0], sh[i, 1], refine, i)[0]
    return out
def shifts(n, seed): g = np.random.default_rng(seed); r = np.sqrt(g.uniform(25**2, 170**2, n)); a = g.uniform(0, 2 * np.pi, n); return np.stack([r * np.cos(a), r * np.sin(a)], 1)
def posterior(C, D, n=400, seed=3, start=None, prior=None):
    """400 orbits with weight exp(z^2/2) x TESS prior: ensemble sampling with exact orbits; D is one season or a list."""
    D = D if isinstance(D, list) else [D]; P = C['P'] if start is None else start; mu, Q = (P.mean(0), np.cov(P.T)) if prior is None else prior; L = np.linalg.cholesky(Q); g = np.random.default_rng(seed)
    def lp(X):
        p = mu + X @ L.T; a = np.zeros(len(X)); b = np.zeros(len(X))
        for d in D: q = sums(tracks(C, p, d), d['psi'], d['phi']); a += q[0]; b += q[1]
        z = a / np.sqrt(np.maximum(b, 1e-9)); return np.maximum(z, 0)**2 / 2 - (X**2).sum(1) / 2, z
    X = np.linalg.solve(L, (P - mu).T).T; l, z = lp(X); k = np.argsort(-l)[:100]; X, l, z = X[k], l[k], z[k]; keep = []
    for s in range(900):
        i, j = g.integers(100, size=100), g.integers(100, size=100); Y = X + g.choice([1., .6, .3], 100)[:, None] * (X[i] - X[j]) + g.normal(size=X.shape) * .003; nl, nz = lp(Y); y = np.log(g.random(100)) < nl - l; X[y], l[y], z[y] = Y[y], nl[y], nz[y]
        if s < 400 and s % 25 == 24: b = np.where(l < l.max() - 15)[0]; q = np.argsort(-l)[:25]; X[b] = X[g.choice(q, len(b))]; l[b], z[b] = lp(X[b]) if len(b) else (l[b], z[b])
        if s >= 500 and s % 10 == 0: keep.append(np.c_[X, l, z])
    K = np.concatenate(keep); b = K[:, 6].argmax(); q = g.choice(len(K), n - 1, replace=False); K = K[np.r_[b, q]]; return mu + K[:, :6] @ L.T, K[:, 7]
@njit(parallel=True, cache=True)
def sums(T, psi, phi):
    a = np.zeros(len(T)); b = np.zeros(len(T)); H = psi.shape[1] // 2; m = psi.shape[1] - 1
    for o in prange(len(T)):
        for k in range(T.shape[1]):
            x = T[o, k, 0] + H; y = T[o, k, 1] + H; i = int(x); j = int(y)
            if x < 0 or y < 0 or i >= m or j >= m: continue
            f = x - i; g = y - j; p = (1 - g) * (1 - f); q = (1 - g) * f; r = g * (1 - f); s = g * f
            a[o] += p * psi[k, j, i] + q * psi[k, j, i + 1] + r * psi[k, j + 1, i] + s * psi[k, j + 1, i + 1]; b[o] += p * phi[k, j, i] + q * phi[k, j, i + 1] + r * phi[k, j + 1, i] + s * phi[k, j + 1, i + 1]
    return a, b
def mags(C, p, D):
    T = tracks(C, p[None], D); o = {}
    for f in ('zg', 'zr', 'zi'):
        m = np.array([r['filt'] == f for r in D['rows']])
        if m.any(): a, b = sums(T[:, m], D['psi'][m], D['phi'][m]); o[f] = [int(m.sum()), round(float(a[0] / np.sqrt(b[0])), 1), round(float(25 + dict(zg=.5, zr=0., zi=-.2)[f] - 2.5 * np.log10(max(a[0] / b[0], 1e-6))), 2)]
    a, b = sums(T, D['psi'], D['phi']); o['expected_sn'] = {m: round(float(10**(.4 * (25 - m)) * np.sqrt(b[0])), 1) for m in (22., 22.5)}; return o
def test(nm, order=(1, 2), n=2000):
    for s in order:
        if loadcut(nm, s)['bad'].get('missing'): raise SystemExit(f'images of season {s} still missing: no test')
    t0 = time.time(); C = cloud(nm); A, B = (loadcut(nm, s) for s in order); R = dict(name=nm, order=order, images=[len(A['rows']), len(B['rows'])], dropped=[A['bad'], B['bad']]); T = tracks(C, C['P'], A); z, _ = search(T, A['psi'], A['phi'], 0., 0., True, 99991); sh = shifted(T, A['psi'], A['phi'], shifts(n, 11), True)
    R['fit'] = dict(sn=round(float(z), 2), shifted_median=round(float(np.median(sh)), 2), shifted_max=round(float(sh.max()), 2), as_good=int((sh >= z).sum()), of=n); R['fit']['passes'] = bool(z >= 7 and (sh >= z).sum() < n * .005); print(R, round(time.time() - t0), 's', flush=True)
    p, zz = posterior(C, A); np.savez(W / f'{nm}_frozen.npz', p=p, z=zz) if order == (1, 2) else None; Tb = tracks(C, p, B); w = np.ptp(Tb, 0); v, _ = search(Tb, B['psi'], B['phi'], 0., 0., False, 0); s2 = shifted(Tb, B['psi'], B['phi'], shifts(n, 12), False)
    R['best_in_posterior'] = round(float(zz[0]), 2); R['predict'] = dict(sn=round(float(v), 2), best_orbit_only=round(float(one_sn(Tb[0], B['psi'], B['phi'], 0., 0.)), 2), shifted_median=round(float(np.median(s2)), 2), shifted_max=round(float(s2.max()), 2), as_good=int((s2 >= v).sum()), of=n, bundle_width_arcsec=w.max(0).round(1).tolist()); R['predict']['passes'] = bool(v >= 5 and (s2 >= v).sum() < n * .005); R['mags'] = [mags(C, p[0], A), mags(C, p[0], B)]
    R['elements'] = {k: round(float(x), 3) for k, x in core.elements(core.tostate(p[0], C['F'], C['o0']), float(C['t0'])).items()}; R['seconds'] = round(time.time() - t0); print(json.dumps(R), flush=True); json.dump(R, open(W / f"{nm}_test_{''.join(map(str, order))}.json", 'w'), indent=1); return R
def predict(nm, s, n=2000, prior='frozen', seed=21):
    """Frozen orbits against window 3a or 3b."""
    C = cloud(nm); f = np.load(W / f'{nm}_{prior}.npz')['p']; D = loadcut(nm, s);
    if D['bad'].get('missing'): raise SystemExit(f"{D['bad']['missing']} images still missing: no test on part of a window")
    T = tracks(C, f, D); w = np.ptp(T, 0); day = np.array([r['day'] for r in D['rows']]); v, _ = search(T, D['psi'], D['phi'], 0., 0., False, 0); s2 = shifted(T, D['psi'], D['phi'], shifts(n, seed), False)
    R = dict(name=nm, window=s, prior=prior, images=len(day), dropped=D['bad'], days=[round(float(day.min())), round(float(day.max()))], bundle_width_arcsec=w.max(0).round(1).tolist(), sn=round(float(v), 2), best_orbit_only=round(float(one_sn(T[0], D['psi'], D['phi'], 0., 0.)), 2), shifted_median=round(float(np.median(s2)), 2), shifted_max=round(float(s2.max()), 2), as_good=int((s2 >= v).sum()), of=n); R['passes'] = bool(v >= 5 and R['as_good'] < n * .005); a, b = sums(T, D['psi'], D['phi']); k = int((a / np.sqrt(b)).argmax()); R['mags_of_best'] = mags(C, f[k], D); print(json.dumps(R)); json.dump(R, open(W / f'{nm}_predict_{s}.json', 'w'), indent=1)
def refit(nm, seasons, out):
    """Draw the orbits again from several windows together; prior from the TESS lines."""
    C = cloud(nm); f = np.load(W / f'{nm}_frozen.npz')['p']; D = [loadcut(nm, s) for s in seasons]; C['P'] = C['P'].copy(); m, Q = C['P'].mean(0), np.cov(C['P'].T); p, z = posterior(C, D, start=f, prior=(m, Q)); np.savez(W / f'{nm}_{out}.npz', p=p, z=z); e = [core.elements(core.tostate(q, C['F'], C['o0']), float(C['t0'])) for q in p]
    R = dict(seasons=seasons, images=[len(d['rows']) for d in D], best_sn=round(float(z[0]), 2), elements={k: [round(float(e[0][k]), 4), round(float(np.std([x[k] for x in e])), 4)] for k in e[0]}, state=core.tostate(p[0], C['F'], C['o0']).tolist(), epoch=float(C['t0']), mags=[mags(C, p[0], d) for d in D]); print(json.dumps(R)); json.dump(R, open(W / f'{nm}_{out}.json', 'w'), indent=1)
if __name__ == '__main__':
    k, nm = sys.argv[1:3]
    if k == 'list': [lister(nm, s) for s in (sys.argv[3:] or ('1', '2'))]
    if k == 'cut': cut(nm, sys.argv[3], float(sys.argv[4]) if len(sys.argv) > 4 else 100)
    if k == 'predict': predict(nm, sys.argv[3], prior=sys.argv[4] if len(sys.argv) > 4 else 'frozen')
    if k == 'freeze':                                           # orbits from one season alone
        C = cloud(nm); p, z = posterior(C, loadcut(nm, int(sys.argv[3]))); np.savez(W / f'{nm}_frozen.npz', p=p, z=z); print('best', z[0])
    if k == 'refit': refit(nm, sys.argv[4:], sys.argv[3])
    if k == 'test': test(nm, tuple(map(int, sys.argv[3])) if len(sys.argv) > 3 else (1, 2))
