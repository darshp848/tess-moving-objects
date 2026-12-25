"""Follow one peak of one TESS sector to ground images. Rules: FOLLOW-RULES.md. Read-only queries; nothing is sent to anyone.

    python survey-p/follow.py cloud FIELD.json INDEX [--date 2021-10-01 ...]    orbit cloud, places, other TESS sectors
    python survey-p/follow.py list  NAME      images within 60 days of mid-sector that hold the cloud, with a depth estimate
    python survey-p/follow.py look  NAME      measure, link, count shifted copies
NAME is printed by `cloud` (sSSSS_C_D_mode_INDEX). INDEX counts the forward peaks of the json from 0. Results: survey-p/follow/NAME/.

Cloud. The TESS track enters as three places (start, middle, end of the sector), each with an error of 8 arcsec. A straight line
through them has an error of 4.6 arcsec in place and 0.45 arcsec/day (0.021 px/day) in speed. Prior as in search/orbit.py: bound
orbits, uniform in velocity, flat in ln(distance) from 2 to 250 au. Orbits: survey-p/desk/core.py (n-body, session Q)."""
import csv, io, json, os, sys, time
for _k in ('OPENBLAS_NUM_THREADS', 'NUMBA_NUM_THREADS', 'OMP_NUM_THREADS'): os.environ.setdefault(_k, '1')
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; ROOT = HERE.parent; sys.path[:0] = [str(ROOT), str(HERE), str(HERE / 'desk'), str(ROOT / 'tools/b')]
import core, follow_img as fi
from astropy.time import Time
from scipy.ndimage import maximum_filter, gaussian_filter
from search import known, geom, orbit, followup as fu
AS = core.AS; SITE = dict(G96='G96', DECAM='W84', CFHT='T14', ZTF='I41', ztf='I41'); SIG = 8.; DAYS = 60.
HALF = 400.; STEP = .75; NCOPY = 200; SN = 5.; BLANK = 3.5; RMAX = float(os.environ.get("FOLLOW_RMAX", 120)); REFSN = 5.
log = lambda *a: print(time.strftime('%H:%M:%S', time.gmtime()), *a, flush=True)
wrap = lambda d: (d + 180) % 360 - 180


# ------------------------------------------------------------------ TESS track -> three places
def track(J, h):
    """(jd_tdb at TESS, ra, dec) at start, middle and end. Uses x, y, vx, vy, delta only."""
    s, c, k = J['sector'], J['cam'], J['ccd']; f = known.field(s, c, k); m = ROOT / f'data/s{s:04}_{c}_{k}/meta.json'; m = m if m.exists() else ROOT / f'data/small/s{s:04}_{c}_{k}/meta.json'; w = known.wcs_of(f)
    if m.exists():
        from search.load import get_wcs; w = get_wcs(json.load(open(m)))
    t = np.linspace(f['t0'] + .1, f['t1'] - .1, 41); tref = J['tref']; O = known.tess(s); sun = lambda q: known.sun_state(np.atleast_1d(q) + 2457000.)[0]; obs = lambda q: (O(np.atleast_1d(q)) - sun(q)) if np.ndim(q) else (O(q) - sun(q)[0])
    T = geom.Tile(w, h['x'], h['y'], t, obs, tref); g = np.zeros(2); v = np.array([h['vx'], h['vy']])
    for _ in range(4):               # transverse velocity that gives the mean pixel speed of the peak
        F = lambda g: geom.linear(t, T.path(h['delta'], g[0], g[1]), tref); r = v - F(g); M = np.stack([(F(g + [1e-4, 0]) - F(g)) / 1e-4, (F(g + [0, 1e-4]) - F(g)) / 1e-4], 1); g = g + np.linalg.solve(M, r)
    q = T.path(h['delta'], g[0], g[1]) + [h['x'], h['y']]
    if 'va' in h and 'tx' in h:           # the very path the search summed: parameters in the frame of its tile (as tools/c/from_peak.py)
        T = geom.Tile(w, h['tx'] + 128, h['ty'] + 128, t, obs, tref); q = T.path(h['delta'], h['va'], h['vb']) + [h['x'], h['y']]
    if 'ends' in h: e = np.abs(np.array([np.interp(0, [0], [0])])); d = np.abs(q[[0, -1]] - np.array(h['ends'])).max(); log('  largest distance of the path from the ends given by the search (px): %.2f' % d)
    p = q[[1, 20, 39]]; a = w.all_pix2world(p, 0); tb = t[[1, 20, 39]]; ts = tb - np.array([O(x) @ T.n for x in tb]) / core.C; return ts + 2457000., a[:, 0], a[:, 1]


def tess_set(P):
    if P.get('tess2'): return tess_set(dict(P, tess2=None)) + tess_set(dict(P, tess=P['tess2'], tess2=None))      # a second sector
    t = np.array(P['tess']['jd']); return core.Set(t, core.tess(t), core.unit(np.array(P['tess']['ra']), np.array(P['tess']['dec'])), np.full(len(t), SIG))
def ground_set(G): t = np.array([g['jd'] for g in G]); return core.Set(core.utc2tdb(t), np.concatenate([core.ground(np.array([g['jd']]), SITE[g['archive']]) for g in G]), core.unit(np.array([g['ra'] for g in G]), np.array([g['dec'] for g in G])), np.array([g['sig'] for g in G]))


