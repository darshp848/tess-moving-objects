"""ZTF difference-image stack along the TESS orbit cloud, with cached cutouts, any window, any region size.
Same image checks and same rule as search.followup.ztf_stack. Extra: control clouds around known objects (same shape as the
cloud of the peak, true orbit at a random place inside it), more control regions, a list of windows.
  python zs.py OUT NAME d0 d1 [--inject 21.3 21.6 ..] [--known DES] [--blind]    --blind: do not print the S/N at the target
"""
import sys, os, json, pickle, argparse, time
sys.path[:0] = ['/home/user/fu', '/home/user/fu/tools/b']
import numpy as np
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from astropy.time import Time
from search import followup as f, known, orbit
import ztf_stack as Z, numba
numba.set_num_threads(1)
D0 = Path('/home/user/data/fu/s0007_1_3_slow_1666_1976')


def state(des, jd):
    """JPL Horizons barycentric ICRF state (au, au/day) at jd TDB."""
    import requests
    q = dict(format='text', COMMAND=f"'DES={des};'", OBJ_DATA="'NO'", MAKE_EPHEM="'YES'", EPHEM_TYPE="'VECTORS'", CENTER="'500@0'", TLIST=f"'{jd:.6f}'", REF_PLANE="'FRAME'", REF_SYSTEM="'ICRF'", OUT_UNITS="'AU-D'", VEC_TABLE="'2'", CSV_FORMAT="'YES'")
    t = requests.get('https://ssd.jpl.nasa.gov/api/horizons.api', params=q, timeout=60).text
    return np.array([float(v) for v in t.split('$$SOE')[1].split('$$EOE')[0].split(',')[2:8]])


def known_cloud(S, des, seed=0):
    """The peak's cloud moved onto a known object: chain differences added to its true parameters."""
    fr = S['frame']; T = 2457000 + fr['t0']; b = state(des, T); s, sv = [z[0] for z in known.sun_state(T)]; R0, V0 = fr['R0'], fr['V0']
    for _ in range(4):                       # state when the light left
        X = b[:3] - s - R0; dl = np.linalg.norm(X); b1 = state(des, T - dl / orbit.C); s, sv = [z[0] for z in known.sun_state(T - dl / orbit.C)]; b = b1; X = b[:3] - s - R0
        if abs(np.linalg.norm(X) - dl) < 1e-5: break
    n = X / np.linalg.norm(X); e = np.cross([0, 0, 1.], n); e /= np.linalg.norm(e); q = np.cross(n, e); W = (b[3:] - sv - V0) / np.linalg.norm(X); true = np.array([0, 0, W @ e, W @ q, np.log(np.linalg.norm(X)), W @ n])
    ch = S['chain']; r = np.random.default_rng(seed); z0 = np.median(ch, 0); k = r.integers(len(ch)); g = dict(fr, n=n, e=e, q=q)
    c = ch - ch[k] + true; M = orbit.Model.__new__(orbit.Model); M.__dict__.update(g); X, V = M.state(c); ok = (V * V).sum(1) < 2 * orbit.GM / np.linalg.norm(X, axis=1); print('known', des, 'delta', round(float(np.exp(true[4])), 2), 'share bound', ok.mean().round(2)); S2 = dict(S, frame=g, chain=c[ok], chain_z=S['chain_z'][ok]); P = orbit.pack(g, true[None], np.zeros(1)); S2['true'] = P; return S2


def true_xy(S2, rows, site='ztf'):
    q = S2['true']; O = orbit.Orbits(q['bary'], q['jd'], S2['t0'] + 2457000 - 80, S2['t0'] + 2457000 + 80, h=2.); C = f.Cloud.__new__(f.Cloud); C.O = O; C.T0 = 2457000 + S2['t0']
    return np.array([[v[0] for v in f.offsets(C.at(r['t'], site), r['ra'], r['dec'])] for r in rows])


