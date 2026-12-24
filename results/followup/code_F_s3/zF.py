"""ZTF difference images along one orbit family (section B of the rules).

 python zF.py get TARGET     download matched-filter cutouts (resumable).  TARGET = fit name in fits0.json, or 'known:2016 SE56'
 python zF.py test TARGET    tests B1, B2 (or control 3) and injections
Matched filter per image from tools/b/ztf_stack.load (difference image, image PSF, 1 arcsec grid, g and i scaled to r).
"""
import sys, json, os, time, numpy as np
sys.path.insert(0, '/home/user/wt-s3/results/followup/code_F_s3'); sys.path.insert(0, '/home/user/wt-s3/tools/b')
import orbF as O
from numba import njit
from concurrent.futures import ThreadPoolExecutor
SPLIT = 59400.
def setup(target):
    """Rows, mid times, nominal places and the family displacement per sigma (E, N arcsec) for each image."""
    if target.startswith('known:'):
        import hz
        des = target[6:]; tag = des.replace(' ', ''); R = list(json.load(open(O.W / f'ztf_list_{tag}.json'))['rows'].values())
        R = sorted([r for r in R if r['maglim'] >= 20.0 and r['infobits'] < 33554432], key=lambda r: r['mjd']); t = np.array([r['mjd'] + r['exptime'] / 172800 for r in R])
        f = O.W / f'hz_{tag}.npy'
        if not f.exists() or len(np.load(f)) != len(t): np.save(f, hz.radec(des, t, 'I41'))
        P = np.load(f); return tag, R, t, P[:, 0], P[:, 1], np.zeros((len(t), 2)), 0.
    F = json.load(open(O.W / 'fits0.json'))[target]; s, cov = np.array(F['s']), np.array(F['cov']); R = list(json.load(open(O.W / 'ztf_list.json'))['rows'].values())
    R = sorted([r for r in R if r['maglim'] >= 20.0 and r['infobits'] < 33554432], key=lambda r: r['mjd']); t = np.array([r['mjd'] + r['exptime'] / 172800 for r in R])
    jd, ob = O.obs_site(t, 'ztf'); w, v = np.linalg.eigh(cov); Lh = v * np.sqrt(np.maximum(w, 0)); d = 1.0
    P = np.r_[[s], s + d * Lh.T, s - d * Lh.T]; tn, S = O.propagate(P, min(jd.min(), O.T0) - 3, max(jd.max(), O.T0) + 3); ra, de, _ = O.sky(tn, S, jd, ob); c = np.cos(np.radians(de[:, :1]))
    E = ((ra - ra[:, :1] + 180) % 360 - 180) * c * 3600; N = (de - de[:, :1]) * 3600; J = np.r_[(E[:, 1:7] - E[:, 7:]) / 2, (N[:, 1:7] - N[:, 7:]) / 2]      # sky change per whitened parameter
    U, sv, Vt = np.linalg.svd(J, full_matrices=False); u1 = Lh @ Vt[0]; n = len(t); fam = np.c_[J[:n] @ Vt[0], J[n:] @ Vt[0]]
    rest = np.sqrt(((J @ Vt[1:].T)**2).reshape(2, n, -1).sum((0, 2))).max()
    return target.replace('+', '_'), R, t, ra[:, 0], de[:, 0], fam, float(rest), s, u1
def get(target):
    import ztf_stack as Z
    tag, R, t, ra, de, fam = setup(target)[:6]; fn = O.W / f'ztf_cut_{tag}.npz'; D = dict(np.load(fn)) if fn.exists() else {}
    Hh = 75; todo = [i for i in range(len(R)) if R[i]['image'] not in D]; print('images', len(R), 'to do', len(todo), 'largest family move per sigma, arcsec', np.abs(fam).max().round(2), flush=True); t0 = time.time()
    def one(i):
        try: a, b = Z.load(R[i], ra[i], de[i], Hh)
        except Exception as e: return i, str(e)[:70]
        s = a / np.sqrt(np.maximum(b, 1e-12)); g = b > .3 * np.median(b[b > 0]) if (b > 0).any() else b > 0
        if g.mean() < .3: return i, 'mostly blank'
        n = 1.4826 * np.median(np.abs(s[g]))
        if not .6 < n < 1.6: return i, f'noise scale {n:.2f}'
        m = np.abs(s) > 8 * n; return i, np.array([np.where(m, 0, a / n**2), np.where(m, 0, b / n**2)], 'f4')
    with ThreadPoolExecutor(5) as p:
        for k, (i, q) in enumerate(p.map(one, todo)):
            D[R[i]['image']] = np.array(q) if isinstance(q, str) else q
            if k % 50 == 49: np.savez(fn, **D); print(k + 1, 'of', len(todo), 'good', sum(v.ndim == 3 for v in D.values()), '%.0f s' % (time.time() - t0), flush=True)
    np.savez(fn, **D); print('done; good', sum(v.ndim == 3 for v in D.values()), 'of', len(D)); import collections; print(collections.Counter(str(v)[:14] for v in D.values() if v.ndim != 3))