# ------------------------------------------------------------------ cloud
class Cloud:
    """Orbits allowed by a data set: draws of ln(distance) and radial speed, the other four numbers fitted, weight = likelihood x prior."""
    def __init__(s, S, t0, n=3000, m=4000, seed=0):
        rg = np.random.default_rng(seed); s.S = S; fr = s.fr = core.Frame.__new__(core.Frame); fr.t0 = t0; fr.o0 = core.earth(np.array([t0]))[0]; i = np.argmin(abs(S.t - t0)); fr.F = core.frame(S.u[i]); lo, hi = np.log(2), np.log(250); mu, L = None, None; sun = core.P[int(round(t0 - core.TG)), 0]; sv = (core.P[int(round(t0 - core.TG)) + 1, 0] - core.P[int(round(t0 - core.TG)) - 1, 0]) / 2; z40 = rg.normal(size=(40, 4))      # share of bound orbits at each draw
        for it in range(3):
            if mu is None: ld, u = rg.uniform(lo, hi, m), rg.uniform(-1, 1, m); lq = np.zeros(m)
            else: z = rg.standard_t(4, (m, 2)); q = mu + z @ L.T; ld, u = q.T; lq = -(6 / 2) * np.log(1 + (z ** 2).sum(1) / 4)
            P, X2, V, C4 = np.zeros((m, 6)), np.full(m, np.inf), np.full(m, -np.inf), np.zeros((m, 4, 4))
            for k in np.where((ld > lo) & (ld < hi) & (np.abs(u) < 1))[0]:
                d = np.exp(ld[k]); r = np.linalg.norm(fr.o0 + d * fr.F[2] - sun); ve = np.sqrt(2 * core.GM / r); p = np.array([0, 0, 0, 0, 1 / d, u[k] * ve / d]); w = np.repeat(1 / S.sig, 2); f = lambda p: core.off(p, S, fr).ravel(); y = f(p); A = np.empty((len(y), 4))
                for j, h in enumerate((1e-6, 1e-6, 1e-8, 1e-8)): q = p.copy(); q[j] += h; A[:, j] = (f(q) - y) / h * w
                N = np.linalg.inv(A.T @ A * np.outer(1 / (g := np.sqrt((A ** 2).sum(0))), 1 / g)) / np.outer(g, g)
                for _ in range(2): p[:4] -= N @ (A.T @ (y * w)); y = f(p)
                P[k], X2[k], C4[k] = p, ((y * w) ** 2).sum(), N; z = p[:4] + z40 @ np.linalg.cholesky(N + 1e-30 * np.eye(4)).T; U = z[:, :1] * fr.F[0] + z[:, 1:2] * fr.F[1] + fr.F[2]; nb = ((d * (z[:, 2:3] * fr.F[0] + z[:, 3:4] * fr.F[1] + p[5] * U) - sv) ** 2).sum(1) < ve ** 2; V[k] = -np.inf if not nb.any() else np.log(nb.mean()) - X2[k] / 2 + 2 * ld[k] + np.log(r) + .5 * np.linalg.slogdet(N * 1e10)[1]
            if not np.isfinite(V).any(): raise SystemExit('no bound orbit from 2 to 250 au follows this track: not a Solar System object at this speed and direction')
            V = np.where(np.isfinite(V), V - lq, -np.inf); W = np.exp(V - V.max()); W /= W.sum(); s.neff = 1 / (W ** 2).sum(); q = np.c_[ld, u]; mu = W @ q; c = (W[:, None] * (q - mu)).T @ (q - mu) + np.diag([1e-14, 1e-14]); L = np.linalg.cholesky(c) * 1.2; s.chi2 = float(X2.min())
            if it == 0 and s.neff > 400: break
            if it == 1 and s.neff > 400: break
        k = rg.choice(m, 3 * n, p=W); p = P[k].copy(); p[:, :4] += np.array([np.linalg.cholesky(C4[j] + 1e-30 * np.eye(4)) @ rg.normal(size=4) for j in k]); X = np.array([core.tostate(q, fr.F, fr.o0) for q in p]); sv = (core.P[int(round(t0 - core.TG)) + 1, 0] - core.P[int(round(t0 - core.TG)) - 1, 0]) / 2; b = ((X[:, 3:] - sv) ** 2).sum(1) < 2 * core.GM / np.linalg.norm(X[:, :3] - sun, axis=1);
        if b.sum() < 50 or s.chi2 > 30: raise SystemExit('no bound orbit from 2 to 250 au follows this track (chi-square %.0f): not a Solar System object at this speed and direction' % s.chi2)
        s.p, s.X, s.bound = p[b][:n], X[b][:n], float(b.mean()); s.t0 = t0; s.T0 = t0; s.i = len(s.X)

    def at(s, mjd, site=None):
        """Unit directions (3, n) from a site at an MJD (UTC). Same call as search.followup.Cloud."""
        return s.many(np.array([mjd + 2400000.5]), site)[0].T

    def many(s, jd, site=None):
        jd = np.asarray(jd, float); t = core.utc2tdb(jd); ob = core.ground(jd, SITE[site]) if site else core.earth(t); D = np.array([core.look(x, s.t0, t, ob, core.P, core.MASS) for x in s.X]); return (D / np.linalg.norm(D, axis=2)[..., None]).transpose(1, 0, 2)
    def middle(s, mjd, site=None):
        U = s.at(mjd, site); m = np.median(U, 1); ra, de = known.unit2sky(m / np.linalg.norm(m)); L, W = orbit.region(U); return float(ra), float(de), L * 60, W * 60

    def places(s, jd, sites):
        """Median place and offsets (E, N) of every orbit for many images at once. sites: list of keys of SITE."""
        jd = np.asarray(jd, float); t = core.utc2tdb(jd); ob = np.concatenate([core.ground(jd[i:i + 1], SITE[q]) for i, q in enumerate(sites)]); D = np.array([core.look(x, s.t0, t, ob, core.P, core.MASS) for x in s.X]); D /= np.linalg.norm(D, axis=2)[..., None]; m = np.median(D, 0); m /= np.linalg.norm(m, axis=1)[:, None]; ra = np.degrees(np.arctan2(m[:, 1], m[:, 0])) % 360; de = np.degrees(np.arcsin(m[:, 2])); a = np.degrees(np.arctan2(D[..., 1], D[..., 0])); d = np.degrees(np.arcsin(D[..., 2])); return ra, de, wrap(a - ra) * np.cos(np.radians(de)) * 3600, (d - de) * 3600

    def tess_form(s, V):
        """The dictionary that search.orbit.predict needs."""
        h = s.X.copy(); k = int(round(s.t0 - core.TG)); sun = core.P[k, 0]; sv = (core.P[k + 1, 0] - core.P[k - 1, 0]) / 2; h[:, :3] -= sun; h[:, 3:] -= sv; el = orbit.elements(h[:, :3], h[:, 3:]); o = core.earth(np.array([s.t0]))[0]; return dict(bary=s.X, jd=np.full(len(s.X), s.t0), el=el, delta=np.linalg.norm(s.X[:, :3] - o, axis=1), Rsun=float(np.linalg.norm(o - sun)), V=V)


def tight_cloud(P, G, n=2000, seed=0):
    """Orbits around the best fit (errors taken as Gaussian), for data that fix the orbit well. The sampler of Cloud is made for loose orbits."""
    T = tess_set(P); S = T + ground_set(G); o = one_orbit(P, T, G); fr, p = o['fr'], o['par']; w = np.repeat(1 / S.sig, 2); f = lambda q: core.off(q, S, fr).ravel() * w; J = np.stack([(f(p + h * (np.arange(6) == k)) - f(p - h * (np.arange(6) == k))) / 2 / h for k, h in enumerate((1e-7, 1e-7, 1e-9, 1e-9, 1e-6, 1e-8))], 1); g = np.sqrt((J ** 2).sum(0)); v, U = np.linalg.eigh((J / g).T @ (J / g)); X = p + (np.random.default_rng(seed).normal(size=(n, 6)) / np.sqrt(np.maximum(v, 1e-14))) @ U.T / g
    C = Cloud.__new__(Cloud); C.t0 = C.T0 = fr.t0; C.fr = fr; X = X[(X[:, 4] > 1 / 300) & (X[:, 4] < .5)]; C.X = np.array([core.tostate(q, fr.F, fr.o0) for q in X]); el = C.tess_form(22.)['el']; C.X = C.X[el['e'] < 1]; C.chi2, C.neff = o['chi2'], len(C.X); C.fit = o; return C


def ellipse(E, N):
    """95% ellipse: half axes and position angle of the long one (deg, north through east)."""
    c = np.cov(E, N); v, u = np.linalg.eigh(c); return 2.45 * np.sqrt(max(v[1], 0)), 2.45 * np.sqrt(max(v[0], 0)), float(np.degrees(np.arctan2(u[0, 1], u[1, 1])) % 180)


