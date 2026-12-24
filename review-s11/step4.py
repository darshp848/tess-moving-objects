"""Step 4: blind box search in a third sector at the place predicted by the two-sector orbit. usage: step4.py SECTOR CAM CCD"""
import sys, json, numpy as np, rev, orb, time, pickle
from astropy.wcs import WCS; from astropy.io import fits
sec, cam, ccd = [int(v) for v in sys.argv[1:4]]
tag = f's{sec:04d}_{cam}_{ccd}'
z = np.load(rev.D + tag + '_state.npz'); bm = json.load(open(rev.D + tag + '_binmeta.json'))
assert z['done'].all(), 'download not complete'
cnt = z['cnt']; ok = cnt >= 4
cube0 = (z['acc'][ok] / cnt[ok, None, None]).astype('f4'); t = z['tsum'][ok] / cnt[ok]; bary = z['bsum'][ok] / cnt[ok]; stray = z['nstray'][ok] > 0
hdr = fits.Header.fromstring(bm['hdr'], sep='\n'); w = WCS(hdr)
print(tag, 'frames', bm['nframes'], 'dropped for quality', int(z['nbad'][0]), 'bins', int(ok.sum()), 'BTJD', t.min(), t.max(), 'stray bins', int(stray.sum()), flush=True)
def mk(cube): return rev.clean(dict(t=t, cube=cube, y0=bm['y0'], xlo=bm['x0'], wcs=w, stray=stray))
# sample orbits -> tracks seen from TESS
f2 = json.load(open('fit2.json')); t0 = f2['t0']; S = np.load(orb.D + 'samples_joint.npy'); rng = np.random.default_rng(11)
S = S[rng.choice(len(S), 1500, replace=False)]; par = np.vstack([f2['par'], S[:, :6]])
d11 = orb.load_normal(11); obs0 = orb.Obs(d11['geo'])(np.array([t0]))[0]
geo = np.load(rev.D + f'tess_geo_s{sec}.npy'); tsc = t - bary
P = orb.Prop(t0, t0 - 5, t.max() + 5, h=4.0).run(orb.state_from(par, t0, obs0))
ra, dec, dist, rh = P.observe(tsc, orb.Obs(geo)(tsc))
X = np.empty(ra.shape); Y = np.empty(ra.shape)
for j in range(ra.shape[1]):
    p = w.all_world2pix(np.c_[ra[:, j], dec[:, j]], 0); X[:, j] = p[:, 0]; Y[:, j] = p[:, 1]
mid = len(t) // 2
print('predicted at mid (trimmed x, y):', X[mid, 0] - 44, Y[mid, 0], '99% half-range', np.percentile(np.abs(X[mid, 1:] - X[mid, 0]), 99), np.percentile(np.abs(Y[mid, 1:] - Y[mid, 0]), 99), 'delta', dist[mid, 0], 'r', rh[mid, 0], flush=True)
vel = ((X[-1, 0] - X[0, 0]) / (t[-1] - t[0]), (Y[-1, 0] - Y[0, 0]) / (t[-1] - t[0])); print('mean velocity px/day', vel)
# 150 tracks ordered along the line of variation (x at mid), spread over the 99.8% range, plus the best one
o = np.argsort(X[mid, 1:]) + 1; lo, hi = int(0.001 * len(o)), int(0.999 * len(o)); sel = [0] + list(o[np.linspace(lo, hi - 1, 150).astype(int)])
TX = X[:, sel]; TY = Y[:, sel]
offs = [(dx, dy) for dx in np.arange(-3, 3.01, 0.75) for dy in np.arange(-3, 3.01, 0.75)]
def box_max(r, Dx, Dy, spread):
    best = (-9, None)
    for j in range(TX.shape[1]):
        for dx, dy in offs:
            v = rev.raw_sn(r, TX[:, j] + Dx + dx, TY[:, j] + Dy + dy)
            if v > best[0]: best = (v, (j, dx, dy))
    return best[0] / spread, best[1]
ny, nx = cube0.shape[1:]
def rand_off(rng, n):
    out = []
    xlo, xhi = bm['x0'] + 8 - TX.min(), bm['x0'] + nx - 8 - TX.max(); ylo, yhi = bm['y0'] + 8 - TY.min(), bm['y0'] + ny - 8 - TY.max()
    while len(out) < n:
        dx = rng.uniform(xlo, xhi); dy = rng.uniform(ylo, yhi)
        if abs(dx) < 40 and abs(dy) < 40: continue
        out.append((float(dx), float(dy)))
    return out
