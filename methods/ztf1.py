"""Test 22: ZTF difference-image stack along the orbit cloud of ONE TESS sector. python -m methods.ztf1 NAME X Y"""
import search, json, os, pickle, sys, time, numpy as np
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, 'tools/b')
from search import followup as f, orbit, known, stack
W = Path('/home/user/runs/ztf1'); W.mkdir(exist_ok=True, parents=True)


def cloud(name, d, x, y):
    p = W / f'{name}_post.pkl'
    if not p.exists():
        F = stack.Field(d, 'slow'); H = [h for v in json.load(open(f'{d}/peaks_slow_fwd.json')).values() for h in v['hits']]; h = max((h for h in H if np.hypot(h['x'] - x, h['y'] - y) < 5), key=lambda h: h['z']); S = orbit.posterior(F, h); pickle.dump((h, S), open(p, 'wb'))
    return pickle.load(open(p, 'rb'))


def truth(name, mjd):
    """True place seen from Palomar at the given times."""
    import ztf_stack, archives
    if name != 'PEAK4': q = archives.jpl_radec(name + ';' if not name.endswith(';') else name, list(mjd), center='I41@399'); return q[:, 0], q[:, 1]
    o = json.load(open('results/followup/peak4_orbit.json')); b = np.array(o['barycentric_icrf_state_au_auday'])[None]; e = np.array([o['epoch_jd_tdb']]); O = orbit.Orbits(b, e, min(mjd) + 2400000.5 - 60, max(mjd) + 2400000.5 + 60, h=4.); C = f.Cloud.__new__(f.Cloud); C.O = O; r = [known.unit2sky(C.at(t, 'ztf')) for t in mjd]; return np.array([float(np.ravel(q[0])[0]) for q in r]), np.array([float(np.ravel(q[1])[0]) for q in r])


def images(name, C, days=32, INN=140):
    """Matched-filter images around the middle of the cloud, unclipped, with the same acceptance as followup.ztf_stack."""
    import ztf_stack as Z
    p = W / f"{name}_img{os.environ.get('PERNIGHT', '')}.pkl"
    if p.exists(): return pickle.load(open(p, 'rb'))
    rows, bad = f.ztf_list(C, days); 
    if os.environ.get('PERNIGHT'):          # at most this many per night and filter, the deepest first
        k = {}; q = []
        for r in sorted(rows, key=lambda r: -r['maglim']):
            n = (int(r['mjd']), r['filt']); k[n] = k.get(n, 0) + 1
            if k[n] <= int(os.environ['PERNIGHT']): q.append(r)
        rows = q
    rows = sorted(sorted(rows, key=lambda r: -r['maglim'])[:90], key=lambda r: r['mjd']); z = []
    for r in rows: t = r['mjd'] + r['exptime'] / 2 / 86400; ra, de, _, _ = C.middle(t, 'ztf'); E, N = f.offsets(C.at(t, 'ztf'), ra, de); z.append(dict(r, t=t, ra=ra, dec=de, E=E, N=N))
    pad = int(max(np.abs(np.r_[r['E'], r['N']]).max() for r in z)) + 3; print(name, 'images listed', len(rows), 'no answer', bad, 'cloud half-width', pad, 'arcsec', flush=True)
    if pad > 300: raise SystemExit('region too large')
    def one(r):
        try: return Z.load(r, r['ra'], r['dec'], INN + pad)
        except Exception as e: return str(e)[:60]
    ok = []; A = []; B = []
    with ThreadPoolExecutor(6) as ex:
        for r, q in zip(z, ex.map(one, z)):
            if isinstance(q, str): continue
            a, b = q; s = a / np.sqrt(np.maximum(b, 1e-12)); g = b > .3 * np.median(b[b > 0]) if (b > 0).any() else b > 0
            if g.mean() < .3: continue
            n = 1.48 * np.median(np.abs(s[g]))
            if .6 < n < 1.6: ok.append(r); A.append((a / n).astype('f4')); B.append((b / n**2 * 1.).astype('f4')); A[-1] /= n
    o = (ok, np.array(A), np.array(B), pad); pickle.dump(o, open(p, 'wb')); return o