def region_mask(E, N, X, Y, pad=1.):
    """Smallest set of cells that holds 95% of the orbits, on the grid X, Y (arcsec), widened by `pad` for the star tie."""
    h = X[0, 1] - X[0, 0]; n = X.shape[0]; H, _, _ = np.histogram2d(N, E, bins=[np.r_[Y[:, 0] - h / 2, Y[-1, 0] + h / 2], np.r_[X[0] - h / 2, X[0, -1] + h / 2]]); s = max(pad, .35 * min(E.std(), N.std())); G = gaussian_filter(H, s / h, mode='constant'); v = np.sort(G.ravel())[::-1]; c = np.cumsum(v) / max(len(E), 1); return G >= v[min(np.searchsorted(c, .95), len(v) - 1)] if c[-1] > .95 else None


def out(nm): d = HERE / 'follow' / nm; d.mkdir(parents=True, exist_ok=True); return d
def dump(f, v): f.write_text(json.dumps(v, indent=1, default=lambda o: o.tolist() if hasattr(o, 'tolist') else str(o)))


def cloud_cmd(field, idx, dates=(), sectors=None, name=None):
    J = json.load(open(field)); h = J['peaks']['fwd'][int(idx)]; nm = name or f"s{J['sector']:04}_{J['cam']}_{J['ccd']}_{J['mode']}_{idx}"; jd, ra, de = track(J, h); V = (h.get('vet') or {}).get('V'); V = h.get('V') if V is None else V - .45
    P = dict(name=nm, sector=J['sector'], cam=J['cam'], ccd=J['ccd'], mode=J['mode'], z=h['z'], V=V, x=h['x'], y=h['y'], rate_px_day=float(np.hypot(h['vx'], h['vy'])), tess=dict(jd=jd, ra=ra, dec=de)); P['tess'] = {k: np.asarray(v).tolist() for k, v in P['tess'].items()}; C = cloud_of(P); S = C.tess_form(V); el = S['el']; pc = lambda v: [round(float(q), 3) for q in np.percentile(v, [2.5, 50, 97.5])]
    P.update(t0=C.t0, orbit={k: pc(el[k]) for k in ('a', 'e', 'i', 'q', 'r')}, delta=pc(S['delta']), backward_share=float((el['i'] > 90).mean()), n_eff=float(C.neff), chi2_track=C.chi2); log(nm, 'z', round(h['z'], 1), 'V', V, 'r', P['orbit']['r'], 'i', P['orbit']['i'], 'n_eff', round(C.neff)); P['places'] = []
    D = [Time(d).jd for d in dates] or [C.t0 + d for d in (-60, -40, -20, 0, 20, 40, 60)]; r, d, E, N = C.places(D, ['G96'] * len(D))
    for i, j in enumerate(D): a, b, pa = ellipse(E[:, i], N[:, i]); P['places'].append([Time(j, format='jd').iso[:16], round(r[i], 5), round(d[i], 5), round(a, 1), round(b, 1), round(pa)]); log('  %s UTC  RA %.5f Dec %+.5f  95%% ellipse %.1f x %.1f arcsec, angle %.0f' % tuple(P['places'][-1]))
    dump(out(nm) / 'cloud.json', P)
    if sectors != 'none':
        A = [s for s in range(1, 112) if s != J['sector']] if sectors is None else sectors; Q = orbit.predict({k: (v[:600] if k in ('bary', 'jd', 'delta') else {a: b[:600] for a, b in v.items()} if k == 'el' else v) for k, v in S.items()}, sectors=A, log=None); Q.sort(key=lambda r: -r['frac']); P['tess_sectors'] = Q; dump(out(nm) / 'cloud.json', P)
        for q in Q[:14]: log('  S%d %d-%d share %.2f, region %d x %.0f px, rate %s, V %s' % (q['sector'], q['cam'], q['ccd'], q['frac'], q['len_px'], q['wid_px'], q['rate'][1], q['V'] and q['V'][1]), 'strength about %.1f' % (P['z'] * 10 ** (-.4 * (q['V'][1] - V)) * (1. if q['sector'] > 0 else 1)) if V and q['V'] else '')
    return P


def two_sector(P, n=3000, seed=0):
    """Orbits around the best fit to two TESS tracks, errors taken as Gaussian."""
    S = tess_set(P); fr = core.Frame.__new__(core.Frame); fr.t0 = P['t0']; fr.o0 = core.earth(np.array([fr.t0]))[0]; fr.F = core.frame(S.u[1]); p, c, _ = core.fit(S, core.ranging(S, fr, R=(5, 7, 9, 11, 14, 20, 30, 45)), fr, 100); w = np.repeat(1 / S.sig, 2); f = lambda q: core.off(q, S, fr).ravel() * w; A = np.stack([(f(p + e) - f(p - e)) / 2 / e.max() for e in np.diag([1e-7, 1e-7, 1e-9, 1e-9, 1e-6, 1e-8])], 1); g = np.sqrt((A ** 2).sum(0)); v, U = np.linalg.eigh((A / g).T @ (A / g)); X = p + (np.random.default_rng(seed).normal(size=(n, 6)) / np.sqrt(np.maximum(v, 1e-14))) @ U.T / g; C = Cloud.__new__(Cloud); C.t0 = C.T0 = fr.t0; C.X = np.array([core.tostate(q, fr.F, fr.o0) for q in X if 1 / 300 < q[4] < .5]); C.chi2, C.neff = float(c), len(C.X); el = C.tess_form(22.)['el']; C.X = C.X[el['e'] < 1]; return C


def cloud_of(P, extra=None, n=3000, seed=0):
    if P.get('tess2'): return two_sector(P, n, seed)
    S = tess_set(P); extra = list(P.get('ground', [])) + list(extra or []); S = S + ground_set(extra) if extra else S; t0 = float(np.round(np.mean(P['tess']['jd']) - core.TG) + core.TG); return Cloud(S, t0, n=n, seed=seed)


# ------------------------------------------------------------------ list
def decam_date(e): return float(np.interp(e, *DEC)) if e < DEC[0][-1] else 1e6
DEC = ([775008, 998925, 1004502, 1261923, 1320859, 1326769, 1500000], [58348., 59352.4, 59367.4, 60302., 60546.3, 60564.1, 61150.])     # exposure number -> MJD, rough; checked in the header later


