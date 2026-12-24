"""ZTF difference images along a set of orbits (rule 1 in s32_1_2_815_1533.md).
  zt.py get LIST PLACES.pkl NAME          download the difference cutouts and PSFs (resumable), centred on the middle of the orbits
  zt.py run NAME ORBIT.pkl d0 d1 [--inject 22.2 22.5] [--look] [--site-tol 3] [--tag T] [--known DES]
        shifted places and injected sources; the target is only computed with --look
Images: search code tools/b/ztf_stack.py (matched filter with the PSF of each image), read from the cached raw cutouts, so that injected
sources go into the raw difference image."""
import run, sys, json, pickle, argparse, time, io, types, numpy as np
from concurrent.futures import ThreadPoolExecutor
from zs import D0, f, Z, known, orbit, known_cloud
from astropy.time import Time
from astropy.coordinates import EarthLocation
import astropy.units as u
from numba import njit
HALF, GRID, KEEP = 215, 22., 45.
RAW = D0 / 'raw'; RAW.mkdir(exist_ok=True); GET = Z.get


def cached(url, params=None, **k):
    """The download function of ztf_stack.py with a cache on disk; six connections at most (thread pool of the caller)."""
    fn = RAW / (url.rsplit('/', 1)[1] + ('' if params is None else '_%s' % params['size']))
    if not fn.exists():
        if sys.argv[1] == 'run': raise OSError('no difference image')
        for t in range(2):
            try: b = GET(url, params, **dict(k, tries=4)).content; break
            except Exception as e:
                if '404' in str(e) or t == 1: raise
                time.sleep(2 + t)
        fn.with_suffix('.tmp').write_bytes(b); fn.with_suffix('.tmp').rename(fn)
    return types.SimpleNamespace(content=fn.read_bytes())
Z.get = cached


@njit(fastmath=True, cache=True)
def best(psi, phi, E, N, dx, dy, tx, ty):
    """Highest S/N over orbits (E, N: images x orbits) and small moves (tx, ty) around the shift (dx, dy)."""
    n, M = E.shape; H = psi.shape[1] // 2; L = psi.shape[1]; v0 = -99.; j0 = 0; k0 = 0
    for j in range(M):
        for k in range(len(tx)):
            a = 0.; b = 0.
            for i in range(n):
                x = E[i, j] + dx + tx[k] + H; y = N[i, j] + dy + ty[k] + H; p = int(x); q = int(y)
                if x < 0 or y < 0 or p >= L - 1 or q >= L - 1: continue
                g = x - p; h = y - q; w1 = (1 - g) * (1 - h); w2 = g * (1 - h); w3 = (1 - g) * h; w4 = g * h
                a += w1 * psi[i, q, p] + w2 * psi[i, q, p + 1] + w3 * psi[i, q + 1, p] + w4 * psi[i, q + 1, p + 1]; b += w1 * phi[i, q, p] + w2 * phi[i, q, p + 1] + w3 * phi[i, q + 1, p] + w4 * phi[i, q + 1, p + 1]
            v = a / np.sqrt(b) if b > 0 else -99.
            if v > v0: v0 = v; j0 = j; k0 = k
    return v0, j0, k0


def images(rows, inj=None, log=True):
    """psi, phi for all usable images after the cuts of rule 1. inj: (mag, offsets [sources, 2, images])."""
    def one(i):
        r = rows[i]
        try: a, b = Z.load(r, r['ra'], r['dec'], HALF, None if inj is None else (inj[0], inj[1][:, :, i]))
        except Exception as e: return str(e)[:60]
        s = a / np.sqrt(np.maximum(b, 1e-12)); g = b > .3 * np.median(b[b > 0]) if (b > 0).any() else b > 0
        if g.mean() < .3: return 'mostly blank'
        n = 1.48 * np.median(np.abs(s[g]))
        if not .6 < n < 1.6: return f'noise scale {n:.2f}'
        m = np.abs(s) > 4.5 * n; return np.where(m, 0, a / n**2).astype('f4'), np.where(m, 0, b / n**2).astype('f4')
    with ThreadPoolExecutor(2) as p: R = list(p.map(one, range(len(rows))))
    ok = [i for i, q in enumerate(R) if not isinstance(q, str)]; psi, phi = np.array([R[i][0] for i in ok]), np.array([R[i][1] for i in ok]); w = np.array([np.median(q[q > 0]) * (q > 0).mean() for q in phi]); ni = np.array([int(rows[i]['mjd']) for i in ok]); c = np.ones(len(ok))
    for _ in range(20):
        t = w * c; c *= np.minimum(1, .1 * t.sum() / t); t = w * c; c *= np.array([min(1, .2 * t.sum() / t[ni == k].sum()) for k in ni])
    psi *= c[:, None, None].astype('f4'); phi *= c[:, None, None].astype('f4'); return psi, phi, ok, [(rows[i]['image'][4:18], q) for i, q in enumerate(R) if isinstance(q, str)]


