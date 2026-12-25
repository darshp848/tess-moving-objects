"""A signal with ground places followed into another TESS sector.
  second.py pred  NO SEC CAM CCD     writes open/pred/<NO>_tess.md (box, error, rule) - push it before the next step
  second.py run   NO SEC CAM CCD     loads the chip window, sums along the orbit bundle, moved bundles, planted copies, known objects"""
from plan2 import *
from part1 import log, flux_of
import controls, datetime, shutil
orbfit.cloud = cloud; _sx = cloud.site_xyz
def site(x, m): return x if isinstance(x, np.ndarray) else _sx(x, m)
cloud.site_xyz = site


OPEN = dict(C28=1.2)        # probably a comet: orbits up to 1.2 times the escape energy are kept (e somewhat over 1)
def draws(f, n, seed, lim):
    p = np.random.default_rng(seed).multivariate_normal(f['p'], f['C'], n, check_valid='ignore'); X, V = f['cl'].m.state(p); p = p[(V * V).sum(1) < lim * 2 * cloud.GM / np.linalg.norm(X, axis=1)]; return np.r_[f['p'][None], p]


class Bundle:
    """Orbit draws of a fit, with the members that box.View uses."""
    def __init__(s, no, n=6000, seed=1):
        s.C, s.f, _ = bundle(no, 5); P = draws(s.f, n, seed, OPEN.get(no, 1.)); s.p = P; s.no = no; s.S = orbit.pack(s.C.fr, P, np.zeros(len(P))); s.el = s.S['el']; s.mjd0 = s.C.mjd0; s.lo = s.hi = s.S['jd'].mean(); s.O = None; s.o = s.C.o
    def reach(s, span):
        # only the needed side of the time axis
        if s.O is None: j = cloud.tdb(s.mjd0 + s.side * span); a = s.S['jd']; s.O = orbit.Orbits(s.S['bary'], a, min(a.min(), j) - 5, max(a.max(), j) + 5)
def around(b, p0, shrink, sec, n=6000, seed=2):
    """A finer bundle about one orbit of the bundle b (used only to follow a peak that was already found)."""
    c = Bundle.__new__(Bundle); c.C, c.f, c.o, c.mjd0, c.side, c.O, c.no = b.C, b.f, b.o, b.mjd0, b.side, None, b.no; P = p0 + shrink * (draws(b.f, n, seed, 9.) - b.f['p']); X, V = b.C.m.state(P); k = (V * V).sum(1) < OPEN.get(b.no, 1.) * 2 * cloud.GM / np.linalg.norm(X, axis=1); c.p = np.r_[p0[None], P[k]]; c.S = orbit.pack(b.C.fr, c.p, np.zeros(len(c.p))); c.el = c.S['el']; return c
def Bnd(no, sec, **k): b = Bundle(no, **k); b.side = 1 if known.mids()[sec] > cloud.tdb(b.mjd0) else -1; return b
def fmeta(ch): h = known.field(*ch); return dict(sector=ch[0], cam=ch[1], ccd=ch[2], bins=[dict(btjd=t) for t in np.linspace(h['t0'], h['t1'], 40)], h=h)