def list_cmd(nm, days=DAYS, skip=0.):
    P = json.load(open(out(nm) / 'cloud.json')); C = cloud_of(P, n=1200); L = []; bad = {}; T = C.t0; mj = T - 2400000.5
    for d in np.arange(-days + 5, days, 10):              # Mt Lemmon; skip: days around mid-sector already done in round 1
        if abs(d) < skip: continue
        r, dd, E, N = C.places([T + d - 5, T + d, T + d + 5], ['G96'] * 3); R = ellipse(E[:, 1], N[:, 1])[0]
        try: Z = fi.catch(r[1], dd[1], T + d - 5, T + d + 5, radius=1.)
        except IOError as e: bad.setdefault('G96', []).append([float(d), str(e)]); Z = []
        mv = max(np.hypot(wrap(r[i] - r[1]), dd[i] - dd[1]) for i in (0, 2)) * 60; L += [dict(z, day=z['jd'] - T, region=round(R, 1), depth=21. if z['image'].startswith('g96') else 20.4, slack=round(mv, 1)) for z in Z]
    log('  Mt Lemmon', len(L), 'images'); n0 = len(L)
    import requests
    seen = {}
    for d in np.arange(-days, days + .1, 10):                   # Legacy Surveys viewer: DECam
        if abs(d) < skip: continue
        r, dd, E, N = C.places([T + d], ['DECAM']); k = (round(r[0], 1), round(dd[0], 1))
        for a in (-.1, .1) if False else (0,):
            if k in seen: continue
            try: q = fi.get('https://www.legacysurvey.org/viewer/ccds/', dict(ralo=r[0] - .12, rahi=r[0] + .12, declo=dd[0] - .12, dechi=dd[0] + .12, layer='ls-dr11')).json()['polys']
            except (IOError, ValueError) as e: bad.setdefault('DECAM', []).append([float(d), str(e)]); continue
            seen[k] = q
    U = {x['name']: x for q in seen.values() for x in q}; near = [n for n in U if n.startswith('decam') and abs(decam_date(int(n.split()[1].split('-')[0])) - mj) < days + 45]; log('  DECam CCDs in the viewer near the path', len(U), 'by exposure number near the sector', len(near))
    from matplotlib.path import Path as Poly
    for n in near:                                           # true time from the header, then is the place on the chip?
        v = dict(archive='DECAM', layer='ls-dr11', ccd=n, image=n)
        try: j, x = decam_time(v)
        except Exception as e: bad.setdefault('DECAM', []).append([n, str(e)[:80]]); continue
        if abs(j - T) > days or abs(j - T) < skip: continue
        r, dd, E, N = C.places([j], ['DECAM']); a, d = fi.off(r[0], dd[0], E[:, 0], N[:, 0]); f = Poly(np.array(U[n]['radecs'])).contains_points(np.c_[a, d]).mean()
        if f > .3: L.append(dict(v, jd=j, day=j - T, exptime=x, filt=n[-1], share=round(float(f), 2), region=round(ellipse(E[:, 0], N[:, 0])[0], 1), depth=round({'g': 23.9, 'r': 23.5, 'i': 23., 'z': 22.3}.get(n[-1], 21.5) + 1.25 * np.log10(x / 90), 1)))
    log('  DECam', len(L) - n0, 'images'); n0 = len(L)
    try:                                                      # CFHT and everything else at CADC
        c, b = fu.cadc_list(C, int(days), log=lambda *a, **k: None); bad.update({'CADC': b} if b else {})
        c = [x for x in c if abs(x['day']) >= skip]
        for x in c:
            if x['instrument'] == 'MegaPrime' and x['exptime'] >= 20 and x['public'] <= time.strftime('%Y-%m-%d') and x['filt'][:1] in 'griz': L.append(dict(region=round(ellipse(*[q[:, 0] for q in C.places([x['mjd'] + 2400000.5], ['CFHT'])[2:]])[0], 1), archive='CFHT', image=x['image'], jd=x['mjd'] + 2400000.5 + x['exptime'] / 2 / 86400, day=x['day'], exptime=x['exptime'], filt=x['filt'], share=x['share'], depth=round((24. if x['filt'][:1] in 'gr' else 23.3 if x['filt'][:1] == 'i' else 22.) + 1.25 * np.log10(x['exptime'] / 100), 1)))
        other = [x for x in c if x['instrument'] != 'MegaPrime']
    except Exception as e: bad['CADC'] = str(e)[:100]; other = []
    log('  CFHT MegaCam', len(L) - n0, 'images; other instruments at CADC', sorted({x['instrument'] for x in other}))
    save = lambda Z: dump(out(nm) / 'list.json', dict(asked=time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime()), t0=T, images=sorted(L, key=lambda v: v['jd']), ztf=Z, other=other, no_answer=bad))
    save(None); g = {}       # the ZTF list is slow and is made by the step `ztf`
    for v in L: g.setdefault((v['archive'] + v['image'][:3] * (v['archive'] == 'G96'), int(v['jd'] - .2)), []).append(v)
    for (a, k), q in sorted(g.items(), key=lambda t: t[0][1]): log('   ', a, Time(k + .7, format='jd').iso[:10], len(q), 'images, single-image depth', q[0]['depth'], 'region', q[0].get('region'), 'arcsec, filters', sorted({str(x['filt']) for x in q}))
    PL = []
    for (a, k), q in sorted(g.items(), key=lambda t: t[0][1]):
        j = float(np.mean([x['jd'] for x in q])); r, d, E, N = C.places([j], [q[0]['archive']]); PL.append(dict(archive=a, utc=Time(j, format='jd').iso[:16], images=len(q), ra=round(float(r[0]), 5), dec=round(float(d[0]), 5), ellipse_arcsec_and_angle=[round(float(v), 1) for v in ellipse(E[:, 0], N[:, 0])], opened='no'))
    dump(out(nm) / 'places.json', dict(written=time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime()), note='predicted places before any image was opened', places=PL))
    if bad: log('  no answer:', json.dumps(bad)[:400])


def ztf_list(C, T, days=35):
    """IRSA list of ZTF exposures at the middle of the cloud, 10 days at a time. IRSA breaks off many connections: 6 tries each."""
    from concurrent.futures import ThreadPoolExecutor
    D = np.arange(-days + 5, days, 10.); r, dd, _, _ = C.places(T + D, ['ZTF'] * len(D))
    def one(i):
        try: return list(csv.DictReader(io.StringIO(fi.get('https://irsa.ipac.caltech.edu/ibe/search/ztf/products/sci', dict(POS=f'{r[i]:.5f},{dd[i]:.5f}', ct='csv', WHERE=f'obsjd>{T+D[i]-5} and obsjd<={T+D[i]+5}'), tries=6, timeout=40, ok=lambda z: 'obsjd' in z.text).text)))
        except IOError as e: return str(e)
    with ThreadPoolExecutor(3) as p: R = list(p.map(one, range(len(D))))
    Z = [dict(image=f"ztf_{x['filefracday']}_{int(x['field']):06d}_{x['filtercode']}_c{int(x['ccdid']):02d}_o_q{x['qid']}_sciimg.fits", mjd=float(x['obsjd']) - 2400000.5, day=float(x['obsjd']) - T, filt=x['filtercode'], exptime=float(x['exptime']), maglim=float(x['maglimit'])) for q in R if not isinstance(q, str) for x in q if int(x['infobits']) < 33554432]
    return sorted(Z, key=lambda z: z['mjd']), [[float(d), q] for d, q in zip(D, R) if isinstance(q, str)]


def decam_time(v):
    f = fi.W / 'decam_times.json'; D = json.loads(f.read_text()) if f.exists() else {}; e = v['ccd'].split()[1].split('-')[0]
    if e not in D:
        import gzip; from astropy.io import fits
        b = fi.get(f"https://www.legacysurvey.org/viewer/image-data/{v['layer']}/{v['ccd'].replace(' ', '-')}").content; h = fits.open(io.BytesIO(gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b)); g = lambda k: h[-1].header.get(k, h[0].header.get(k)); D[e] = [float(g('MJD-OBS')) + 2400000.5 + float(g('EXPTIME')) / 172800, float(g('EXPTIME'))]; f.write_text(json.dumps(D))
    return D[e]


