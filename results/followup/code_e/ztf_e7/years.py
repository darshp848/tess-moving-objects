"""One orbit through ZTF, stage by stage: python years.py PEAK LO1,HI1 LO2,HI2 ...  (days from mid-sector)
At every stage the orbit from the stage before predicts the images that are new in this window (S/N within 1.5" of the
predicted path against 200 shifted places); then all images of the window are fitted. Saves stage_k.pkl and years.json."""
import sys, time; from e7 import *; from astropy.time import Time
import requests, csv, io
src = open(W + 'lib/search/followup.py').read(); a_ = 'm = np.abs(s) > 8 * n; return r'; assert src.count(a_) == 1; exec(compile(src[src.index('def ztf_cutouts('):src.index('class YearFit')].replace(a_, a_.replace('8', '5')), 'z5', 'exec'), f.__dict__)
def lister(C, lo, hi, have):
    mj0 = C.T0 - 2400000.5; pos = []; bad = []
    for d in np.arange(max(lo, 58200 - mj0) + 4, hi + 4, 8.):
        if any(abs(d - x) < .1 for x in have['days']): continue
        ra, de, _, _ = C.middle(mj0 + d); s = known.sun_state(C.T0 + d)[0][0] - known.eph()[0, 3].compute(C.T0 + d) / known.AU
        if known.sky2unit(ra, de) @ s / np.linalg.norm(s) < np.cos(np.deg2rad(70)): pos.append((d, ra, de))
    def one(a):
        for k in range(8):
            try:
                r = requests.get('https://irsa.ipac.caltech.edu/ibe/search/ztf/products/sci', params=dict(POS=f'{a[1]:.5f},{a[2]:.5f}', ct='csv'), timeout=(10, 60))
                if r.ok and 'obsjd' in r.text: return a[0], [x for x in csv.DictReader(io.StringIO(r.text)) if abs(float(x['obsjd']) - 2400000.5 - mj0 - a[0]) <= 4.01 and int(x['infobits']) < 33554432]
            except requests.RequestException: pass
            time.sleep(2 + k)
        return a[0], None
    with cf.ThreadPoolExecutor(4) as p:
        for d, L in p.map(one, pos):
            if L is None: bad.append(float(d)); continue
            have['days'].append(float(d))
            for x in L: j = float(x['obsjd']) - 2400000.5; im = f"ztf_{x['filefracday']}_{int(x['field']):06d}_{x['filtercode']}_c{int(x['ccdid']):02d}_o_q{x['qid']}_sciimg.fits"; have['images'][im] = dict(image=im, mjd=j, day=j - mj0, filt=x['filtercode'], exptime=float(x['exptime']), maglim=float(x['maglimit']))
    return bad
def thin(rows, n=8):
    g = {}; [g.setdefault((int(r['mjd']), r['filt']), []).append(r) for r in rows]
    return sorted((r for v in g.values() for r in sorted(v, key=lambda r: -r['maglim'])[:n]), key=lambda r: r['mjd'])
def sample(F, use, steps=240, seed=1):
    """Ensemble sampling of z^2/2 with a wide prior from the last stage. Returns walkers of the second half and their S/N."""
    rng = np.random.default_rng(seed); keep = []; kz = []
    def lp(X): a, b = F.sums(X, use); z = a.sum(0) / np.sqrt(np.maximum(b.sum(0), 1e-9)); e = orbit.pack(F.fr, F.mu + X @ F.L.T, np.zeros(len(X)))['el']['e']; return np.where(e < 1, np.maximum(z, 0)**2 / 2 - .045 * (X**2).sum(1), -1e6), z      # bound orbits only (added 12:49 UTC, after p1)
    X = rng.normal(size=(6000, 6)) * 1.6; l, z = [np.concatenate(v) for v in zip(*[lp(X[k:k + 1000]) for k in range(0, 6000, 1000)])]; k = np.argsort(-l)[:96]; X, l, z = X[k], l[k], z[k]
    for s in range(steps):
        for a, b in ((slice(0, 48), slice(48, None)), (slice(48, None), slice(0, 48))):
            A, B = X[a], X[b]; m = 48
            if s % 3 == 2: j = np.argsort(rng.random((m, 48)), 1)[:, :2]; Y = A + rng.choice([1., .7, .35], (m, 1)) * (B[j[:, 0]] - B[j[:, 1]]); lq = 0.
            else: g = (rng.random(m) + 1)**2 / 2; o = B[rng.integers(48, size=m)]; Y = o + g[:, None] * (A - o); lq = 5 * np.log(g)
            nl, nz = lp(Y); y = np.log(rng.random(m)) < nl + lq - l[a]; X[a] = np.where(y[:, None], Y, A); l[a] = np.where(y, nl, l[a]); z[a] = np.where(y, nz, z[a])
        if s < steps // 2 and s % 20 == 19:
            g = np.argsort(-l)[:24]; b = np.where(l < l.max() - 15)[0]
            if len(b): X[b] = X[rng.choice(g, len(b))] + rng.normal(size=(len(b), 6)) * .02; l[b], z[b] = lp(X[b])
        if s >= steps // 2: keep.append(X.copy()); kz.append(np.c_[l, z])
    kz = np.concatenate(kz); X = np.concatenate(keep); return X, kz[:, 0], kz[:, 1]
