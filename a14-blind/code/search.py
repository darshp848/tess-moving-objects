"""Forced brightness on the strip, sums, decoys. RULES.md.  search.py WORKDIR measure N K | sum | plant BATCH
measure: S/N-ready numbers for the strip, the decoys A and per-night material for B -> WORKDIR/meas_<k>.npz"""
import sys; from maps import *; from quality import build, paths; from family import *; from multiprocessing import Pool
W = sys.argv[1] + '/'; SG = np.arange(-105, 105.01, .25); TG = np.arange(-2, 2.01, .5); SIDE = np.r_[-np.arange(5, 60.1, .5)[::-1], 0, np.arange(5, 60.1, .5)]; S0, T0 = -22.85, .3
FIVE = {'i56224.55109', 'r56621.30487', 'r56621.31634', 'r56625.33502', 'r56625.34659'}; FAM = json.load(open(HERE + '/family.json')); AX = np.array(FAM['axis']); PERP = np.array([-AX[1], AX[0]])
def tracks(F, utc):
    """east and north places for all s, t of one time: ra, dec arrays (T, S)"""
    N = F.nodes([utc], 'F51', T=tuple(TG)); return np.array([[CubicSpline(F.s, N[t][:, 0, c])(SG) for t in TG] for c in (0, 1)])
def share(q, L, exps): n = sum(1 for p in L if p['band'] == q['band'] and int(p['mjd']) == int(q['mjd'])); return min(.5, n * dict(g=43, r=40, i=45, z=30, y=30)[q['band']] / exps)
def linpix(I, ra, de):
    """pixel places of the undisplaced strip and pixel step per arcsec sideways"""
    x, y = I.wcs.all_world2pix(ra.ravel(), de.ravel(), 0); c = ra.size // 2; dd = de.ravel()[c]; u = I.wcs.all_world2pix(ra.ravel()[c] + PERP[0] / 3600 / np.cos(np.radians(dd)), dd + PERP[1] / 3600, 0); return x.reshape(ra.shape), y.reshape(ra.shape), np.array([float(u[0]) - x[c], float(u[1]) - y[c]])
def values(I, q, L, x, y, st, off):
    """flux in units of the expected one (a), and weight w = (f/sd)^2, for each sideways move: arrays (len(off), T, S)"""
    X = x[None] + st[0] * off[:, None, None]; Y = y[None] + st[1] * off[:, None, None]; v, sd = I.at(X.ravel(), Y.ravel()); f = 10**(-.4 * (q['m'] - 25)) * I.scale * (1 - share(q, L, I.exps)); z = v / sd; e = f / sd; ok = np.isfinite(z) & (z < e + 5) & (z > -5)
    return np.where(ok, v / f, 0).reshape(X.shape).astype(np.float32), np.where(ok, e * e, 0).reshape(X.shape).astype(np.float32), f
def images(): L = json.load(open(HERE + '/ps1_all.json')); F = build(L); Q = {(r['id'], r['file']): r for r in json.load(open(HERE + '/quality.json'))}; return L, F, Q
def exposure(a):
    """all numbers of one exposure (cells joined: first usable value)"""
    q, L, off = a; F = Family(); out = None
    for fn in q['files']:
        r = QU[(q['id'], fn.split('/')[-1])]
        if 'err' in r: continue
        I = Image(*paths(fn, q)); ra, de = tracks(F, r['mid']); x, y, st = linpix(I, ra, de); A, w, f = values(I, q, L, x, y, st, off)
        out = [A, w] if out is None else [np.where(out[1] > 0, out[0], A), np.where(out[1] > 0, out[1], w)]
    return q['id'], out
def comb(num, den, full): H = np.where(den > .4 * full, num / np.sqrt(np.maximum(den, 1e-9)), -9.); return H
if __name__ == '__main__' and sys.argv[2] == 'measure':
    L, F, QU = images(); J = [(q, L, SIDE) for q in L if any('err' not in QU[(q['id'], f.split('/')[-1])] for f in q['files'])]; print(len(J), 'of', len(L), 'exposures usable', flush=True); k, n = int(sys.argv[3]), int(sys.argv[4]); J = J[k::n]; res = {}
    for a in J: i, o = exposure(a); res['A_' + i], res['w_' + i] = o
    np.savez(W + f'meas_{k}.npz', **res); print('part', k, 'done', len(J))
def loadall(W):
    R = {}
    for k in range(4):
        z = np.load(W + f'meas_{k}.npz')
        for n in z.files: R[n] = z[n]
    ids = sorted({n[2:] for n in R}, key=lambda i: float(i[1:])); return ids, np.array([R['A_' + i] for i in ids]), np.array([R['w_' + i] for i in ids])      # (images, moves, T, S)