# ------------------------------------------------------------------ look
def nights(L, C):
    """Groups of images: same camera, same night. Deep single exposures (DECam, CFHT) are added over one night as well."""
    g = {}
    for v in L: g.setdefault((v['archive'] + v['image'][:3], int(v['jd'] - .2)) if v['archive'] == 'G96' else (v['archive'], int(v['jd'] - .2)), []).append(v)
    return [sorted(q, key=lambda v: v['jd']) for _, q in sorted(g.items(), key=lambda t: t[0][1])]


def measure_night(Q, C, half, nref=10, shift=(0., 0.)):
    """S/N map on a grid that moves with the middle of the cloud. Returns a dict, or a text when the night cannot be used."""
    ar = Q[0]['archive']; STEP = .75 if ar == 'G96' else .5; Q = Q if ar == 'G96' else sorted(sorted(Q, key=lambda v: -v['depth'])[:5], key=lambda v: v['jd']); ra, de, E, N = C.places([v['jd'] for v in Q], [ar] * len(Q)); r0, d0 = fi.off(np.mean(ra[0] + wrap(ra - ra[0])), de.mean(), shift[0], shift[1]); I, why = fi.load(Q, r0, d0, half + 25); I = [m for m in I if m.zpsd < .6]
    if len(I) < (3 if ar == 'G96' else 1): return f'{len(I)} good images of {len(Q)} {why[:2]}'
    at = {v['jd']: fi.off(a, d, shift[0], shift[1]) for v, a, d in zip(Q, ra, de)}; jm = float(np.mean([m.jd for m in I])); g = np.arange(-half, half + 1e-6, STEP); X, Y = np.meshgrid(g, g)
    if ar == 'G96': R = [v for v in fi.catch(r0, d0, Time('2019-11-20').jd, Time('2026-11-01').jd, radius=.5) if abs(v['jd'] - jm) > 4 and v['image'][:3] == Q[0]['image'][:3]]
    elif ar == 'DECAM': R = [dict(archive='DECAM', layer='ls-dr11', ccd=n['name'], image=n['name'], jd=2400000.5 + decam_date(int(n['name'].split()[1].split('-')[0]))) for n in fi.get('https://www.legacysurvey.org/viewer/ccds/', dict(ralo=r0 - .001, rahi=r0 + .001, declo=d0 - .001, dechi=d0 + .001, layer='ls-dr11')).json()['polys'] if n['name'].startswith('decam') and n['name'][-1] in 'griz']; R = [v for v in R if abs(v['jd'] - jm) > 45]; R.sort(key=lambda v: v['ccd'][-1] != Q[0]['filt']); nref = 5
    else: R = [v for v in cfht_at(r0, d0) if abs(v['jd'] - jm) > 4]; R.sort(key=lambda v: v['filt'][:1] != Q[0]['filt'][:1]); nref = 5
    if ar == 'G96': R.sort(key=lambda v: abs(v['jd'] - jm))
    R, _ = fi.load(R[:nref], r0, d0, half + 25); med = np.median([m.zp - 2.5 * np.log10(m.sd * m.fwhm / m.scale) for m in I]); R = [m for m in R if m.zp - 2.5 * np.log10(m.sd * m.fwhm / m.scale) > med - .8]
    if len(R) < 2: return f'only {len(R)} images of other nights'
    b, t, _, _ = fi.combine(R, lambda m: (r0, d0), X, Y); G = I[0].G; e, n = wrap(I[0].gr - r0) * np.cos(np.radians(d0)) * 3600, (I[0].gd - d0) * 3600; mk = np.zeros(X.shape, bool); fw = np.median([m.fwhm for m in I])
    for a, c, q in zip(e, n, G[:, 4]):
        rr = 6 + 3 * (17 - q) if q < 17 else 1.6 * fw if q < 20 else 1.1 * fw; i0, i1, j0, j1 = [int(np.clip(np.floor((v + half) / STEP), 0, len(g))) for v in (a - rr, a + rr + STEP, c - rr, c + rr + STEP)]
        if i0 < i1 and j0 < j1: mk[j0:j1, i0:i1] |= np.hypot(X[j0:j1, i0:i1] - a, Y[j0:j1, i0:i1] - c) < rr
    st = b / t; g0 = np.isfinite(st) & ~mk; mk |= ~(np.abs(st) < BLANK * max(1., 1.4826 * np.median(abs(st[g0])))); fix_ = np.where(mk, np.nan, b); t_ = float(np.nanmedian(t))
    def static(m, dx=0., dy=0.):         # the fixed sky under the moving grid of this image; one bad corner makes the value bad
        from scipy.ndimage import map_coordinates
        a, d = at[m.jd]; de_, dn_ = (wrap(a - r0) * np.cos(np.radians(d0)) * 3600 + dx) / STEP, ((d - d0) * 3600 + dy) / STEP; k, l = np.indices(X.shape); return map_coordinates(fix_, [k + dn_, l + de_], order=1, cval=np.nan)
    map_ref = lambda t: t * max(1., 1.4826 * np.median(abs(st[g0])))      # error of the reference sum, with its measured scatter
    SM = {m.jd: static(m) for m in I}; f, s, A, V = fi.combine(I, lambda m: at[m.jd], X, Y, static=lambda m: SM[m.jd]); nv = (V > 0).sum(0); err = np.hypot(s, t_); z = f / err; ok = np.isfinite(z) & (nv >= max(1, int(np.ceil(.6 * len(I))))); ns = max(1.4826 * np.median(abs(z[ok] - np.median(z[ok]))), .9); z = z / ns; err = err * ns
    c = []; tr = map_ref(t); pk = [q for q in zip(*np.where(ok & (z >= SN) & (z == maximum_filter(np.nan_to_num(np.where(ok, z, -9), nan=-9), 7))))]
    for j, i in pk:
        a = A[:, j, i]; w = V[:, j, i]; k = np.argsort(-a * np.sqrt(w))[1:]; sb = float((a[k] * w[k]).sum() / np.sqrt(max(w[k].sum(), 1e-30)) / ns) if len(I) > 1 else None
        if not f[j, i] / tr[j, i] >= REFSN or len(I) > 1 and (sb < 3 or (w > 0).sum() < 2): continue
        sky = {m.jd: SM[m.jd][j, i] for m in I}; J_ = [m for m, q in zip(I, w) if q > 0]; S_ = lambda m: sky[m.jd]; g3 = np.arange(-1.2, 1.21, .3); gx, gy = np.meshgrid(X[j, i] + g3, Y[j, i] + g3); ff, ss, _, _ = fi.combine(J_, lambda m: at[m.jd], gx, gy, static=S_)
        if not np.isfinite(ff / ss).any(): continue
        q = np.unravel_index(np.nanargmax(ff / ss), ff.shape); x, y = float(gx[q]), float(gy[q]); wd = [float((lambda r: r[0][0, 0] / r[1][0, 0])(fi.combine(J_, lambda m: at[m.jd], np.array([[x, x + 1.], [x, x + 1.]]), np.array([[y, y], [y + 1., y + 1.]]), k_, static=S_))) for k_ in (.5, 1., 2.)]
        if max(wd[0], wd[2]) > 1.2 * wd[1]: continue          # sharper (cosmic ray) or wider (residue, galaxy) than a star
        c.append(dict(E=x, N=y, sn=round(float(z[j, i]), 2), ref_sn=round(float(f[j, i] / tr[j, i]), 1), sn_without_best=None if sb is None else round(sb, 2), G=round(float(22 - 2.5 * np.log10(max(f[j, i], 1e-6))), 2), sig=round(float(np.hypot(fw / 2.355 * 1.414 / z[j, i], .2)), 2)))
    jw = np.array([m.jd for m in I]); r1, d1, E1, N1 = C.places([jm], [ar]); d5 = float(22 - 2.5 * np.log10(5 * np.nanmedian(err[ok]))); return dict(step=STEP, archive=ar, jd=jm, utc=Time(jm, format='jd').iso[:16], images=[m.v['image'] for m in I], others=len(R), fwhm=round(float(fw), 2), depth5=round(d5, 2), blank=round(float(ok.mean()), 2), ra=float(r1[0]), dec=float(d1[0]), E=E1[:, 0], N=N1[:, 0], X=X, Y=Y, z=np.where(ok, z, np.nan).astype('f4'), f=np.where(ok, f, np.nan).astype('f4'), e=np.where(ok, err, np.nan).astype('f4'), cands=c)