@njit(cache=True)
def sums(psi, phi, E, N, ox, oy):
    """S/N for tracks (T, n) of positions in arcsec from the cutout centres, at rigid offsets (K,). Returns (T, K) and sums."""
    T, n = E.shape; K = ox.size; H = psi.shape[1] // 2; A = np.zeros((T, K)); B = np.zeros((T, K))
    for t in range(T):
        for k in range(K):
            a = 0.; b = 0.
            for i in range(n):
                x = E[t, i] + ox[k] + H; y = N[t, i] + oy[k] + H      # east is +x on the grid of ztf_stack.load
                if x < 0 or y < 0 or x >= 2 * H or y >= 2 * H: continue
                ix = int(x); iy = int(y); u = x - ix; v = y - iy
                a += (1 - v) * ((1 - u) * psi[i, iy, ix] + u * psi[i, iy, ix + 1]) + v * ((1 - u) * psi[i, iy + 1, ix] + u * psi[i, iy + 1, ix + 1])
                b += (1 - v) * ((1 - u) * phi[i, iy, ix] + u * phi[i, iy, ix + 1]) + v * ((1 - u) * phi[i, iy + 1, ix] + u * phi[i, iy + 1, ix + 1])
            A[t, k] = a; B[t, k] = b
    return A, B
def load(target):
    tag, R, t, ra, de, fam = setup(target)[:6]; D = np.load(O.W / f'ztf_cut_{tag}.npz'); ok = [i for i in range(len(R)) if R[i]['image'] in D and D[R[i]['image']].ndim == 3]
    psi = np.array([D[R[i]['image']][0] for i in ok]); phi = np.array([D[R[i]['image']][1] for i in ok]); return tag, [R[i] for i in ok], t[ok], fam[ok], psi, phi, len(R)
def cap(psi, phi):
    w = np.array([np.median(b) for b in phi]); lim = .05 if len(w) >= 30 else .15; f = np.minimum(1, lim * w.sum() / np.maximum(w, 1e-12)); return psi * f[:, None, None].astype('f4'), phi * f[:, None, None].astype('f4')
G = np.array([(x * .5, y * .5) for x in range(-3, 4) for y in range(-3, 4) if np.hypot(x * .5, y * .5) <= 1.5])
def shifts(n, seed):
    rng = np.random.default_rng(seed); out = []
    while len(out) < n:
        o = rng.uniform(-40, 40, 2)
        if 8 <= np.hypot(*o) <= 40: out.append(o)
    return np.array(out)
def stat(psi, phi, fam, alphas, off=(0., 0.)):
    """Highest S/N over family members and offsets within 1.5 arcsec, at one rigid shift. Returns best S/N, alpha, offset, r mag, S/N by member."""
    E = alphas[:, None] * fam[None, :, 0]; N = alphas[:, None] * fam[None, :, 1]; A, B = sums(psi, phi, E, N, G[:, 0] + off[0], G[:, 1] + off[1]); z = A / np.sqrt(np.maximum(B, 1e-9)); j = np.unravel_index(z.argmax(), z.shape)
    return float(z[j]), float(alphas[j[0]]), G[j[1]].tolist(), float(25 - 2.5 * np.log10(max(A[j] / max(B[j], 1e-9), 1e-9))), z.max(1)
def run_test(psi, phi, fam, alphas, nsh=200, seed=5):
    psi, phi = cap(psi, phi); s, a, o, m, zm = stat(psi, phi, fam, alphas); ct = np.array([stat(psi, phi, fam, alphas, sh)[0] for sh in shifts(nsh, seed)])
    return dict(images=len(psi), sn=round(s, 2), alpha=round(a, 3), offset=o, r_mag=round(m, 2), ctl_median=round(float(np.median(ct)), 2), ctl_max=round(float(ct.max()), 2), p=round(float((1 + (ct >= s).sum()) / (1 + len(ct))), 4), exact_place_sn=round(float(stat(psi, phi, fam, np.array([a]))[4][0]), 2)), zm
