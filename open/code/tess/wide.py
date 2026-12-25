"""Signals without a ground place in another sector: large region, very many orbits.
  wide.py pred SEC CAM CCD NO ...    box and rule -> open/pred/<NO>_tess.md
  wide.py run  SEC CAM CCD NO ...    one load of the chip for all signals named
Orbits: draws of the TESS track (9 arcsec per point), made denser between neighbours in distance and radial speed. Limit = the larger of 6 and the value that 1 in 100 moved bundles reach."""
from second import *
NORB, NMOVE = 300000, 150


def dense(no, n, seed=1):
    C, P = lone(no, 6000, seed); r = np.random.default_rng(seed + 50); u = P[:, 4]; v = P[:, 5] * np.exp(u); q = np.c_[(u - u.mean()) / u.std(), (v - v.mean()) / v.std()]
    from scipy.spatial import cKDTree
    nb = cKDTree(q).query(q, 13)[1]; i = r.integers(len(P), size=n); j = nb[i, r.integers(1, 13, n)]; a = r.uniform(-.3, 1.3, n)[:, None]; k = P[i] + a * (P[j] - P[i]); X, V = C.m.state(k); k = k[(V * V).sum(1) < 2 * cloud.GM / np.linalg.norm(X, axis=1)]; return C, k


class Loose(Bundle):
    def __init__(s, no, sec, n, seed=1, p=None, C=None):
        s.no = no
        if p is None: s.C, s.p = dense(no, n, seed)
        else: s.C, s.p = C, p
        s.S = orbit.pack(s.C.fr, s.p, np.zeros(len(s.p))); s.el = s.S['el']; s.mjd0 = s.C.mjd0; s.O = None; s.o = s.C.o; s.side = 1 if known.mids()[sec] > cloud.tdb(s.mjd0) else -1


def region(no, ch):
    h = known.field(*ch); O = known.tess(ch[0]); w = known.wcs_of(h); b = Loose(no, ch[0], 20000); b.reach(abs((h['t0'] + h['t1']) / 2 + 56999.5 - b.mjd0) + 25); t = np.array([h['t0'] + .3, (h['t0'] + h['t1']) / 2, h['t1'] - .3]); X = np.stack([np.array(known.sky2pix(w, *known.unit2sky(b.O.seen(q + 2457000, O(q))[0]))).T for q in t], 1); return X, ((X > 0) & (X < 2047)).all(2), t


def pred(ch, L):
    for no in L:
        X, on, t = region(no, ch); r = next(q for q in json.load(open(SC / f'plan_{no}.json'))['rows'] if (q['sector'], q['cam'], q['ccd']) == ch); f = R / 'pred' / f'{no}_tess.md'; now = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC'); old = f.read_text() if f.exists() else f'# {no}: places in other TESS sectors, written before those frames were opened\n\nNo astronomer has checked this work. Nothing was sent to anyone. {no} is an open signal, not a confirmed object.\n'
        rows = '\n'.join('| %.2f | %s | %s | %.2f |' % (q, ' / '.join('%.0f' % v for v in np.nanpercentile(X[:, k, 0], [2.5, 50, 97.5])), ' / '.join('%.0f' % v for v in np.nanpercentile(X[:, k, 1], [2.5, 50, 97.5])), on[:, k].mean()) for k, q in enumerate(t))
        f.write_text(old + f"""
## Sector {ch[0]} camera {ch[1]} CCD {ch[2]}, written {now}
No ground place. The bundle comes from the one TESS track (9 arcsec per point) and all bound orbits, so the region is large: {r['len_px']} x {r['wid_px']} px, speed {r['rate'][1]} px/day, expected V {r['V'][1]}.

| BTJD (spacecraft) | x px, 2.5 / 50 / 97.5% | y px | share on the chip |
|---|---|---|---|
{rows}

**Rule.** Survey cleaning, 1 h bins. S/N = best constant-flux sum over about {NORB} orbits; a peak is then followed with finer bundles. Limit: the larger of 6 and the S/N that 1 in 100 of {NMOVE} moved bundles reach (orbits that touch the peak itself left out). Also one orbit through both tracks with a chance of at least 0.01, V within 1.0 mag of the expected value, and not a listed object. Moving stars of the expected V and 0.5 mag fainter are planted at 20 places each. A miss says something only if they come back.
"""); print(f, rows, sep='\n')