def cfht_at(ra, de):
    q = f"SELECT o.observationID,p.energy_bandpassName,p.time_bounds_lower,p.time_exposure FROM caom2.Observation AS o JOIN caom2.Plane AS p ON o.obsID=p.obsID WHERE INTERSECTS(CIRCLE('ICRS',{ra:.4f},{de:.4f},0.02),p.position_bounds)=1 AND o.instrument_name='MegaPrime' AND p.time_exposure>=60 AND p.calibrationLevel=2"
    return [dict(archive='CFHT', image=x['observationID'], jd=float(x['time_bounds_lower']) + 2400000.5, filt=x['energy_bandpassName'], exptime=float(x['time_exposure'])) for x in csv.DictReader(io.StringIO(fi.get('https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/argus/sync', dict(LANG='ADQL', FORMAT='csv', QUERY=q)).text))]


def place_of(n, c, o=(0, 0)): r, d = fi.off(n['ra'], n['dec'], c['E'] - o[0], c['N'] - o[1]); return dict(archive=n['archive'], jd=n['jd'], ra=float(r), dec=float(d), sig=c['sig'])


def one_orbit(P, T, G):
    """Best bound orbit through the TESS track and ground places. Returns chance of the chi-square, orbit, residuals.
    A free fit runs off to unbound orbits (the radial speed is hardly measured), so speeds above escape speed cost chi-square."""
    from scipy.stats import chi2; from scipy.optimize import least_squares
    S = T + ground_set(G); fr = core.Frame.__new__(core.Frame); fr.t0 = P['t0']; fr.o0 = core.earth(np.array([fr.t0]))[0]; fr.F = core.frame(T.u[1]); k = int(round(fr.t0 - core.TG)); sun = core.P[k, 0]; sv = (core.P[k + 1, 0] - core.P[k - 1, 0]) / 2; w = 1 / S.sig[:, None]; sc = np.array([1e-5, 1e-5, 1e-6, 1e-6, .01, 1e-4]); best = None
    def fun(q):
        p = q * sc; p[4] = np.clip(p[4], 1 / 400, 1.); X = core.tostate(p, fr.F, fr.o0); v = ((X[3:] - sv) ** 2).sum() * np.linalg.norm(X[:3] - sun) / 2 / core.GM; return np.r_[(core.off(p, S, fr) * w).ravel(), 40 * max(0., v - .97)]
    st = core.ranging(S, fr, R=(5, 7, 10, 14, 19, 25, 32, 40, 50, 62, 78, 100)); st.sort(key=lambda p: (fun(p / sc) ** 2).sum()); st = st[:4]      # several distances: one start can stop at the escape-speed wall
    for p in st:
        r = least_squares(fun, p / sc, max_nfev=100, x_scale='jac')
        if best is None or 2 * r.cost < best[0]: best = 2 * r.cost, r.x * sc
        if best[0] < 4: break
    X = core.tostate(best[1], fr.F, fr.o0); el = core.elements(X, fr.t0); return dict(p=float(chi2.sf(best[0], 2 * len(S.t) - 6)) if el['e'] < 1.0 else 0., chi2=float(best[0]), el=el, res=core.off(best[1], S, fr).round(2).tolist(), par=best[1], fr=fr)


def link(P, T, M, o=(0., 0.), V=None):
    """Largest set of nights whose candidates inside the region (moved by o) lie on one orbit with the TESS track."""
    L = []
    for i, n in enumerate(M):
        for c in n['cands']:
            x, y = [int(round((c[k] - o[j] - n['X'][0, 0]) / n['step'])) for j, k in enumerate('EN')]
            if 0 <= y < n['mask'].shape[0] and 0 <= x < n['mask'].shape[1] and n['mask'][y, x] and (V is None or -1.4 < c['G'] - V < 1.1): L.append((i, c))
    best = dict(nights=len({i for i, _ in L}) and 1, inside=len(L), set=[], p=None)
    for a in range(len(L)):
        for b in range(a + 1, len(L)):
            if L[a][0] == L[b][0] or abs(L[a][1]['G'] - L[b][1]['G']) > 1.: continue
            K = [L[a], L[b]]; r = one_orbit(P, T, [place_of(M[i], c, o) for i, c in K])
            if r is None or r['p'] < .01: continue
            for c in sorted((q for q in L if q[0] not in (L[a][0], L[b][0])), key=lambda q: -q[1]['sn']):
                if c[0] in {i for i, _ in K}: continue
                q = one_orbit(P, T, [place_of(M[i], c_, o) for i, c_ in K + [c]])
                if q and q['p'] >= .01: K.append(c); r = q
            if len(K) > best['nights'] or (len(K) == best['nights'] and (best['p'] is None or r['p'] > best['p'])): best = dict(nights=len(K), inside=len(L), set=K, p=r['p'], orbit=r)
    return best


def usable(n, o=(0., 0.)):
    """Share of the region, moved by o, that has a value on this night."""
    if 'pts' not in n: j, i = np.where(n['mask']); k = np.linspace(0, len(j) - 1, min(len(j), 400)).astype(int); n['pts'] = j[k], i[k]
    j, i = n['pts'][0] + int(round(o[1] / n['step'])), n['pts'][1] + int(round(o[0] / n['step'])); m = n['z'].shape[0]; g = (j >= 0) & (j < m) & (i >= 0) & (i < m); return float((np.isfinite(n['z'][np.clip(j, 0, m - 1), np.clip(i, 0, m - 1)]) & g).mean())