res = dict(sector=sec, cam=cam, ccd=ccd, bins=int(ok.sum()), pred_mid=[float(X[mid, 0] - 44), float(Y[mid, 0])], delta=float(dist[mid, 0]), r=float(rh[mid, 0]), vel=[float(vel[0]), float(vel[1])])
# --- target and chance, no injections
t1 = time.time(); r = mk(cube0.copy())
spread, med, _ = rev.calib(r, TX[:, 0], TY[:, 0]); res['spread'] = float(spread)
zt, wh = box_max(r, 0, 0, spread); j, dx, dy = wh
res.update(z_box=float(zt), best_track=int(sel[j]), best_shift=[float(dx), float(dy)], x_mid_found=float(TX[mid, j] + dx - 44), y_mid_found=float(TY[mid, j] + dy), offset_from_best_orbit_px=[float(TX[mid, j] + dx - TX[mid, 0]), float(TY[mid, j] + dy - TY[mid, 0])])
S_, D_ = rev.stack(r, TX[:, j] + dx, TY[:, j] + dy); res.update(flux=float(S_ / D_), flux_err=float(spread / np.sqrt(D_)))
print('TARGET BOX: largest z', zt, 'flux', res['flux'], '+-', res['flux_err'], 'at trimmed', res['x_mid_found'], res['y_mid_found'], 'offset from best orbit', res['offset_from_best_orbit_px'], f'{time.time()-t1:.0f}s', flush=True)
crng = np.random.default_rng(100 + sec); co = rand_off(crng, 200); cz = []
for k, (Dx, Dy) in enumerate(co):
    cz.append(box_max(r, Dx, Dy, spread)[0])
    if k % 40 == 39: print('chance boxes', k + 1, 'max so far', max(cz), 'median', np.median(cz), f'{time.time()-t1:.0f}s', flush=True)
cz = np.array(cz); res.update(chance_z=cz.tolist(), chance_share=float((cz >= zt).mean()), chance_max=float(cz.max()), chance_median=float(np.median(cz)), chance_p99=float(np.percentile(cz, 99)))
pickle.dump(dict(r={k: v for k, v in r.items() if k not in ('cube', 'sky', 'res', 'bad')}, TX=TX, TY=TY, sel=sel, best=(j, dx, dy), t=t, bary=bary), open(rev.D + f'clean_s{sec}.pkl', 'wb'), protocol=4)
json.dump(res, open(f'step4_s{sec}.json', 'w'), indent=1)
# --- controls: injections before cleaning
irng = np.random.default_rng(200 + sec); io = rand_off(irng, 20); ij = irng.integers(0, TX.shape[1], 20); isub = irng.uniform(-0.5, 0.5, (20, 2)); iflux = [0.30] * 10 + [0.20] * 10
cube = cube0.copy(); sg = 0.65; dtb = np.median(np.diff(t))
for (Dx, Dy), jj, sb, fl in zip(io, ij, isub, iflux):
    vx = np.gradient(TX[:, jj], t); vy = np.gradient(TY[:, jj], t)
    for b in range(len(t)):
        for s in (-1 / 3, 0, 1 / 3):
            x = TX[b, jj] + Dx + sb[0] + vx[b] * s * (1 / 24.) - bm['x0']; y = TY[b, jj] + Dy + sb[1] + vy[b] * s * (1 / 24.) - bm['y0']
            xi, yi = int(round(x)), int(round(y))
            if yi < 5 or xi < 5 or yi > ny - 6 or xi > nx - 6: continue
            yy, xx = np.mgrid[yi - 4:yi + 5, xi - 4:xi + 5]
            cube[b, yi - 4:yi + 5, xi - 4:xi + 5] += fl / 3 * np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / 2 / sg ** 2) / (2 * np.pi * sg ** 2)
ri = mk(cube); inj = []
for (Dx, Dy), jj, sb, fl in zip(io, ij, isub, iflux):
    zi, whi = box_max(ri, Dx, Dy, spread); j2, dx2, dy2 = whi
    err = float(np.hypot(TX[mid, j2] + dx2 - (TX[mid, jj] + sb[0]), TY[mid, j2] + dy2 - (TY[mid, jj] + sb[1])))
    ztrue = float(rev.raw_sn(ri, TX[:, jj] + Dx + sb[0], TY[:, jj] + Dy + sb[1]) / spread)
    inj.append(dict(flux=fl, z_box=float(zi), pos_err_px=err, z_true_track=ztrue, found=bool(zi >= 5 and err <= 2)))
    print('injection', fl, 'z in box', round(zi, 2), 'pos err', round(err, 2), 'z on true track', round(ztrue, 2), flush=True)
res['injections'] = inj; res['found_030'] = int(sum(i['found'] for i in inj if i['flux'] == 0.30)); res['found_020'] = int(sum(i['found'] for i in inj if i['flux'] == 0.20))
res['z_true_030'] = float(np.mean([i['z_true_track'] for i in inj if i['flux'] == 0.30])); res['z_true_020'] = float(np.mean([i['z_true_track'] for i in inj if i['flux'] == 0.20]))
json.dump(res, open(f'step4_s{sec}.json', 'w'), indent=1)
print(json.dumps({k: v for k, v in res.items() if k not in ('chance_z', 'injections')}, indent=1))