def peak(num, den, full):
    H = comb(num, den, full); i = np.unravel_index(np.argmax(H), H.shape); return float(H[i]), float(SG[i[-1]]), float(TG[i[-2]]), float(num[i] / max(den[i], 1e-9))
if __name__ == '__main__' and sys.argv[2] == 'sum':
    ids, A, w = loadall(W); Aw = A * w; night = np.array([int(float(i[1:])) for i in ids]); i0 = int(np.argmin(abs(SIDE))); rng = np.random.default_rng(14); near = abs(SG - S0) <= 1.0; D = [i for i in range(len(SIDE)) if i != i0]; nn = sorted(set(night)); pick = rng.choice(D, size=(1000, len(nn))); out = {}
    five = np.array([i in FIVE for i in ids]); print('images', len(ids), 'of them accepted', five.sum())
    for name, sel in (('clean', ~five), ('all', five | True), ('five', five)):
        full = w[sel].max(axis=(1, 2, 3)).sum(); num, den = Aw[sel].sum(0), w[sel].sum(0); p = peak(num[i0], den[i0], full); H = comb(num[i0], den[i0], full); hn = np.where(near, H, -9); j = np.unravel_index(hn.argmax(), hn.shape)
        da = np.array([peak(num[d], den[d], full)[0] for d in D]); dal = np.array([np.where(near, comb(num[d], den[d], full), -9).max() for d in D]); NN = np.array([Aw[sel & (night == n)].sum(0) for n in nn]); DD = np.array([w[sel & (night == n)].sum(0) for n in nn]); db, dbl = [], []
        for pk in pick: a, b = sum(NN[k, d] for k, d in enumerate(pk)), sum(DD[k, d] for k, d in enumerate(pk)); h = comb(a, b, full); db.append(h.max()); dbl.append(np.where(near, h, -9).max())
        db, dbl = np.array(db), np.array(dbl); it, is_ = int(np.argmin(abs(TG - T0))), int(np.argmin(abs(SG - S0))); o = dict(images=int(sel.sum()), possible_height=float(np.sqrt(full)), peak=dict(zip(('height', 's', 't', 'brightness'), p)), near_accepted=dict(height=float(hn[j]), s=float(SG[j[1]]), t=float(TG[j[0]]), brightness=float(num[i0][j] / den[i0][j]), error=float(den[i0][j]**-.5), expected_height=float(den[i0][j]**.5)), at_accepted=dict(height=float(H[it, is_]), brightness=float(num[i0][it, is_] / den[i0][it, is_]), expected_height=float(den[i0][it, is_]**.5)),
              decoys_A=dict(n=len(da), median=float(np.median(da)), top=np.sort(da)[::-1][:5].tolist(), reach_peak=int((da >= p[0]).sum()), reach_near=int((da >= hn[j]).sum()), local_max=float(dal.max()), local_reach_near=int((dal >= hn[j]).sum())), decoys_B=dict(n=len(db), median=float(np.median(db)), top=np.sort(db)[::-1][:8].tolist(), limit_1_in_200=float(np.sort(db)[::-1][4]), reach_peak=int((db >= p[0]).sum()), reach_near=int((db >= hn[j]).sum()), local_max=float(dbl.max()), local_reach_near=int((dbl >= hn[j]).sum())))
        # other peaks, at least 2 arcsec apart
        pr = H.max(0).copy(); o['next_peaks'] = []
        for _ in range(5): m = int(pr.argmax()); o['next_peaks'].append([float(SG[m]), round(float(pr[m]), 2)]); pr[abs(SG - SG[m]) < 2] = -9
        o['profile'] = np.round(H.max(0), 2).tolist(); out[name] = o; print(name, json.dumps({k: v for k, v in o.items() if k != 'profile'}, indent=1), flush=True)
    j = out['clean']['near_accepted']; it, is_ = int(np.argmin(abs(TG - j['t']))), int(np.argmin(abs(SG - j['s']))); L = {q['id']: q for q in build(json.load(open(HERE + '/ps1_all.json')))[0:0]} if False else {}
    tab = []
    for k, i in enumerate(ids):
        e = float(np.sqrt(w[k, i0, it, is_])); tab.append(dict(id=i, accepted=bool(five[k]), measured=float(A[k, i0, it, is_]) if e else None, error=1 / e if e else None, sn=float(A[k, i0, it, is_] * e) if e else None, expected_sn=e if e else None))
    out['images'] = tab; lo = []
    for n in nn:
        s_ = ~five & (night != n)
        if (~five & (night == n)).any(): a, b = Aw[s_].sum(0)[i0], w[s_].sum(0)[i0]; lo.append(dict(night=int(n), **dict(zip(('height', 's', 't', 'brightness'), peak(a, b, w[s_].max(axis=(1, 2, 3)).sum())))))
    out['without_a_night'] = lo; json.dump(out, open(HERE + '/sums.json', 'w'), indent=1)