def shifts(M, lim):
    """Shifts of the whole track on a lattice whose step is wider than the longest region, so that no two copies (nor a copy and the real
    place) share sky on any night. At most NCOPY, chosen at random."""
    d = max(max(np.ptp(n['X'][n['mask']]), np.ptp(n['Y'][n['mask']])) for n in M) + 6; k = int(lim // d); L = [(i * d, j * d) for i in range(-k, k + 1) for j in range(-k, k + 1) if i or j]; return [L[i] for i in np.random.default_rng(11).permutation(len(L))]


def pooled(P, T, M, V, k, ntry=80):
    """Chance that false spots alone give k nights on one orbit, from the number of spots per area on each night (a model, not a count).
    Rate of a night = (spots of the right brightness outside the region + 1) / usable area outside x usable area of the region. Spots of different
    nights are taken as independent. Share of random sets that pass one orbit and equal brightness: ntry random sets for each combination."""
    from itertools import combinations
    rg = np.random.default_rng(12); R = []
    for n in M:
        g = np.isfinite(n['z']); a = n['step'] ** 2; m = n['mask']; ins = lambda c: m[tuple(int(np.clip(round((c[q] - n['X'][0, 0]) / n['step']), 0, len(m) - 1)) for q in 'NE')]; q = [c for c in n['cands'] if (V is None or -1.4 < c['G'] - V < 1.1) and not ins(c)]; A, B = (g & m).sum() * a, (g & ~m).sum() * a; j, i = np.where(g & m); R.append(dict(rate=(len(q) + 1) / B * A, pool=q or [dict(G=V or 21.7, sig=.3, sn=5.)], cells=(j, i), n=n, regions=B / max(A, 1)))
    tot = 0.; det = []
    if k > 3: k = 3
    for S in combinations([x for x in R if len(x['cells'][0])], k):
        ok = 0
        for _ in range(ntry):
            G, mg = [], []
            for x in S: c = dict(x['pool'][rg.integers(len(x['pool']))]); t = rg.integers(len(x['cells'][0])); c['E'], c['N'] = float(x['n']['X'][0, x['cells'][1][t]]), float(x['n']['Y'][x['cells'][0][t], 0]); G.append(place_of(x['n'], c)); mg.append(c['G'])
            if np.ptp(mg) <= 1.: ok += one_orbit(P, T, G)['p'] >= .01
        p = float(np.prod([1 - np.exp(-x['rate']) for x in S])) * (ok + 1) / (ntry + 1); tot += p; det.append([[x['n']['utc'][:10] for x in S], round(ok / ntry, 2), float('%.2g' % p)])
    return min(1., tot), dict(spots_per_region=[[x['n']['utc'][:10], x['n']['archive'], round(x['rate'], 3), round(x['regions'])] for x in R], sets=det)


def summed(M, U, o=(0., 0.)):
    """Best sum of light over all nights along any orbit of the cloud, places moved by o. No S/N limit per night. Each night gives its highest
    S/N within 1.5 arcsec of the orbit (cut at 8, so that one bright moving source cannot carry the sum), weighted by its depth."""
    a = b = 0.
    for n, (E, N) in zip(M, U): x, y = [np.rint((q + c - n['X'][0, 0]) / n['step']).astype(int) for c, q in zip(o, (E, N))]; m = n['zm'].shape[0]; g = (x >= 0) & (x < m) & (y >= 0) & (y < m); z = np.where(g, n['zm'][np.clip(y, 0, m - 1), np.clip(x, 0, m - 1)], -9); w = 10 ** (.4 * (n['depth5'] - 22)); ok = z > -9; a, b = a + np.where(ok, z, 0) * w, b + ok * w ** 2
    s = np.where(b > 0, a / np.sqrt(np.maximum(b, 1e-30)), -9); k = int(s.argmax()); return float(s[k]), k


def look_cmd(nm, shift=(0., 0.), tag='look', maxnights=14, ztf=False):
    """shift: move the whole test to an empty place (arcsec). It is part of the test of this program."""
    P = json.load(open(out(nm) / 'cloud.json')); L = json.load(open(out(nm) / 'list.json'))['images']; C = cloud_of(P); T = tess_set(P); T = T + ground_set(P['ground']) if P.get('ground') else T; V = P['V']; far = [v for v in L if v.get('region', 0) > RMAX]; Q = nights([v for v in L if v.get('region', 0) <= RMAX], C); Q.sort(key=lambda q: (-(q[0]['depth'] >= 22), abs(q[0]['jd'] - P['t0']))); M, rep = [], [dict(archive=v['archive'], night=Time(v['jd'], format='jd').iso[:10], note='region larger than %.0f arcsec, not opened' % RMAX) for v in far[::4]]; t0 = time.time()
    for q in Q[:maxnights]:
        import pickle; pk = fi.W / 'nights' / f"{nm}_{shift[0]:.0f}_{shift[1]:.0f}_{q[0]['image'][:24].replace(' ', '_')}.pkl"; pk.parent.mkdir(exist_ok=True)
        try:
            if pk.exists(): n = pickle.load(open(pk, 'rb'))
            else: n = measure_night(q, C, HALF, shift=shift); pickle.dump(n, open(pk, 'wb'))
        except Exception as e: n = repr(e)[:150]
        if isinstance(n, str): rep.append(dict(night=Time(q[0]['jd'], format='jd').iso[:10], archive=q[0]['archive'], note=n)); log('  ', rep[-1]); continue
        n['mask'] = region_mask(n['E'], n['N'], n['X'], n['Y'])
        if n['mask'] is not None and np.isfinite(n['z'][n['mask']]).mean() < .3: rep.append(dict(night=n['utc'], archive=n['archive'], note='less than 30% of the region is usable (edge, stars)', depth5=n['depth5'])); log('  ', rep[-1]); continue
        if n['mask'] is None: rep.append(dict(night=n['utc'], archive=n['archive'], note='region larger than the image')); continue
        M.append(n); a, b, pa = ellipse(n['E'], n['N']); log('  %s %s images %d + %d of other nights, FWHM %.1f, S/N 5 at G %.2f, blank %.2f, ellipse %.0f x %.0f, S/N>=5 on the map %d' % (n['utc'], n['archive'], len(n['images']), n['others'], n['fwhm'], n['depth5'], n['blank'], a, b, len(n['cands'])), '%.0f s' % (time.time() - t0))
    if not M: dump(out(nm) / f'{tag}.json', dict(nights=rep, result='no usable night')); log('no usable night'); return None
    D = cloud_of(P, n=20000, seed=5); r_, d_, E_, N_ = D.places([n['jd'] for n in M], [n['archive'] for n in M]); U = [(E_[:, i] + wrap(r_[i] - n['ra']) * np.cos(np.radians(n['dec'])) * 3600, N_[:, i] + (d_[i] - n['dec']) * 3600) for i, n in enumerate(M)]
    for n in M: n['zm'] = maximum_filter(np.nan_to_num(np.clip(n['z'], -9, 8), nan=-9.), 5)
    B = link(P, T, M, V=V); S0, k = summed(M, U); rg = np.random.default_rng(11); R = 25 + max(ellipse(n['E'], n['N'])[0] for n in M); own = [usable(n) for n in M]; cp = []; sm = []; tried = 0
    for o in shifts(M, HALF - 25):
        if len(cp) >= NCOPY: break
        tried += 1
        if any(usable(n, o) < .8 * u for n, u in zip(M, own)): continue      # a copy must have the same usable area
        cp.append(link(P, T, M, o, V)['nights']); sm.append(summed(M, U, o)[0])
    cp, sm = np.array(cp), np.array(sm); r = dict(name=nm, when=time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime()), shift=list(shift), nights_used=len(M), copies=len(cp), hits_inside=B['inside'], linked_nights=B['nights'], copies_with_1_or_more=int((cp >= 1).sum()), copies_with_2_or_more=int((cp >= 2).sum()), copies_as_good=int((cp >= max(B['nights'], 1)).sum()), chance_two_nights_anywhere=round(float((cp >= 2).mean()), 4) if len(cp) else None, sum_sn=round(S0, 2), sum_copies_max=round(float(sm.max()), 2) if len(sm) else None, sum_copies_median=round(float(np.median(sm)), 2) if len(sm) else None, sum_copies_as_good=int((sm >= S0).sum()))
    r['chance_counted'] = (1 + int((cp >= B['nights']).sum())) / (1 + len(cp)) if B['nights'] >= 2 else None; r['chance_model'], r['chance_model_detail'] = pooled(P, T, M, V, max(B['nights'], 2)); r['chance_kind'] = 'counted on independent copies' if len(cp) >= 100 else 'model from spots per area; fewer than 100 independent copies'
    # the larger of count and model when 100 or more copies exist; else the model, and no copy at all may pass
    r['chance_seen_again'] = None if B['nights'] < 2 else max(r['chance_counted'], r['chance_model']) if len(cp) >= 100 else (r['chance_model'] if not (cp >= B['nights']).any() else max(r['chance_counted'], r['chance_model'])); r['nights'] = rep + [dict(utc=n['utc'], jd=n['jd'], archive=n['archive'], images=n['images'], others=n['others'], depth5=n['depth5'], blank=n['blank'], pred=[n['ra'], n['dec']], ellipse=[round(v, 1) for v in ellipse(n['E'], n['N'])], region_blank=round(float(np.isfinite(n['z'][n['mask']]).mean()), 2), sn5_on_map=len(n['cands'])) for n in M]
    if B['nights'] >= 2:
        G = [place_of(M[i], c) for i, c in B['set']]; o = B['orbit']; r['hits'] = [dict(utc=M[i]['utc'], **{k: c[k] for k in ('sn', 'sn_without_best', 'G', 'E', 'N')}, ra=g['ra'], dec=g['dec'], archive=g['archive'], jd=g['jd'], sig=g['sig']) for (i, c), g in zip(B['set'], G)]; r['orbit'] = dict(p_chi2=o['p'], chi2=o['chi2'], **o['el']); r['residuals_arcsec'] = o['res']; D = cloud_of(P, G, n=800, seed=3); used = {i for i, _ in B['set']}; r['other_nights_at_new_place'] = []
        el = D.tess_form(V)['el']; r['orbit_cloud'] = {q: [round(float(v), 2) for v in np.percentile(el[q], [2.5, 50, 97.5])] for q in ('a', 'e', 'i', 'q', 'r')}; Gm = np.mean([c['G'] for _, c in B['set']])
        for i, n in enumerate(M):
            if i in used: continue
            a, d, E, N = D.places([n['jd']], [n['archive']]); e, nn = wrap(a[0] - n['ra']) * np.cos(np.radians(d[0])) * 3600, (d[0] - n['dec']) * 3600; x, y = [int(round((v - n['X'][0, 0]) / n['step'])) for v in (e, nn)]; el_ = ellipse(E[:, 0], N[:, 0]); h = int(np.ceil(max(el_[0], .8) / n['step'])); q = n['z'][max(0, y - h):y + h + 1, max(0, x - h):x + h + 1]; r['other_nights_at_new_place'].append(dict(utc=n['utc'], archive=n['archive'], region=round(el_[0], 1), usable=round(float(np.isfinite(q).mean()), 2) if q.size else 0., expected_sn=round(5 * 10 ** (.4 * (n['depth5'] - Gm)), 1), best_sn=None if not np.isfinite(q).any() else round(float(np.nanmax(q)), 1)))
    E = r.get('other_nights_at_new_place', []); against = sum(1 for e in E if e['best_sn'] is not None and e['usable'] >= .8 and e['expected_sn'] >= 6 and e['best_sn'] < 2.5); r['nights_against'] = against; r['passes_rules'] = bool(B['nights'] >= 2 and r['chance_seen_again'] < .01 and against <= (B['nights'] - 1) // 2)
    if ztf: r['ztf'] = ztf_cmd(nm, C)
    dump(out(nm) / f'{tag}.json', r); log(nm, tag, {k: v for k, v in r.items() if k not in ('nights', 'hits', 'residuals_arcsec', 'name', 'when')})
    for h in r.get('hits', []): log('   hit', h)
    return r


def ztf_cmd(nm, C=None):
    """ZTF difference images added along the cloud (search/followup.ztf_stack). Support only: a sum is not `seen again`."""
    P = json.load(open(out(nm) / 'cloud.json')); C = cloud_of(P, n=3000); r = {}; f = out(nm) / 'ztf_list.json'
    if not f.exists() or json.load(open(f))['no_answer']: Z, bad = ztf_list(C, C.t0); dump(f, dict(images=Z, no_answer=bad))
    q = json.load(open(f)); Z = q['images']; r['images_in_list'] = len(Z); r['days_without_answer'] = [b[0] for b in q['no_answer']]; log('  ZTF', len(Z), 'images in the list, no answer for days', r['days_without_answer'])
    for w in fu.WIN:
        try: r[f'{w:.0f}d'] = fu.ztf_stack(C, [q for q in Z if abs(q['day']) <= w], inject=(21.5, 22.))
        except Exception as e: r[f'{w:.0f}d'] = repr(e)[:150]
        log('  ZTF +-%d d' % w, json.dumps(r[f'{w:.0f}d'], default=float)[:600])
    dump(out(nm) / 'ztf.json', r); return r


if __name__ == '__main__':
    import argparse
    A = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); A.add_argument('cmd', choices=('cloud', 'list', 'look', 'ztf')); A.add_argument('what'); A.add_argument('index', nargs='?', default='0'); A.add_argument('--date', nargs='*', default=[]); A.add_argument('--nosectors', action='store_true'); A.add_argument('--name'); A.add_argument('--days', type=float, default=DAYS); A.add_argument('--skip', type=float, default=0.); A.add_argument('--maxnights', type=int, default=14); a = A.parse_args()
    if a.cmd == 'cloud': cloud_cmd(a.what, a.index, a.date, 'none' if a.nosectors else None, a.name)
    if a.cmd == 'list': list_cmd(a.what, a.days, a.skip)
    if a.cmd == 'look': look_cmd(a.what, maxnights=a.maxnights)
    if a.cmd == 'ztf': ztf_cmd(a.what)