def pred(no, ch):
    b = Bnd(no, ch[0]); O = known.tess(ch[0]); h = known.field(*ch); w = known.wcs_of(h); t = np.array([h['t0'] + .5, (h['t0'] + h['t1']) / 2, h['t1'] - .5]); b.reach(abs(t[1] + 56999.5 - b.mjd0) + 25); L = []
    for q in t:
        ra, de = known.unit2sky(b.O.seen(q + 2457000, O(q))[0]); x, y = known.sky2pix(w, ra, de); on = (x > 0) & (x < 2047) & (y > 0) & (y < 2047); pc = lambda v, k=4: ' / '.join(f'{z:.{k}f}' for z in np.nanpercentile(v, [.5, 50, 99.5])); L.append(f"| {q:.2f} | {pc(ra)} | {pc(de)} | {pc(x, 1)} | {pc(y, 1)} | {on.mean():.2f} |")
    r = next(q for q in json.load(open(SC / f'plan_{no}.json'))['rows'] if (q['sector'], q['cam'], q['ccd']) == ch); now = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC'); f = R / 'pred' / f'{no}_tess.md'; old = f.read_text() if f.exists() else f'# {no}: places in other TESS sectors, written before those frames were opened\n\nNo astronomer has checked this work. Nothing was sent to anyone. {no} is an open signal, not a confirmed object.\n'
    f.write_text(old + f"""
## Sector {ch[0]} camera {ch[1]} CCD {ch[2]}, written {now}
Orbit: `open/code/orbfit.py` through the TESS track of the signal (S{b.o['sector']} {b.o['cam']}-{b.o['ccd']}, S/N {b.o['z']:.1f}) and {len(b.f['res'])} ground places (fit chance {b.f['prob']:.2f}). Other TESS sectors were not used. Bundle: {len(b.p)} orbits drawn from the errors of the fit (bound; for C28 up to 1.2 times the escape energy).

| BTJD (spacecraft) | RA, 0.5 / 50 / 99.5% | Dec | x px | y px | share on the chip |
|---|---|---|---|---|---|
""" + '\n'.join(L) + f"""

Size at mid-sector (survey's region tool): {r['len_px']} x {r['wid_px']} px, speed {r['rate'][1]} px/day, expected V {r['V'][1]}.
**Rule.** Survey cleaning, 3 h bins. S/N = best constant-flux sum over the bundle, unit from moved bundles. Pass: S/N at least 6, at most 1 in 100 of at least 300 moved bundles as high, one orbit through the track of the signal, the ground places and this track with a chance of at least 0.01, V within 1.0 mag of the expected value. Moving stars of V {r['V'][1]} and of V {r['V'][1] + .5:.2f} are planted in the raw binned frames at 20 or more moved places each. A miss counts against the signal only if 95% of the fainter ones come back at S/N 5 or more and at least 95% of the bundle lies on good pixels.
"""); print(f, *L, sep='\n')


