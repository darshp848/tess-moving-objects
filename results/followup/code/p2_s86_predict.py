"""Peak 2 of S19 1-2 (848, 803): orbit through the blind TESS peaks of Sectors 19 and 73, carried to other sectors. No pixels read."""
import json, numpy as np
from search import orbit, known, geom, load
C = known.CLIGHT; EP = None
def hit(f, x, y):
    d = json.load(open(f)); h = min(d['peaks']['fwd'], key=lambda h: np.hypot(h['x'] - x, h['y'] - y)); return d, h
obs = []; st = []
for f, x, y in (('results/part-gates/s0019_1_2_fast.json', 848, 803), ('results/part-epoch2/s0073_1_4_fast.json', 418, 1790)):
    try: d, h = hit(f, x, y)
    except FileNotFoundError: d, h = hit(f.replace('_fast', ''), x, y)
    s, c, k = d['sector'], d['cam'], d['ccd']; fd = known.field(s, c, k); w = known.wcs_of(fd); O = known.tess(s); tref = d['tref']; print(s, h['x'], h['y'], h['vx'], h['vy'], 'z', h['z'], 'delta', h.get('delta'))
    # path of the hit itself over the sector: tile path with its orbit
    t = np.linspace(tref - 11, tref + 11, 5); x0, y0 = [int(np.clip(v, 0, 2047)) // 256 * 256 + 128 for v in (h['x'], h['y'])]; tile = geom.Tile(w, x0, y0, t, geom.observer(np.linspace(tref - 14, tref + 14, 60)), tref)
    P = tile.path(h['delta'], h['va'], h['vb']) + [h['x'], h['y']]
    for ti, (px, py) in zip(t, np.atleast_2d(P)):
        ra, de = [float(v) for v in w.all_pix2world([[px, py]], 0)[0]]; n = known.sky2unit(ra, de).ravel(); ts = ti - O(ti) @ n / C; obs.append((ts + 2457000, O(ts), ra, de, 21 * .35)); st.append((h['delta'], n, s))
# start state from Sector 73 (its distance), least squares from several distances
def resid(B, ep):
    q = orbit.Orbits(B, np.full(len(B), ep), min(o[0] for o in obs) - 30, max(o[0] for o in obs) + 30, h=4.); out = []
    for jd, ob, ra, de, e in obs: a, b = known.unit2sky(q.seen(jd, ob)[0]); out += [((a - ra + 180) % 360 - 180) * np.cos(np.radians(de)) * 3600 / e, (b - de) * 3600 / e]
    return np.array(out).T
ep = float(np.floor(obs[7][0])); best = None
n1, o1 = known.sky2unit(*obs[5][2:4]).ravel(), obs[5]; n2, o2 = known.sky2unit(*obs[9][2:4]).ravel(), obs[9]
for dist in (18, 19, 20, 21, 22):
    p1, p2 = o1[1] + dist * n1, o2[1] + dist * n2; v = (p2 - p1) / (o2[0] - o1[0]); x = np.r_[(p1 + p2) / 2, v]; sp = np.r_[np.full(3, 1e-4), np.full(3, 1e-7)]; lam = 1.
    for _ in range(40):
        R = resid(np.vstack([x, x + np.diag(sp), x - np.diag(sp)]), ep); A = ((R[1:7] - R[7:]) / 2).T; c = R[0] @ R[0]; M = A.T @ A
        dx = np.linalg.solve(M + lam * np.diag(np.diag(M)), -A.T @ R[0]); y = x + dx * sp; r = resid(np.vstack([y, y]), ep)[0]; 
        if r @ r < c: x, lam = y, lam / 5; done = c - r @ r < 1e-4
        else: lam *= 6; done = lam > 1e9
        if done: break
    h = known.sun_state(ep); el = orbit.elements((x[:3] - h[0][0])[None], (x[3:] - h[1][0])[None]); print(dist, 'chi2', round(c, 2), {k: round(float(v[0]), 3) for k, v in el.items()})
    if best is None or c < best[0]: best = (c, x, np.linalg.inv(M) * np.outer(sp, sp))
c, x, cov = best; X = np.vstack([x, np.random.default_rng(1).multivariate_normal(x, cov, 999)]); json.dump(dict(epoch_jd=ep, state=x.tolist(), cov=cov.tolist(), chi2=c), open('results/followup/p2_two_sector_orbit.json', 'w'))
q = orbit.Orbits(X, np.full(1000, ep), 2458700, 2461300, h=8.); days = known.sector_days(); mids = known.mids()
for s in sorted(days):
    if s < 40 and s not in (19, 20): continue
    tm = mids[s] - 2457000; ob = known.tess(s); U, d, r = q.seen(mids[s], ob(tm)); a, b = known.unit2sky(U)
    for (cam, _), H in orbit.headers(s, log=lambda *a, **k: None).items():
        if known.sky2unit(H['header']['CRVAL1'], H['header']['CRVAL2']) @ U[:, 0] < np.cos(np.radians(19)): continue
        for (cc, k), H2 in {(cam, 1): H, **orbit.headers(s, (cam,), (2, 3, 4), lambda *a, **k: None)}.items():
            X_, Y_ = known.sky2pix(known.wcs_of(H2), a, b); on = (X_ > 0) & (X_ < 2047) & (Y_ > 0) & (Y_ < 2047)
            if on.mean() > .02: print('S', s, cc, k, 'share', round(on.mean(), 2), 'x y', round(X_[0], 1), round(Y_[0], 1), 'sd', round(X_.std(), 1), round(Y_.std(), 1), 'dist', round(d[0], 2), 'r', round(r[0], 2))