def forward(F, use, X, far=False):
    """Highest S/N over the orbits X (first one = best fit), each moved by up to 1.5 arcsec; control: 200 shifts of all."""
    F.sums(X, use); G = [(a * .75, b * .75) for a in range(-2, 3) for b in range(-2, 3) if np.hypot(a, b) <= 2]; g = lambda o: max(F.sn((o[0] + a, o[1] + b)).max() for a, b in G); s = g((0, 0)); one = max(F.sn(q)[0] for q in G); E, N, _ = F.EN; ext = float(max(np.abs(E).max(), np.abs(N).max())); rng = np.random.default_rng(2); c = []; m = F.H - 4; lo = min(6 + ext, .6 * m) if far else 6      # far: controls clear of the bundle (Sector 18 rule)
    while len(c) < 200:
        o = rng.uniform(-m, m, 2)
        if lo < np.hypot(*o) < m: c.append(g(o))
    c = np.array(c); return dict(images=int(use.sum()), orbits=len(X), widest_offset_arcsec=round(ext, 1), sn=round(float(s), 2), best_orbit_only=round(float(one), 2), shifted_median=round(float(np.median(c)), 2), shifted_max=round(float(c.max()), 2), p=round(float((1 + (c >= s).sum()) / 201), 4))
if __name__ == '__main__':
    nm = sys.argv[1]; o = Path(W + 'run/' + nm); h, S = pickle.load(open(o / 'orbit.pkl', 'rb')); have = dict(days=[], images={}); old = np.zeros(0); log = []
    if (o / 'ylist.json').exists(): have = json.load(open(o / 'ylist.json'))
    for k, w in enumerate(sys.argv[2:]):
        lo, hi = map(float, w.split(',')); t0 = time.time(); fn = o / f'stage_{k}.pkl'
        if fn.exists(): S = pickle.load(open(fn, 'rb'))[1]; log = json.load(open(o / 'years.json'))[:k + 1]; continue
        C = f.Cloud(S, 1500, lo - 40, hi + 40, h=4.); mj0 = C.T0 - 2400000.5; q = {d: C.middle(mj0 + d) for d in (lo, hi)}; half = int(max(30, 45 + 30 * max(max(v[2:]) for v in q.values()))); half = min(half, 110)
        bad = lister(C, lo, hi, have); (o / 'ylist.json').write_text(json.dumps(have)); rows = sorted((r for r in have['images'].values() if lo <= r['day'] <= hi), key=lambda r: r['mjd']); rows = thin(rows)
        D = f.ztf_cutouts(C, rows, o / f'cut_{k}.npz', half=half, minlim=20.0, log=print); F = f.YearFit(S, D); new = np.array([not any(a <= d <= b for a, b in [tuple(map(float, v.split(','))) for v in sys.argv[2:2 + k]]) for d in F.day]); r = dict(window=[lo, hi], region_arcmin={d: [round(x, 2) for x in v[2:]] for d, v in q.items()}, half=half, listed=len(rows), used=len(F.day), no_answer=bad)
        if k and new.any(): ix = np.r_[S['chain_z'].argmax(), np.random.default_rng(5).choice(len(S['chain']), 399)]; x = np.linalg.solve(F.L, (S['chain'][ix] - F.mu).T).T; r['predicted_new_images'] = forward(F, new, x, nm.startswith('s18'))
        X, l, z = sample(F, np.ones(len(F.day), bool)); b = l.argmax(); p = F.mu + X @ F.L.T; r['fit'] = dict(sn=round(float(z[b]), 2)); a_, b_ = F.sums(X[b:b + 1], np.ones(len(F.day), bool)); m = F.H - 4; sh = [F.sn((x, y))[0] for x in range(-m, m, 4) for y in range(-m, m, 4) if 8 < np.hypot(x, y) < m]; r['fit'].update(shifted_max=round(float(max(sh)), 2), shifted_n=len(sh)); fl = np.array([v.split('_')[3] for v in F.k])
        r['fit']['mags'] = {c: [int((fl == c).sum()), round(float(a_[fl == c].sum() / np.sqrt(b_[fl == c].sum())), 1), round(float(25 + dict(zg=.5, zr=0., zi=-.2)[c] - 2.5 * np.log10(max(a_[fl == c].sum() / b_[fl == c].sum(), 1e-6))), 2)] for c in sorted(set(fl))}
        g = orbit.pack(F.fr, p, np.zeros(len(p))); r['fit']['elements'] = {c: [round(float(v[b]), 4), round(float(np.median(v)), 4), round(float(v.std()), 4)] for c, v in g['el'].items()}; r['fit']['epoch_jd_tdb'] = float(g['jd'][b]); r['fit']['barycentric_icrf_state'] = g['bary'][b].tolist(); r['seconds'] = round(time.time() - t0); r['when'] = time.ctime()
        S = dict(S, chain=p, chain_z=l); pickle.dump((h, S), open(fn, 'wb')); log.append(r); (o / 'years.json').write_text(json.dumps(log, indent=1)); print(json.dumps(r), flush=True)