def inject(psi, phi, fam, alphas, rmag, nplace=25, seed=11):
    """Sources of r magnitude rmag added along the nominal orbit at shifted places (Gaussian of the matched-filter width)."""
    psi, phi = cap(psi, phi); sh = shifts(nplace, seed) * .6 + 0; H = psi.shape[1] // 2; yy, xx = np.mgrid[-H:H + 1, -H:H + 1].astype('f4'); found = []; sn = []
    for o in sh:
        g = np.exp(-((xx - o[0])**2 + (yy - o[1])**2) / 2.9).astype('f4'); P2 = psi + 10**(.4 * (25 - rmag)) * phi * g[None]
        s = stat(P2, phi, fam, alphas, o)[0]; ct = np.array([stat(P2, phi, fam, alphas, q)[0] for q in shifts(130, seed + 1) if np.hypot(*(q - o)) > 8]); sn.append(s); found.append(bool(s >= 5 and (1 + (ct >= s).sum()) / (1 + len(ct)) < .01))      # at least 100 controls remain
    return dict(r_mag=rmag, places=nplace, median_sn=round(float(np.median(sn)), 2), found=round(float(np.mean(found)), 2))
def main(target):
    tag, R, t, fam, psi, phi, nlist = load(target); out = dict(target=target, listed=nlist, usable=len(R), filters={k: sum(r['filt'] == k for r in R) for k in ('zg', 'zr', 'zi')}); first = t < SPLIT; known = target.startswith('known:')
    step = 1. / max(np.abs(fam).max(), 1e-9); al = np.array([0.]) if known else np.arange(-3, 3 + step / 2, min(step, 3.)); out['family'] = dict(members=len(al), largest_move_per_sigma=round(float(np.abs(fam).max()), 2), step_sigma=round(float(al[1] - al[0]), 3) if len(al) > 1 else None)
    print(json.dumps(out), flush=True)
    for nm, m in (('first', first), ('second', ~first)):
        if m.sum() < 3: out[nm] = dict(images=int(m.sum()), note='too few'); continue
        if nm == 'second' and not known and 'first' in out and 'zm' in out:
            zm = np.array(out.pop('zm')); b = zm.argmax(); inr = zm**2 >= zm[b]**2 - 1; sig = max((al[inr].max() - al[inr].min()) / 2, step / 2 if step < 3 else 0.05); a0 = al[b]
            al2 = np.arange(a0 - 2.5 * sig, a0 + 2.5 * sig + 1e-9, min(step, sig)); out['B2_family'] = dict(alpha_first=round(float(a0), 3), sigma=round(float(sig), 3), members=len(al2)); r, _ = run_test(psi[m], phi[m], fam[m], al2); out['second_B2'] = r; print('B2', json.dumps(r), flush=True)
            r, _ = run_test(psi[m], phi[m], fam[m], al); out['second_decam_family'] = r; print('second, DECam family alone', json.dumps(r), flush=True)
        else:
            r, zm = run_test(psi[m], phi[m], fam[m], al); out[nm] = r; print(nm, json.dumps(r), flush=True)
            if nm == 'first': out['zm'] = zm.tolist()
        if not known: out[nm + '_inject'] = [inject(psi[m], phi[m], fam[m], al if nm == 'first' else al2, x) for x in (22.1, 22.5, 23.0)]; print(nm, 'injections', out[nm + '_inject'], flush=True)
        # by season, at the best member of that part
        key = 'second_B2' if (nm == 'second' and not known and 'second_B2' in out) else nm; a = out[key]['alpha']; o = out[key]['offset']; P_, F_ = cap(psi[m], phi[m]); E = a * fam[m][None, :, 0]; N = a * fam[m][None, :, 1]; seas = {}
        for y in sorted(set(((t[m] - 58270) // 365).astype(int))):
            q = ((t[m] - 58270) // 365).astype(int) == y; A, B = sums(P_[q], F_[q], E[:, q], N[:, q], np.array([o[0]]), np.array([o[1]])); seas[str(2018 + y)] = (round(float(A[0, 0] / np.sqrt(max(B[0, 0], 1e-9))), 1), int(q.sum()))
        out[nm + '_by_season'] = seas; print(nm, 'by season (S/N, images)', seas, flush=True)
    out.pop('zm', None); json.dump(out, open(O.W / f'ztf_test_{tag}.json', 'w'), indent=1)
if __name__ == '__main__':
    {'get': get, 'test': main}[sys.argv[1]](sys.argv[2])