def tracks(S, p, rows):
    """Offsets (arcsec, images x orbits) from the centre of each cutout."""
    q = orbit.pack(S['frame'], p, np.zeros(len(p))); t = Time([r['t'] for r in rows], format='mjd', scale='utc'); jd = t.tdb.jd; O = orbit.Orbits(q['bary'], q['jd'], min(jd.min(), q['jd'].min()) - 12, max(jd.max(), q['jd'].max()) + 12, h=4.); s = f.SITE['ztf']
    ob = ((known.eph()[0, 3].compute(jd) + known.eph()[3, 399].compute(jd)) / known.AU).T + EarthLocation.from_geodetic(s[0] * u.deg, s[1] * u.deg, s[2] * u.m).get_gcrs_posvel(t)[0].xyz.to_value(u.au).T
    E, N = zip(*[f.offsets(O.seen(j, o)[0], r['ra'], r['dec']) for j, o, r in zip(jd, ob, rows)]); return np.array(E), np.array(N)


def moves(R, st=1.5): k = np.arange(-int(R / st), int(R / st) + 1) * st; return tuple(np.array([(x, y) for x in k for y in k if x * x + y * y <= R * R + 1e-6]).T)


def main():
    if sys.argv[1] == 'get':
        L = json.load(open(D0 / sys.argv[2])); S = pickle.load(open(D0 / sys.argv[3], 'rb'))[1]
        if len(sys.argv) > 5: S = known_cloud(S, sys.argv[5])
        d = [r['day'] for r in L]; C = f.Cloud(S, 500, min(d) - 30, max(d) + 30)
        for r in L: r['t'] = r['mjd'] + r['exptime'] / 2 / 86400; r['ra'], r['dec'], _, _ = C.middle(r['t'], 'ztf')
        json.dump(L, open(D0 / f'rows_{sys.argv[4]}.json', 'w')); T0 = time.time(); bad = {}
        def one(r):
            try: Z.load(r, r['ra'], r['dec'], HALF)
            except Exception as e: bad[r['image']] = str(e)[:80]
        with ThreadPoolExecutor(6) as p:
            for i, _ in enumerate(p.map(one, L)):
                if i % 10 == 9: print(i + 1, 'of', len(L), round(time.time() - T0), 's', flush=True)
        print('done', len(L), 'not usable', bad); return
    a = argparse.ArgumentParser(); a.add_argument('run'); a.add_argument('name'); a.add_argument('orbit'); a.add_argument('d0', type=float); a.add_argument('d1', type=float); a.add_argument('--inject', type=float, nargs='*', default=[]); a.add_argument('--look', action='store_true'); a.add_argument('--tol', type=float, default=3.); a.add_argument('--tag', default=''); a.add_argument('--known'); a.add_argument('--thin', type=float, default=1.); a = a.parse_args(); T0 = time.time()
    rows = [r for r in json.load(open(D0 / f'rows_{a.name}.json')) if a.d0 <= r['day'] <= a.d1]; S = pickle.load(open(D0 / a.orbit, 'rb'))[1]
    if a.known: S = known_cloud(S, a.known)
    ch = np.unique(S['chain'], axis=0); rng = np.random.default_rng(5); ch = ch[rng.permutation(len(ch))][:14600]; E, N = tracks(S, ch, rows); Ei, Ni = E[:, :600], N[:, :600]; E, N = E[:, 600:], N[:, 600:]; k = np.unique(np.rint(np.r_[E, N].T / a.thin), axis=0, return_index=True)[1]
    if len(k) > 1500:                    # leaves one orbit per neighbourhood: farthest-point choice
        X = np.r_[E, N].T.astype('f4') / np.sqrt(len(E)); d = np.full(len(X), 1e9); k = [0]
        for _ in range(1500): d = np.minimum(d, ((X - X[k[-1]])**2).sum(1)); k.append(int(d.argmax())) if d.max() > .5 else None
        k = np.unique(k)
    E, N = np.ascontiguousarray(E[:, k]), np.ascontiguousarray(N[:, k]); R = float(np.percentile(np.abs(np.r_[E, N]), 99.5)); lim = HALF - R - a.tol - 3; m = int(lim // GRID); G = np.array([(x * GRID, y * GRID) for x in range(-m, m + 1) for y in range(-m, m + 1) if np.hypot(x, y) * GRID >= KEEP]); tx, ty = moves(a.tol)
    psi, phi, ok, why = images(rows); E, N, Ei, Ni = E[ok], N[ok], Ei[ok], Ni[ok]; n = len(ok); B = lambda P, F, o: best(P, F, E, N, float(o[0]), float(o[1]), tx, ty)
    c = np.array([B(psi, phi, o)[0] for o in G]); pv = lambda v: float((1 + (c >= v).sum()) / (1 + len(c))); w = np.median(phi, axis=(1, 2)); fl = np.array([rows[i]['filt'] for i in ok])
    out = dict(window=[a.d0, a.d1], orbit=a.orbit, listed=len(rows), used=n, filters={k: int((fl == k).sum()) for k in sorted(set(fl))}, nights=len({int(rows[i]['mjd']) for i in ok}), orbits=E.shape[1], spread=round(R, 1), places=len(c), median=round(float(np.median(c)), 2), top=np.sort(c)[-3:].round(2).tolist(), depth5=round(float(25 - 2.5 * np.log10(5 / np.sqrt(w.sum()))), 2), dropped=why); print(json.dumps(out), round(time.time() - T0), 's', flush=True); out['injected'] = {}
    for mag in a.inject:                 # one source at every shifted place, in the raw images
        j = rng.integers(Ei.shape[1], size=len(G)); d = rng.uniform(-.75, .75, (len(G), 2)); FE, FN = np.full((len(G), len(rows)), 1e4), np.full((len(G), len(rows)), 1e4); FE[:, ok], FN[:, ok] = (Ei[:, j] + G[:, 0] + d[:, 0]).T, (Ni[:, j] + G[:, 1] + d[:, 1]).T; P, F, ok2, _ = images(rows, (mag, np.stack([FE, FN], 1)))
        if ok2 != ok: print('  other images dropped with sources in', len(ok2)); q = [ok2.index(i) for i in ok if i in ok2]
        z = []; e0 = E, N
        if ok2 != ok: s = [ok.index(i) for i in ok2 if i in ok]; P, F = P[q], F[q]; EE, NN = np.ascontiguousarray(E[s]), np.ascontiguousarray(N[s])
        else: EE, NN = E, N
        for o in G: z.append(best(P, F, EE, NN, float(o[0]), float(o[1]), tx, ty)[0])
        z = np.array(z); out['injected'][mag] = dict(median_sn=round(float(np.median(z)), 1), found=round(float(np.mean([pv(v) < .01 for v in z])), 2)); print('  injected r', mag, out['injected'][mag], round(time.time() - T0), 's', flush=True)
    if a.look:
        v, j, k = B(psi, phi, (0., 0.)); x, y = E[:, j] + tx[k], N[:, j] + ty[k]; H = HALF; X, Y = np.rint(x).astype(int) + H, np.rint(y).astype(int) + H; i = np.arange(n); p, q = psi[i, Y, X], phi[i, Y, X]; zp = dict(zg=.5, zr=0., zi=-.2)
        out.update(sn=round(v, 2), p=round(pv(v), 4), move=[float(tx[k]), float(ty[k])], r=round(float(25 - 2.5 * np.log10(max(p.sum() / q.sum(), 1e-6))), 2), positive=round(float((p[q > 0] > 0).mean()), 2), largest_weight=round(float(q.max() / q.sum()), 3), best_single=round(float((p / np.sqrt(np.maximum(q, 1e-9))).max()), 1), bands={b: [int((fl == b).sum()), round(float(25 + zp[b] - 2.5 * np.log10(max(p[fl == b].sum() / q[fl == b].sum(), 1e-6))), 2), round(float(p[fl == b].sum() / np.sqrt(q[fl == b].sum())), 1)] for b in sorted(set(fl))})
        if a.known:
            tE, tN = tracks_true(S, [rows[s] for s in ok]); out['miss_arcsec'] = round(float(np.average(np.hypot(tE - x, tN - y), weights=w)), 1)
        out['track'] = [[rows[s]['image'], round(rows[s]['t'], 6), round(float(rows[s]['ra'] + x_ / 3600 / np.cos(np.radians(rows[s]['dec']))), 6), round(float(rows[s]['dec'] + y_ / 3600), 6), round(float(p_ / np.sqrt(max(q_, 1e-9))), 2), round(float(q_ / q.sum()), 4)] for s, x_, y_, p_, q_ in zip(ok, x, y, p, q)]; print('TARGET', json.dumps({k: v for k, v in out.items() if k not in ('track', 'dropped')}), flush=True)
    out['shifted'] = np.sort(c).round(2).tolist(); (D0 / f"zt_{a.name}_{a.d0:g}_{a.d1:g}{'' if a.look else '_blind'}{a.tag}.json").write_text(json.dumps(out)); print(round(time.time() - T0), 's')


def tracks_true(S, rows):
    q = S['true']; T = Time([r['t'] for r in rows], format='mjd', scale='utc'); jd = T.tdb.jd; O = orbit.Orbits(q['bary'], q['jd'], min(jd.min(), q['jd'].min()) - 12, max(jd.max(), q['jd'].max()) + 12, h=4.); s = f.SITE['ztf']; ob = ((known.eph()[0, 3].compute(jd) + known.eph()[3, 399].compute(jd)) / known.AU).T + EarthLocation.from_geodetic(s[0] * u.deg, s[1] * u.deg, s[2] * u.m).get_gcrs_posvel(T)[0].xyz.to_value(u.au).T
    return np.array([[v[0] for v in f.offsets(O.seen(j, o)[0], r['ra'], r['dec'])] for j, o, r in zip(jd, ob, rows)]).T


if __name__ == '__main__': main()