def run(ok, psi, phi, pad, use, clip, tru, REG=10, INN=140):
    import ztf_stack as Z
    ok = [ok[i] for i in use]; psi, phi = psi[use].copy(), phi[use].copy(); s = psi / np.sqrt(np.maximum(phi, 1e-12)); m = np.abs(s) > 8.; psi[m] = 0; phi[m] = 0
    if clip < 8: psi = np.where(np.abs(s) > clip, np.sign(s) * clip * np.sqrt(phi), psi).astype('f4')          # B: limit the vote of one image, keep its weight
    n = len(ok); w = np.array([np.median(b) for b in phi]); fr = np.minimum(1, .15 * w.sum() / w) if n > 7 else np.ones(n); psi *= fr[:, None, None].astype('f4'); phi *= fr[:, None, None].astype('f4')
    P = np.unique(np.c_[np.array([np.rint(np.rint(r['E'] / 1.5) * 1.5) for r in ok]).T, np.array([np.rint(np.rint(r['N'] / 1.5) * 1.5) for r in ok]).T].astype(np.int64), axis=0); sx, sy = np.ascontiguousarray(P[:, :n]), np.ascontiguousarray(P[:, n:]); sn, bt = Z.stack(psi, phi, sx, sy, pad); c = sn.shape[0] // 2; k = np.arange(-REG, REG + 1); yy, xx = np.meshgrid(k, k, indexing='ij'); dk = xx**2 + yy**2 <= REG**2; best = {}
    for j in range(-(INN // (2 * REG)) + 1, INN // (2 * REG)):
        for i in range(-(INN // (2 * REG)) + 1, INN // (2 * REG)): y, x = c + 2 * REG * j, c + 2 * REG * i; q = np.where(dk, sn[y - REG:y + REG + 1, x - REG:x + REG + 1], -99); m = np.unravel_index(q.argmax(), q.shape); best[i, j] = float(q[m]), y - REG + m[0], x - REG + m[1]
    on = best.pop((0, 0)); off = np.array([b[0] for b in best.values()]); T = bt[on[1], on[2]]; e = np.median(np.hypot(sx[T] + on[2] - c - tru[0][use], sy[T] + on[1] - c - tru[1][use]))
    return dict(n=n, tracks=len(P), sn=round(on[0], 2), ctrl_med=round(float(np.median(off)), 2), ctrl_max=round(float(off.max()), 2), p=round(float((1 + (off >= on[0]).sum()) / (1 + len(off))), 4), miss=round(float(e), 1))


if __name__ == '__main__':
    name, x, y = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]); d = sys.argv[4] if len(sys.argv) > 4 else 'data/s0019_1_4'; t0 = time.time(); h, S = cloud(name, d, x, y); print(name, 'z', round(h['z'], 1), 'posterior r', S['summary'].get('r'), f'{time.time()-t0:.0f} s', flush=True)
    C = f.Cloud(S, 1500, -60, 60, seed=3, h=4.); ok, psi, phi, pad = images(name, C); R, D = truth(name, [r['t'] for r in ok]); mid = np.array([(r['ra'], r['dec']) for r in ok]); tru = ((R - mid[:, 0]) * np.cos(np.radians(mid[:, 1])) * 3600, (D - mid[:, 1]) * 3600); print(name, 'usable', len(ok), {k: sum(r['filt'] == k for r in ok) for k in ('zg', 'zr', 'zi')}, 'truth from the middle, arcsec: median E %.1f N %.1f' % (np.median(tru[0]), np.median(tru[1])), f'{time.time()-t0:.0f} s', flush=True)
    r = np.random.default_rng(1); al = np.arange(len(ok)); out = {}
    for lab, clip in (('A', 8.), ('B', 4.)):
        out[lab] = run(ok, psi, phi, pad, al, clip, tru); print(name, lab, 'all', out[lab], f'{time.time()-t0:.0f} s', flush=True)
        for fr in (2, 4):
            q = [run(ok, psi, phi, pad, np.sort(np.random.default_rng(10 * fr + i).permutation(len(ok))[:len(ok) // fr]), clip, tru) for i in range(5)]; out[f'{lab}{fr}'] = q; print(name, lab, f'1/{fr}', 'S/N', [v['sn'] for v in q], 'max control', [v['ctrl_max'] for v in q], 'p', [v['p'] for v in q], 'miss', [v['miss'] for v in q], flush=True)
    json.dump(out, open(W / f"{name}{os.environ.get('PERNIGHT', '')}.json", 'w'))