def run(no, ch, n=5000):
    r0 = next(q for q in json.load(open(SC / f'plan_{no}.json'))['rows'] if (q['sector'], q['cam'], q['ccd']) == ch)
    out = SC / ('p3_%s_%d_%d_%d.json' % (no, *ch)); b = Bnd(no, ch[0], n=n); V0 = View(b, fmeta(ch)) if 0 else None; h = known.field(*ch); w = known.wcs_of(h); O = known.tess(ch[0]); b.reach(abs((h['t0'] + h['t1']) / 2 + 56999.5 - b.mjd0) + 25); X = np.concatenate([np.array(known.sky2pix(w, *known.unit2sky(b.O.seen(t + 2457000, O(t))[0]))).T for t in np.linspace(h['t0'], h['t1'], 7)]); X = X[(X > 0).all(1) & (X < 2047).all(1)]
    al = lambda lo, hi, m: (max(0, int((lo - m) // 128 * 128)), min(2048, int(-(-(hi + m) // 128) * 128))); lo, hi = np.percentile(X, [.5, 99.5], axis=0); ca, cb = al(lo[0], hi[0], 170); ya, yb = al(lo[1], hi[1], 170); cols = (ca, cb); log(no, ch, 'rows', ya, yb, 'columns', cols)
    d = load_rows(*ch, ya, yb, log=log, cols=cols); meta = json.load(open(d / 'meta.json')); m = 'slow'
    if not (d / 'ok_slow').exists(): clean_rows(d, m, log=log, cols=cols); (d / 'ok_slow').touch()
    F = fld(d, m, cols=cols); V = View(b, meta); Q = V.q(F.t); T, z, ct = test(F, Q, 600 if len(Q) < 9000 else 300); j = T['j']
    if min(r0['len_px'], 300) * min(r0['wid_px'], 300) > 500 and T['best'] >= 5:       # loose box: follow the peak with a finer bundle; the chance stays that of the coarse search
        for sh in (.15, .04, .01):
            b1 = around(b, b.p[j], sh, ch[0]); V1 = View(b1, meta); Q1 = V1.q(F.t); z1 = (zr(*raw(F, Q1), T['lim']) - T['m']) / T['sd']; i = int(np.nanargmax(z1)); log('   finer bundle', sh, 'S/N', round(float(z1[i]), 2)); b, V, Q, z, j = b1, V1, Q1, z1, i
        T['best_fine'] = round(float(z[j]), 2)
    fl = flux_of(F, Q[j]); k = len(F.t) // 2; r = next(q for q in json.load(open(SC / f'plan_{no}.json'))['rows'] if (q['sector'], q['cam'], q['ccd']) == ch); vp = float(r['V'][1])
    q3 = [4, k, -5]; sk = V.w.all_pix2world(Q[j][q3], 0); T.update(V=round(float(vmag(fl)), 2), V_expected=vp, V_first=b.o['V'], x=Q[j][q3, 0].round(1).tolist(), y=Q[j][q3, 1].round(1).tolist(), btjd=np.array(F.t)[q3].round(3).tolist(), radec=sk.round(5).tolist(), el={q: round(float(b.el[q][j]), 3) for q in ('a', 'e', 'i', 'q', 'r', 'node', 'peri')}); a, bb = stack.direct(F.N, F.D, Q[j:j + 1, :, 0], Q[j:j + 1, :, 1], np.minimum((np.arange(len(F.t)) * 8 // len(F.t)), 7), 8, clean.UN, clean.UD); T['z_eighths'] = (a[0] / np.sqrt(np.maximum(bb[0], 1e-3)) / T['sd']).round(2).tolist()
    # one orbit through everything, this track as three places of 5 arcsec seen from TESS (cube times are barycentric)
    obs = places(no); ex = []
    for t, (ra, de) in zip(np.array(F.t)[q3], sk): ts = t - O(t) @ known.sky2unit(ra, de) / C_; ex.append((ts + 2457000 - 2400000.5 - 69.184 / 86400, float(ra), float(de), 5., np.asarray(O(ts))))
    try: g = orbfit.fit(b.C, obs + ex, p0=b.p[j]); T['joint'] = dict(chance=round(g['prob'], 4), chi=round(g['chi'], 2), dof=g['dof'], el=g['el'], residuals=g['res'])
    except Exception as e: T['joint'] = repr(e)[:200]
    J = dict(no=no, chip=ch, region=[r['len_px'], r['wid_px']], rate=r['rate'][1], bundle_on_chip=r['frac'], test=T); json.dump(J, open(out, 'w'), default=float); log(json.dumps(T, default=float))
    M = SC / ('p1_%d_%d_%d.json' % ch)
    if not M.exists(): json.dump(dict(cols=cols), open(M, 'w')); tmp = 1
    else: tmp = 0
    controls.FIRST[ch[0]] = ch[0] + 1 if ch[0] < 95 else ch[0] - 1
    try: J['controls'] = controls.main(d, ch, m, 4)
    except Exception as e: log('controls', repr(e)[:200])
    if tmp: M.unlink()
    b = Bnd(no, ch[0], n=n); V = View(b, meta); Q = V.q(F.t)
    b2 = Bnd(no, ch[0], n=300, seed=7); V2 = View(b2, meta); O_ = offsets(F, Q, 4000, 3, 14, (400, 150)); keep = []; rg = np.random.default_rng(4); P = []; on = np.where(((V2.X > [ca + 8, ya + 8]) & (V2.X < [cb - 8, yb - 8])).all(2).mean(1) > .95)[0]
    for o in O_:
        i = int(rg.choice(on)); c = V2.X[i, 6] + o
        if len(P) < 60 and ((V2.X[i] + o > [ca + 8, ya + 8]) & (V2.X[i] + o < [cb - 8, yb - 8])).all() and all(np.hypot(*(c - p[3])) > 16 for p in P): P.append((i, o, vp + (.5 if len(P) % 2 else 0), c))
    old = plant(d, [((lambda t, i=i, o=o: V2.q(t, i) + o), float(flux(v))) for i, o, v, _ in P]); clean_rows(d, m, '_inj', log=log, cols=cols); G = fld(d, m, '_inj', cols); res = []
    for i, o, v, c in P: zz = (zr(*raw(G, Q, o), T['lim']) - T['m']) / T['sd']; q = Q + o - (V2.q(G.t, i) + o); nr = np.hypot(q[:, k, 0], q[:, k, 1]) < 3; zz = np.nan_to_num(zz, nan=-9.); e = int(zz.argmax()); res.append((v, round(float(zz[e]), 2), bool(nr[e]), round(float(zz[nr].max()) if nr.any() else -9., 2)))
    J['planted'] = [dict(V=v, n=sum(q[0] == v for q in res), best_at_5=sum(q[0] == v and q[1] >= 5 and q[2] for q in res), best_at_6=sum(q[0] == v and q[1] >= 6 and q[2] for q in res), median_near=round(float(np.median([q[3] for q in res if q[0] == v])), 2), all=[q[1:] for q in res if q[0] == v]) for v in (vp, vp + .5)]
    for p in J['planted']: log('  planted', {a: v for a, v in p.items() if a != 'all'})
    json.dump(J, open(out, 'w'), default=float); (d / 'N_slow_inj.npy').unlink(); (d / 'D_slow_inj.npy').unlink()
    if not os.environ.get('KEEP'): shutil.rmtree(d)
    return J


if __name__ == '__main__': (pred if sys.argv[1] == 'pred' else run)(sys.argv[2], tuple(map(int, sys.argv[3:6])), **(dict(n=int(sys.argv[6])) if len(sys.argv) > 6 else {}))
