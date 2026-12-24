"""Step 4, amendment 7: joint S100 + S101 test along common orbits."""
import json, numpy as np, rev, orb, pickle, time
from astropy.wcs import WCS; from astropy.io import fits
f2 = json.load(open('fit2.json')); t0 = f2['t0']; S = np.load(orb.D + 'samples_joint.npy'); rng = np.random.default_rng(21)
S = S[rng.choice(len(S), 4000, replace=False)]; par = np.vstack([f2['par'], S[:, :6]])
d11 = orb.load_normal(11); obs0 = orb.Obs(d11['geo'])(np.array([t0]))[0]
SEC = {100: 's0100_1_2', 101: 's0101_1_4'}
raw = {}; TR = {}
P = None
for sec, tag in SEC.items():
    z = np.load(rev.D + tag + '_state.npz'); bm = json.load(open(rev.D + tag + '_binmeta.json')); ok = z['cnt'] >= 4
    cube = (z['acc'][ok] / z['cnt'][ok, None, None]).astype('f4'); t = z['tsum'][ok] / z['cnt'][ok]; bary = z['bsum'][ok] / z['cnt'][ok]; w = WCS(fits.Header.fromstring(bm['hdr'], sep='\n'))
    raw[sec] = dict(cube=cube, t=t, bary=bary, bm=bm, w=w, stray=z['nstray'][ok] > 0)
tmax = max(r['t'].max() for r in raw.values())
P = orb.Prop(t0, t0 - 5, tmax + 5, h=4.0).run(orb.state_from(par, t0, obs0))
sel = None
for sec in SEC:
    r = raw[sec]; tsc = r['t'] - r['bary']; geo = np.load(rev.D + f'tess_geo_s{sec}.npy')
    ra, dec, dist, rh = P.observe(tsc, orb.Obs(geo)(tsc)); X = np.empty(ra.shape); Y = np.empty(ra.shape)
    for j in range(ra.shape[1]):
        p = r['w'].all_world2pix(np.c_[ra[:, j], dec[:, j]], 0); X[:, j] = p[:, 0]; Y[:, j] = p[:, 1]
    if sel is None:
        mid = len(tsc) // 2; o = np.argsort(X[mid, 1:]) + 1; lo, hi = int(0.001 * len(o)), int(0.999 * len(o)); sel = [0] + list(o[np.linspace(lo, hi - 1, 400).astype(int)])
    TR[sec] = (X[:, sel], Y[:, sel])
offs = [(dx, dy) for dx in np.arange(-1.5, 1.51, 0.75) for dy in np.arange(-1.5, 1.51, 0.75)]
def mk(sec, cube): r = raw[sec]; return rev.clean(dict(t=r['t'], cube=cube, y0=r['bm']['y0'], xlo=r['bm']['x0'], wcs=r['w'], stray=r['stray']))
def per_orbit(c, sec, Dx, Dy):
    """for each orbit: best (S, D) over the shift grid, by S/sqrt(D)."""
    TX, TY = TR[sec]; out = np.zeros((TX.shape[1], 3))
    for j in range(TX.shape[1]):
        best = (-9, 0, 1, None)
        for dx, dy in offs:
            Sv, Dv = rev.stack(c, TX[:, j] + Dx + dx, TY[:, j] + Dy + dy)
            if Dv > 0 and Sv / np.sqrt(Dv) > best[0]: best = (Sv / np.sqrt(Dv), Sv, Dv)
        out[j] = best[:3]
    return out
def joint(a, b, sa, sb):
    # each sector divided by its own null spread: S/s, D unchanged
    num = a[:, 1] / sa + b[:, 1] / sb; den = np.sqrt(a[:, 2] + b[:, 2]); zj = num / den; k = int(np.argmax(zj)); return float(zj[k]), k, float(num[k] / den[k] ** 2)
def rand_off(sec, rngx):
    TX, TY = TR[sec]; r = raw[sec]; ny, nx = r['cube'].shape[1:]
    xlo, xhi = r['bm']['x0'] + 8 - TX.min(), r['bm']['x0'] + nx - 8 - TX.max(); ylo, yhi = r['bm']['y0'] + 8 - TY.min(), r['bm']['y0'] + ny - 8 - TY.max()
    while True:
        dx = rngx.uniform(xlo, xhi); dy = rngx.uniform(ylo, yhi)
        if abs(dx) >= 40 or abs(dy) >= 40: return float(dx), float(dy)
import gc
t1 = time.time(); prev = json.load(open('step4_joint.json')); sp = {int(k): v for k, v in prev['spreads'].items()}
irng = np.random.default_rng(88); ioff = {sec: [rand_off(sec, irng) for _ in range(20)] for sec in SEC}; ij = irng.integers(0, 401, 20); ifl = [0.20] * 10 + [0.15] * 10
PO = {}
for sec in SEC:   # one sector at a time, to stay inside the memory limit
    r = raw[sec]; cube = r['cube']; TX, TY = TR[sec]; ny, nx = cube.shape[1:]; sg = 0.65
    for (Dx, Dy), jj, fl in zip(ioff[sec], ij, ifl):
        vx = np.gradient(TX[:, jj], r['t']); vy = np.gradient(TY[:, jj], r['t'])
        for b in range(len(r['t'])):
            for s_ in (-1 / 3, 0, 1 / 3):
                x = TX[b, jj] + Dx + vx[b] * s_ / 24. - r['bm']['x0']; y = TY[b, jj] + Dy + vy[b] * s_ / 24. - r['bm']['y0']; xi, yi = int(round(x)), int(round(y))
                if yi < 5 or xi < 5 or yi > ny - 6 or xi > nx - 6: continue
                yy, xx = np.mgrid[yi - 4:yi + 5, xi - 4:xi + 5]; cube[b, yi - 4:yi + 5, xi - 4:xi + 5] += fl / 3 * np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / 2 / sg ** 2) / (2 * np.pi * sg ** 2)
    c = mk(sec, cube); c = {k: v for k, v in c.items() if k in ('num', 'den', 't', 'y0', 'xlo')}; r['cube'] = None; gc.collect()
    PO[sec] = [per_orbit(c, sec, *ioff[sec][n]) for n in range(20)]; del c; gc.collect(); print('sector', sec, 'controls measured', f'{time.time()-t1:.0f}s', flush=True)
inj = []
for n in range(20):
    zj, k, fj = joint(PO[100][n], PO[101][n], sp[100], sp[101]); m0 = TR[100][0].shape[0] // 2; m1 = TR[101][0].shape[0] // 2
    err = max(abs(TR[100][0][m0, k] - TR[100][0][m0, ij[n]]), abs(TR[101][0][m1, k] - TR[101][0][m1, ij[n]]))
    inj.append(dict(flux=ifl[n], z_joint=zj, err_px=float(err), found=bool(zj >= 5 and err <= 2))); print('injection', ifl[n], 'joint', round(zj, 2), 'err px', round(float(err), 2), flush=True)
prev['injections'] = inj; prev['found_020'] = int(sum(i['found'] for i in inj if i['flux'] == 0.20)); prev['found_015'] = int(sum(i['found'] for i in inj if i['flux'] == 0.15))
json.dump(prev, open('step4_joint.json', 'w'), indent=1); print({k: v for k, v in prev.items() if k not in ('chance_z', 'injections')})