def prep(C, rows, INN, maxpad, cache, log=print):
    z = []
    for r in rows:
        t = r['mjd'] + r['exptime'] / 2 / 86400; U = C.at(t, 'ztf'); m = np.median(U, 1); ra, de = [float(v) for v in known.unit2sky(m / np.linalg.norm(m))]; E, N = f.offsets(U, ra, de); z.append(dict(r, t=t, ra=ra, dec=de, E=E, N=N))
    pad = int(max(np.abs(np.r_[r['E'], r['N']]).max() for r in z)) + 3
    if pad > maxpad: raise SystemExit(f'pad {pad}')
    cache.mkdir(exist_ok=True, parents=True); half = INN + pad
    def one(r):
        fn = cache / f"{r['image']}_{half}.npz"
        if fn.exists():
            q = np.load(fn); return q['a'] if 'a' in q.files else str(q['e'])
        try: a = np.array(Z.load(r, r['ra'], r['dec'], half), 'f4')
        except Exception as e: a = str(e)[:80]
        np.savez(fn, **({'e': a} if isinstance(a, str) else {'a': a})); return a
    psi, phi, ok, why = [], [], [], []
    with ThreadPoolExecutor(4) as p:
        for i, (r, q) in enumerate(zip(z, p.map(one, z))):
            if i % 10 == 0: log(f'  image {i}/{len(z)}', flush=True)
            if isinstance(q, str): why.append((r['image'][4:18], q)); continue
            a, b = q; s = a / np.sqrt(np.maximum(b, 1e-12)); g = b > .3 * np.median(b[b > 0]) if (b > 0).any() else b > 0
            if g.mean() < .3: why.append((r['image'][4:18], 'mostly blank')); continue
            n = 1.48 * np.median(np.abs(s[g]))
            if not .6 < n < 1.6: why.append((r['image'][4:18], f'noise scale {n:.2f}')); continue
            m = np.abs(s) > 8 * n; psi.append(np.where(m, 0, a / n**2).astype('f4')); phi.append(np.where(m, 0, b / n**2).astype('f4')); ok.append(r)
    w = np.array([np.median(b) for b in phi]); c = np.minimum(1, .15 * w.sum() / w) if len(ok) > 7 else np.ones(len(ok))
    for i in range(len(ok)): psi[i] *= np.float32(c[i]); phi[i] *= np.float32(c[i])
    return np.array(psi), np.array(phi), ok, why, pad


def search(psi, phi, ok, pad, INN, REG=10):
    n = len(ok); P = np.unique(np.c_[np.array([np.rint(np.rint(r['E'] / 1.5) * 1.5) for r in ok]).T, np.array([np.rint(np.rint(r['N'] / 1.5) * 1.5) for r in ok]).T].astype(np.int64), axis=0); sx, sy = np.ascontiguousarray(P[:, :n]), np.ascontiguousarray(P[:, n:])
    sn, bt = Z.stack(psi, phi, sx, sy, pad); c = sn.shape[0] // 2; k = np.arange(-REG, REG + 1); yy, xx = np.meshgrid(k, k, indexing='ij'); dk = xx**2 + yy**2 <= REG**2; best = {}; J = INN // (2 * REG)
    for j in range(-J + 1, J):
        for i in range(-J + 1, J): y, x = c + 2 * REG * j, c + 2 * REG * i; q = np.where(dk, sn[y - REG:y + REG + 1, x - REG:x + REG + 1], -99); m = np.unravel_index(q.argmax(), q.shape); best[i, j] = float(q[m]), y - REG + m[0], x - REG + m[1]
    on = best.pop((0, 0)); off = np.array([b[0] for b in best.values()]); return dict(on=on, off=off, sx=sx, sy=sy, bt=bt, c=c, dk=dk, REG=REG, sn=sn)


def inject(psi, phi, R, pad, INN, mags, ntry=25, seed=9):
    rng = np.random.default_rng(seed); n = len(psi); H = psi.shape[1] // 2; REG = R['REG']; w = REG + 3 + pad; gy, gx = np.mgrid[-w:w + 1, -w:w + 1].astype('f4'); out = {}; off = R['off']; sx, sy = R['sx'], R['sy']; pv = lambda v: (1 + (off >= v).sum()) / (1 + len(off))
    for mag in mags:
        res = []
        while len(res) < ntry:
            y, x = rng.integers(-(INN - REG - 5), INN - REG - 4, 2)
            if np.hypot(y, x) < 25: continue
            t = rng.integers(len(sx)); dy, dx = rng.uniform(-5, 5, 2); A = psi[:, H + y - w:H + y + w + 1, H + x - w:H + x + w + 1].copy(); B = phi[:, H + y - w:H + y + w + 1, H + x - w:H + x + w + 1].copy()
            for i in range(n): A[i] += 10**(.4 * (25 - mag)) * B[i] * np.exp(-((gy - dy - sy[t, i])**2 + (gx - dx - sx[t, i])**2) / 2.9)
            s = Z.stack(A, B, sx, sy, pad)[0]; m = s.shape[0] // 2; res.append(np.where(R['dk'], s[m - REG:m + REG + 1, m - REG:m + REG + 1], -99).max())
        out[mag] = dict(median_sn=round(float(np.median(res)), 1), found=round(float(np.mean([pv(v) < .01 for v in res])), 2))
    return out