def search(F, b, meta, T=None, moves=None, step=20000, src=None):
    """Best sum of the bundle and, for the same orbits, of each moved bundle."""
    lim = T['lim']; best = (-9., -1); ct = np.full(len(moves) if moves is not None else 0, -9.); k = len(F.t) // 2; good = 0
    for a in range(0, len(b.p), step):
        Q = V_q(b, a, step, F); z = (zr(*raw(F, Q), lim) - T['m']) / T['sd']; good += np.isfinite(z).sum(); i = int(np.nan_to_num(z, nan=-9).argmax())
        if z[i] > best[0]: best = (float(z[i]), a + i)
        for n_, o in enumerate(moves if moves is not None else []):
            y = (zr(*raw(F, Q, o), lim) - T['m']) / T['sd']
            if src is not None: y[np.hypot(Q[:, k, 0] + o[0] - src[0], Q[:, k, 1] + o[1] - src[1]) < 12] = np.nan
            ct[n_] = max(ct[n_], np.nan_to_num(y, nan=-9.).max())
    return best, ct, good / len(b.p)


def V_q(b, a, n, F): return CubicSpline(b.V.tn, np.nan_to_num(b.V.X[a:a + n], nan=-999.), axis=-2)(F.t).astype('f4')


def run(ch, L):
    ya, yb = 2048, 0
    for no in L: X, on, t = region(no, ch); y = X[..., 1][(X > 0).all(2) & (X < 2047).all(2)]; lo, hi = np.percentile(y, [2.5, 97.5]); ya, yb = min(ya, lo), max(yb, hi)
    ya, yb = max(0, int((ya - 90) // 128 * 128)), min(2048, int(-(-(yb + 90) // 128) * 128)); log(ch, L, 'rows', ya, yb); d = load_rows(*ch, ya, yb, log=log); meta = json.load(open(d / 'meta.json')); m = 'fast'
    if not (d / 'ok_fast').exists(): clean_rows(d, m, log=log); (d / 'ok_fast').touch()
    F = fld(d, m); BB = {}; P = []; rg = np.random.default_rng(4)
    for no in L:
        t0 = time.time(); r = next(q for q in json.load(open(SC / f'plan_{no}.json'))['rows'] if (q['sector'], q['cam'], q['ccd']) == ch); b = Loose(no, ch[0], NORB); b.V = View(b, meta); k = len(F.t) // 2
        Q = V_q(b, 0, 6000, F); T, _, _ = test(F, Q, 60); mv = offsets(F, Q, NMOVE, 11, 25, (350, 200)); (z, j), ct, good = search(F, b, meta, T, mv); q = V_q(b, j, 1, F)[0]; log(no, 'coarse', round(z, 2), 'at', q[k].round(1), 'moved 50/95/99%', np.percentile(ct, [50, 95, 99]).round(2), f'{time.time()-t0:.0f}s')
        z0 = z; b.pb = b.p[j]
        for sh in (.2, .05):
            sd = (b.p[rg.integers(len(b.p), size=20000)] - b.p[rg.integers(len(b.p), size=20000)]) * sh; near = b.p[np.argsort((((b.p - b.pb) / b.p.std(0))**2).sum(1))[:200]]; c = near.std(0) * (1 if sh == .2 else .3); p = np.r_[b.pb[None], b.pb + rg.normal(size=(20000, 6)) * c, b.pb + (near[rg.integers(200, size=10000)] - near[rg.integers(200, size=10000)]) * sh * 4]; X, W = b.C.m.state(p); p = p[(W * W).sum(1) < 2 * cloud.GM / np.linalg.norm(X, axis=1)]; g = Loose(no, ch[0], 0, p=p, C=b.C); g.V = View(g, meta); (z1, j1), _, _ = search(F, g, meta, T)
            if z1 > z: z, b.pb = z1, p[j1]; q = V_q(g, j1, 1, F)[0]
        _, c2, _ = search(F, b, meta, T, mv, src=q[k]) if z >= 5.5 and (ct > z0 - .3).any() else (0, ct, 0); lim = max(6., float(np.percentile(c2, 99))); k3 = [6, k, -7]; sk = b.V.w.all_pix2world(q[k3], 0); O = known.tess(ch[0]); fl = flux_of(F, q); ex = []
        for t, (ra, de) in zip(np.array(F.t)[k3], sk): ts = t - O(t) @ known.sky2unit(ra, de) / C_; ex.append((ts + 2457000 - 2400000.5 - 69.184 / 86400, float(ra), float(de), 5., np.asarray(O(ts))))
        try: g = orbfit.fit(b.C, ex, p0=b.pb); J = dict(chance=round(g['prob'], 4), chi=round(g['chi'], 2), dof=g['dof'], el=g['el'], res=g['res'])
        except Exception as e: J = repr(e)[:150]
        a, bb = stack.direct(F.N, F.D, q[None, :, 0], q[None, :, 1], np.minimum(np.arange(len(F.t)) * 8 // len(F.t), 7), 8, clean.UN, clean.UD)
        res = dict(no=no, chip=ch, region=[r['len_px'], r['wid_px']], rate=r['rate'][1], orbits=len(b.p), on_good_pixels=round(good, 3), coarse=round(z0, 2), fine=round(z, 2), moved=len(ct), moved_50_95_99=np.percentile(c2, [50, 95, 99]).round(2).tolist(), limit=round(lim, 2), chance=round(float((1 + (c2 >= z0).sum()) / (1 + len(c2))), 4), V=round(float(vmag(fl)), 2), V_expected=r['V'][1], btjd=np.array(F.t)[k3].round(3).tolist(), xy=q[k3].round(1).tolist(), radec=sk.round(5).tolist(), z_eighths=(a[0] / np.sqrt(np.maximum(bb[0], 1e-3)) / T['sd']).round(2).tolist(), joint=J)
        res['listed_near'] = []
        for o in known.load_known(*ch):
            if len(o.get('track', [])) > 1:
                e = np.array(o['track']); dd = np.hypot(np.interp(res['btjd'], e[:, 0], e[:, 1], np.nan, np.nan) - q[k3, 0], np.interp(res['btjd'], e[:, 0], e[:, 2], np.nan, np.nan) - q[k3, 1])
                if np.nanmin(np.r_[dd, 1e9]) < 8: res['listed_near'].append((o['name'], o['V'], dd.round(1).tolist()))
        json.dump(res, open(SC / ('p4_%s_%d_%d_%d.json' % (no, *ch)), 'w'), default=float); log(json.dumps(res, default=float)); BB[no] = (b, res, T)
        X = b.V.X; on = np.where(((X > [15, ya + 15]) & (X < [2032, yb - 15])).all(2).mean(1) > .9)[0]
        for n_ in range(40): i = int(rg.choice(on)); P.append((no, i, r['V'][1] + (.5 if n_ % 2 else 0)))
    for a in 'ND': (d / f'{a}_{m}.npy').unlink()
    old = plant(d, [((lambda t, i=i, b=BB[no][0]: CubicSpline(b.V.tn, np.nan_to_num(b.V.X[i], nan=-999.), axis=0)(t)), float(flux(v))) for no, i, v in P]); clean_rows(d, m, '_inj', log=log); H = fld(d, m, '_inj'); k = len(F.t) // 2
    for no in L:
        b, res, T = BB[no]; mid = b.V.X[:, len(b.V.tn) // 2]; out = []
        for n_, i, v in P:
            if n_ != no: continue
            e = np.where(np.hypot(*(mid - mid[i]).T) < 4)[0]; e = e[e != i]; q = CubicSpline(b.V.tn, np.nan_to_num(b.V.X[e], nan=-999.), axis=-2)(F.t) if len(e) else np.zeros((1, len(F.t), 2)) - 99; z = (zr(*raw(H, q), T['lim']) - T['m']) / T['sd']; out.append((v, round(float(np.nan_to_num(z, nan=-9.).max()), 2), len(e)))      # the planted orbit itself is not used
        res['planted'] = [dict(V=round(v, 2), n=len(s), over_limit=sum(x[1] >= res['limit'] for x in s), median=round(float(np.median([x[1] for x in s])), 2), all=[x[1] for x in s]) for v in sorted({x[0] for x in out}) for s in [[x for x in out if x[0] == v]]]; log(no, [{a: c for a, c in p.items() if a != 'all'} for p in res['planted']]); json.dump(res, open(SC / ('p4_%s_%d_%d_%d.json' % (no, *ch)), 'w'), default=float)
    for a in 'ND': (d / f'{a}_{m}_inj.npy').unlink()


if __name__ == '__main__': (pred if sys.argv[1] == 'pred' else run)(tuple(map(int, sys.argv[2:5])), sys.argv[5:])