def main():
    a = argparse.ArgumentParser(); a.add_argument('name'); a.add_argument('d0', type=float); a.add_argument('d1', type=float); a.add_argument('--inject', type=float, nargs='*', default=[]); a.add_argument('--known'); a.add_argument('--blind', action='store_true'); a.add_argument('--inn', type=int, default=140); a.add_argument('--maxpad', type=int, default=330); a.add_argument('--nmax', type=int, default=90); a.add_argument('--norb', type=int, default=8000); a = a.parse_args(); t0 = time.time()
    h, S = pickle.load(open(D0 / 'orbit.pkl', 'rb')); out = D0 / a.name
    out.mkdir(exist_ok=True)
    if a.known: S = known_cloud(S, a.known)
    C = f.Cloud(S, a.norb, -60, 60, seed=3, h=2.)
    lf = out / 'list.json'
    if a.known and not lf.exists(): L, bad = f.ztf_list(C, 45); json.dump(L, open(lf, 'w')); print('list', len(L), 'bad', bad, flush=True)
    rows = json.load(open(lf)) if a.known else json.load(open(D0 / 'archives.json'))['ztf']; rows = [r for r in rows if a.d0 <= r['day'] <= a.d1]
    if len(rows) > a.nmax: rows = sorted(sorted(rows, key=lambda r: -r['maglim'])[:a.nmax], key=lambda r: r['mjd'])
    psi, phi, ok, why, pad = prep(C, rows, a.inn, a.maxpad, out / 'cut'); R = search(psi, phi, ok, pad, a.inn); on, off = R['on'], R['off']; n = len(ok); fl = {k: sum(r['filt'] == k for r in ok) for k in ('zg', 'zr', 'zi')}
    res = dict(window=[a.d0, a.d1], listed=len(rows), used=n, filters=fl, pad=pad, tracks=len(R['sx']), controls=len(off), off_median=round(float(np.median(off)), 2), off_max=round(float(off.max()), 2), off_second=round(float(np.sort(off)[-2]), 2), depth5=round(float(25 - 2.5 * np.log10(5 / np.sqrt(np.median(phi.sum(0))))), 2), dropped=why)
    if not a.blind:
        T = R['bt'][on[1], on[2]]; q = np.arange(n); y, x = on[1] + pad + R['sy'][T], on[2] + pad + R['sx'][T]; u, v = psi[q, y, x], phi[q, y, x]
        res.update(sn=round(on[0], 2), p=round(float((1 + (off >= on[0]).sum()) / (1 + len(off))), 4), offset=[int(on[2] - R['c']), int(on[1] - R['c'])], r_mag=round(float(25 - 2.5 * np.log10(max(u.sum() / v.sum(), 1e-9))), 2), per_image=[(r['image'][4:18], r['filt'], round(r['day'], 2), round(float(p / np.sqrt(max(w, 1e-9))), 1), round(float(w / v.sum()), 3)) for r, p, w in zip(ok, u, v)])
        if a.known:
            tr = true_xy(S, ok); d = np.hypot(tr[:, 0] - (x - psi.shape[2] // 2), tr[:, 1] - (y - psi.shape[1] // 2)); res['true_track_miss_arcsec_median'] = round(float(np.median(d)), 1); H = psi.shape[1] // 2; X, Y = np.rint(tr[:, 0]).astype(int) + H, np.rint(tr[:, 1]).astype(int) + H; g = (X >= 0) & (X < 2 * H) & (Y >= 0) & (Y < 2 * H); uu, vv = psi[q[g], Y[g], X[g]], phi[q[g], Y[g], X[g]]; res['sn_on_true_track'] = round(float(uu.sum() / np.sqrt(vv.sum())), 2); res['r_true_track'] = round(float(25 - 2.5 * np.log10(max(uu.sum() / vv.sum(), 1e-9))), 2)
    if a.inject: res['injected'] = inject(psi, phi, R, pad, a.inn, a.inject)
    res['seconds'] = round(time.time() - t0); fn = out / f"r_{a.d0:g}_{a.d1:g}{'_blind' if a.blind else ''}.json"; fn.write_text(json.dumps(res, indent=1)); print(json.dumps(res))


if __name__ == '__main__': main()
