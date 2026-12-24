"""Orbits allowed by one track in a cleaned cube, where they go in other TESS sectors, and a targeted test there.

    from search import orbit
    S = orbit.posterior(F, hit)                 # F = stack.Field(dir, mode); hit = one entry of peaks_*.json
    P = orbit.predict(S)                        # list of sectors and CCDs, with pixel, rate, V and region size
    T = orbit.targeted(31, 1, 2, S)             # after load.main(31, 1, 2) and clean.run(...) have been run

Posterior. Six parameters at the reference time: position, apparent angular velocity, ln(distance), radial speed /
distance. log L = z^2 / 2 (z > 0), z = S/N summed along the two-body path seen from TESS with light time. This is the
likelihood maximised over a constant flux. It treats the peak as real: it says which orbits fit, never whether there is
an object. The chain is kept on the peak (z above half of the best). Prior: uniform in velocity inside the escape sphere (e < 1), flat in ln(distance) from 0.8 to 300 au. No
preference for low inclination or for circular orbits. The prior decides most of what one sector cannot measure
(radial speed), so the long-range regions depend on it.

Times. Cube times are TDB corrected to the barycentre; they are changed back to spacecraft time here. Epoch `jd` of the
samples is the time the light left the object, one value per sample.
"""
import json, re, time
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from . import geom, known
GM = known.GMS; C = known.CLIGHT; DEG = 180 / np.pi
DMIN, DMAX = .8, 300.
ZCAP = 30.      # above this S/N the likelihood is flattened: leftover position errors of some 0.05 px then dominate
_days = known.sector_days


def sector_days():
    """known.sector_days covers 1-55. This adds every later sector in the public bucket."""
    f = known.CACHE / 'sector_days_late.json'; r = dict(_days())
    if not f.exists():
        s = sorted(int(m[1]) for p in known.ls('tess/public/ffi/', '/') if (m := re.search(r'/s(\d{4})/$', p)))
        s = [x for x in s if 55 < x < 1000]
        one = lambda q: [d for y in known.ls(f'tess/public/ffi/s{q:04}/', '/') for d in known.ls(y, '/')]
        with ThreadPoolExecutor(6) as p: f.write_text(json.dumps(dict(zip(s, p.map(one, s)))))
    r.update({int(k): v for k, v in json.loads(f.read_text()).items() if v}); return r


known.sector_days = sector_days       # field(), mids() and tess() look the name up at call time


def drift(meta, x, y, n=15):
    """(time, dx, dy): how far a fixed star near pixel (x, y) moves against the reference frame of the cube, from the
    WCS that SPOC fitted to n single frames. Differential velocity aberration moves stars by some tenths of a pixel in a
    sector and load.py does not register the frames."""
    from . import load
    s, c, k = meta['sector'], meta['cam'], meta['ccd']; f = known.CACHE / f'wcs_s{s:04}_{c}_{k}.json'
    if not f.exists():
        K = load.frames(s, c, k); K = [K[int(j)] for j in np.linspace(5, len(K) - 6, 2 * n)]; H = []
        def one(q):
            h = known.header1(known.get(known.S3 + q, headers={'Range': 'bytes=0-287999'}).content)
            return None if h is None or h.get('DQUALITY', 0) or 'SIP' not in str(h.get('CTYPE1')) else [(h['TSTART'] + h['TSTOP']) / 2, h.tostring(sep='\n')]
        with ThreadPoolExecutor(6) as p: H = [h for h in p.map(one, K) if h]
        f.write_text(json.dumps(H))
    w0 = load.get_wcs(meta); sky = w0.all_pix2world([[x, y]], 0); H = json.loads(f.read_text())
    return np.array([[t, *(load.get_wcs(dict(wcs=h)).all_world2pix(sky, 0)[0] - [x, y])] for t, h in H])


# ------------------------------------------------------------------ path of a bound orbit across one sector
class Model:
    """Pixel paths of many orbits over one sector, around pixel (x, y)."""

    def __init__(self, F, x, y, register=True):
        self.F = F; T = geom.Tile(F.w, x, y, F.t, F.obs, F.tref); self.co, self.n, self.e, self.q = T.co, T.n, T.e, T.q; self.c = np.array([x, y]); self.fiterr = T.fiterr
        O = known.tess(F.meta['sector']); s = lambda t: known.sun_state(np.atleast_1d(t) + 2457000)
        ts = F.t - O(F.t) @ self.n / C; self.t0 = float(F.tref - O(F.tref) @ self.n / C)
        self.drift = np.zeros((len(F.t), 2))
        if register: d = drift(F.meta, x, y); self.drift = np.c_[[np.polyval(np.polyfit(d[:, 0] - F.tref, d[:, i], 3), F.t - F.tref) for i in (1, 2)]].T
        self.dt = ts - self.t0; self.R = O(ts) - s(ts)[0]; self.R0 = O(self.t0) - s(self.t0)[0][0]; self.V0 = O(self.t0, 1) - s(self.t0)[1][0]

    def state(self, p):
        """Heliocentric position and velocity when the light left. p (n, 6): a, b, da, db, ln delta, vr/delta."""
        d = np.exp(p[:, 4:5]); u = self.n + p[:, 0:1] * self.e + p[:, 1:2] * self.q
        X = self.R0 + d * u; V = self.V0 + d * (p[:, 2:3] * self.e + p[:, 3:4] * self.q + p[:, 5:6] * u); return X, V

    def sky(self, p):
        X, V = self.state(p); l0 = np.linalg.norm(X - self.R0, axis=1)[:, None] / C; tau = self.dt[None] * np.ones((len(p), 1))
        r = np.linalg.norm(X, axis=1); u = (GM / r**3)[:, None]; s = ((X * V).sum(1) / r**2)[:, None]; w = ((V * V).sum(1) / r**2)[:, None] - u
        for k in range(3):                       # f and g series to fifth order, light time by iteration
            f = 1 - u * tau**2 / 2 + u * s * tau**3 / 2 + (u * u + 3 * u * (w - 5 * s * s)) * tau**4 / 24
            g = tau - u * tau**3 / 6 + u * s * tau**4 / 4
            D = f[..., None] * X[:, None] + g[..., None] * V[:, None] - self.R
            if k < 2: tau = self.dt - np.sqrt((D * D).sum(-1)) / C + l0
        return D

    def path(self, p):
        D = self.sky(p); z = D @ self.n; return geom.Tile.basis(D @ self.e / z, D @ self.q / z) @ self.co + self.c + self.drift

    def match(self, Q, ld, gd):
        """Orbit with given ln(delta), vr/delta whose path follows the pixel path Q (T, 2)."""
        p = np.zeros((len(ld), 6)); p[:, 4], p[:, 5] = ld, gd; A = np.linalg.pinv(np.c_[np.ones(len(self.dt)), self.dt]); J = np.linalg.inv(self.co[1:3] * 100)
        for _ in range(4):
            k = np.einsum('ij,njk->nik', A, Q - self.path(p)) @ J; p[:, :2] += k[:, 0]; p[:, 2:4] += k[:, 1]
        return p, np.abs(Q - self.path(p)).max((1, 2))


def hit_path(F, h, sign=1):
    T = F.tile_of(h)
    return sign * T.path(h['delta'], h['va'], h['vb']) + [h['x'], h['y']]


def zscore(F, Q, norm):
    from .clib import direct
    from . import clean
    a, b = direct(F.N, F.D, Q[..., 0], Q[..., 1], np.zeros(len(F.t), 'i4'), 1, clean.UN, clean.UD)
    return np.where(b[:, 0] > norm[2], (a[:, 0] / np.sqrt(np.maximum(b[:, 0], 1e-3)) - norm[0]) / norm[1], 0.)


def tile_norm(F, h):
    """Mean, spread at the speed of the hit, and least weight of the S/N in its tile, as the search used them."""
    f = F.d / f'peaks_{F.mode}_fwd.json'; J = json.load(open(f)) if f.exists() else {}; x, y = (h['tx'], h['ty']) if 'tx' in h else [int(np.clip(h[c], 0, 2047)) // 256 * 256 for c in 'xy']; q = J.get(f'{x}_{y}')
    if q is None: return 0., .8, 1.
    sd = q['sd']
    if np.ndim(sd): sd = float(np.interp(np.hypot(*geom.linear(F.t, hit_path(F, h), F.tref)), np.linspace(*F.cfg['rate'], len(sd)), sd))
    return q['mean'], sd, q['dmin']


def elements(X, V):
    """Heliocentric a, e, i (ecliptic J2000), q, node, argument of perihelion, r. Arrays (n, 3)."""
    r = np.linalg.norm(X, axis=1); ce, se = np.cos(known.EPS), np.sin(known.EPS); R = np.array([[1, 0, 0], [0, ce, se], [0, -se, ce]]); X, V = X @ R.T, V @ R.T
    h = np.cross(X, V); hh = np.linalg.norm(h, axis=1); ev = np.cross(V, h) / GM - X / r[:, None]; e = np.linalg.norm(ev, axis=1); a = 1 / (2 / r - (V * V).sum(1) / GM)
    N = np.c_[-h[:, 1], h[:, 0]]; node = np.arctan2(N[:, 1], N[:, 0]); L = np.arctan2((np.c_[-np.sin(node), np.cos(node)] * ev[:, :2]).sum(1) * h[:, 2] / hh + ev[:, 2] * np.hypot(*N.T) / hh, (np.c_[np.cos(node), np.sin(node)] * ev[:, :2]).sum(1))
    return dict(a=a, e=e, i=np.arccos(h[:, 2] / hh) * DEG, q=hh**2 / GM / (1 + e), node=node * DEG % 360, peri=L * DEG % 360, r=r)


def pack(fr, q, z):
    """Samples in the parameters of Model (fr = S['frame']) as heliocentric and barycentric ICRF states (au, au/day)."""
    M = Model.__new__(Model); M.__dict__.update(fr); X, V = M.state(q); dl = np.linalg.norm(X - M.R0, axis=1); jd = 2457000 + M.t0 - dl / C; s, sv = known.sun_state(jd)
    return dict(p=q, z=z, jd=jd, helio=np.c_[X, V], bary=np.c_[X + s, V + sv], delta=dl, el=elements(X, V))


def posterior(F, hit, n=400, walkers=128, steps=1500, seed=0, sign=1, log=print):
    rng = np.random.default_rng(seed); M = Model(F, hit['x'], hit['y']); norm = tile_norm(F, hit); Q = hit_path(F, hit, sign); t0 = time.time()

    def lp(p):
        d = np.exp(p[:, 4]); X, V = M.state(p); r = np.linalg.norm(X, axis=1); vv = (V * V).sum(1); ve = np.sqrt(2 * GM / r)
        ok = (d > DMIN) & (d < DMAX) & (vv < ve**2) & (np.abs(p[:, :2]).max(1) < .003); z = np.zeros(len(p)); out = np.full(len(p), -np.inf)
        if ok.any(): z[ok] = zscore(F, M.path(p[ok]), norm); out[ok] = np.maximum(z[ok], 0)**2 / 2 * soft + 3 * np.log(d[ok] / ve[ok])
        return out, z
    soft = 1.
    # starts: many distances and radial speeds, each fitted to the found path
    ld = np.repeat(np.log(np.geomspace(1, 200, 75)), 15); vr = np.tile(np.linspace(-.9, .9, 15), 75); d = np.exp(ld)
    p, miss = M.match(Q, ld, vr * np.sqrt(2 * GM / np.linalg.norm(M.R0 + d[:, None] * M.n, axis=1)) / d)
    l, z = lp(p); w = np.where(np.isfinite(l), l, -1e9); w = np.exp((w - w.max()) / 4); k = rng.choice(len(p), walkers, p=w / w.sum())
    sc = np.array([3e-5, 3e-5, 1.5e-6, 1.5e-6, .02, 1e-5]); P = p[k] + rng.normal(size=(walkers, 6)) * sc; l, z = lp(P)
    for _ in range(30):
        b = ~np.isfinite(l)
        if not b.any(): break
        P[b] = p[rng.choice(len(p), b.sum(), p=w / w.sum())] + rng.normal(size=(b.sum(), 6)) * sc; l[b], z[b] = lp(P[b])
    ch = np.empty((steps, walkers, 6)); zz = np.empty((steps, walkers)); ll = zz.copy(); acc = 0; half = walkers // 2
    floor = 0.
    for s in range(steps):
        if s < steps // 3 and s % 100 == 99:       # burn-in only: walkers lost in empty sky restart from good ones
            floor = .5 * max(z.max(), 0); soft = min(1., (ZCAP / max(z.max(), 1.))**2); l, z = lp(P); g = np.where(l > l.max() - 25)[0]
            for _ in range(20):
                b = np.where(~np.isfinite(l) | (z < floor) | (l < l.max() - 40))[0]
                if not len(b): break
                P[b] = P[rng.choice(g, len(b))] + .1 * rng.normal(size=(len(b), 6)) * sc; l[b], z[b] = lp(P[b])
        for a, b in ((slice(0, half), slice(half, None)), (slice(half, None), slice(0, half))):
            A, B = P[a], P[b]; m = len(A)
            if s % 5 == 4:                         # differential step, helps along curved ridges
                j = np.argsort(rng.random((m, len(B))), 1)[:, :2]; N = A + rng.choice([1., .7, .35], (m, 1)) * (B[j[:, 0]] - B[j[:, 1]]); lq = 0.
            else:
                g = (rng.random(m) + 1)**2 / 2; o = B[rng.integers(len(B), size=m)]; N = o + g[:, None] * (A - o); lq = 5 * np.log(g)
            nl, nz = lp(N); nl = np.where(nz < floor, -np.inf, nl); y = np.log(rng.random(m)) < nl + lq - l[a]; P[a] = np.where(y[:, None], N, A); l[a] = np.where(y, nl, l[a]); z[a] = np.where(y, nz, z[a]); acc += y.mean() / 2
        ch[s], zz[s], ll[s] = P, z, l
        if s % 1000 == 999: log(f'  step {s+1} acceptance {acc/(s+1):.2f} median z {np.median(z):.2f} {time.time()-t0:.0f} s', flush=True)
    burn = steps // 3; c = ch[burn:]; T, W, _ = c.shape
    tau = [autocorr(c[..., k]) for k in range(6)]; half_d = [float(np.median(c[:T // 2, :, 4])), float(np.median(c[T // 2:, :, 4]))]
    flat = c.reshape(-1, 6); zf = zz[burn:].ravel(); k = rng.choice(len(flat), n, replace=False)
    fr = {a: getattr(M, a) for a in ('R0', 'V0', 'n', 'e', 'q', 't0')}; S = pack(fr, flat[k], zf[k]); S.update(frame=fr, chain=flat, chain_z=zf, best=pack(fr, flat[zf.argmax()][None], np.array([zf.max()])))
    S['sector'] = F.meta['sector']; S['cam'], S['ccd'] = F.meta['cam'], F.meta['ccd']; S['t0'] = M.t0; S['V'] = hit.get('V'); sd = M.sky(flat[k])[:, len(F.t) // 2]
    S['Rsun'] = float(np.linalg.norm(M.R0)); pc = lambda v: [round(float(x), 4) for x in np.percentile(v, [2.5, 16, 50, 84, 97.5])]
    u = M.n + flat[k][:, :1] * M.e + flat[k][:, 1:2] * M.q; ra, dec = known.unit2sky((u / np.linalg.norm(u, axis=1)[:, None]).T)
    S['summary'] = dict(percentiles='2.5 16 50 84 97.5', a=pc(S['el']['a']), e=pc(S['el']['e']), i=pc(S['el']['i']), q=pc(S['el']['q']), Q=pc(S['el']['a'] * (1 + S['el']['e'])), r=pc(S['el']['r']), delta=pc(S['delta']),
                        ra=pc(ra), dec=pc(dec), z=pc(S['z']), zmax=float(zf.max()), autocorr=[round(float(t)) for t in tau], n_eff=round(T * W / max(tau)), acceptance=round(acc / steps, 2),
                        delta_halves=[round(np.exp(h), 3) for h in half_d], start_fit_px=float(miss.min()), poly_err_px=float(M.fiterr), btjd_sc=M.t0)
    return S


def autocorr(x):
    """Integrated autocorrelation time (steps), averaged over walkers."""
    x = x - x.mean(); n = len(x); f = np.fft.rfft(x, 2 * n, axis=0); a = np.fft.irfft(np.abs(f)**2, axis=0)[:n].mean(1); a = a / a[0]; t = 2 * np.cumsum(a) - 1
    k = np.where(np.arange(n) > 5 * t)[0]; return t[k[0]] if len(k) else t[-1]


# ------------------------------------------------------------------ long-range motion
class Orbits:
    """Numerical orbits (Sun, 8 planets, DE440) of samples whose epochs differ by minutes."""

    def __init__(self, bary, jd, lo, hi, h=2., keep=1):
        t = np.floor(np.mean(jd)); P = np.ascontiguousarray(bary[:, :3].T); V = np.ascontiguousarray(bary[:, 3:].T); A = np.empty_like(P)
        # move every sample to one epoch: at most a few days, second-order step with the local acceleration, repeated
        dt = t - jd; m = 24
        for k in range(m):
            tm = jd + (k + .5) * dt / m; B = known.bodies(np.array([tm.mean()]))[0]; H = dt / m; known.acc(P + V * H / 2, B, known.MASS, A); P, V = P + V * H + A * H * H / 2, V + A * H
        out = {0: (P, V)}
        for sg, end in ((1, hi), (-1, lo)):
            p, v = np.ascontiguousarray(P), np.ascontiguousarray(V); N = max(0, int(np.ceil((end - t) * sg / h)) + 1); B = known.bodies(t + sg * h / 2 * np.arange(2 * N + 1))
            for k in range(N):
                p, v = known.rk4(p, v, np.ascontiguousarray(B[2 * k:2 * k + 3]), known.MASS, sg * h)
                if (k + 1) % keep == 0 or keep == 1: out[sg * (k + 1)] = (p, v)
        self.k = np.array(sorted(out)); self.t = t + h * self.k; self.X = np.array([out[k][0] for k in self.k]); self.V = np.array([out[k][1] for k in self.k])

    def at(self, jd):
        """Barycentric positions (3, n) at jd (scalar, or one per sample)."""
        jd = np.broadcast_to(np.asarray(jd, float), (self.X.shape[2],)); k = np.clip(np.searchsorted(self.t, jd) - 1, 0, len(self.t) - 2); j = np.arange(len(jd)); h = self.t[k + 1] - self.t[k]; s = (jd - self.t[k]) / h
        return ((1 + 2 * s) * (1 - s)**2 * self.X[k, :, j].T + s * (1 - s)**2 * h * self.V[k, :, j].T + s * s * (3 - 2 * s) * self.X[k + 1, :, j].T + s * s * (s - 1) * h * self.V[k + 1, :, j].T)

    def seen(self, jd, obs):
        """Unit directions, distance from the observer, distance from the Sun, at spacecraft time jd."""
        d = np.linalg.norm(self.at(jd) - obs[:, None], axis=0)
        for _ in range(3): X = self.at(jd - d / C); D = X - obs[:, None]; d = np.linalg.norm(D, axis=0)
        return D / d, d, np.linalg.norm(X - known.sun_state(jd)[0][0][:, None], axis=0)


def headers(sector, cams=(1, 2, 3, 4), ccds=(1,), log=print):
    out = {}
    def one(j):
        for i in range(3):
            try: return known.field(sector, *j)
            except Exception as e: err = e
        log(f'  no header for {sector} {j}: {str(err)[:80]}', flush=True)
    J = [(c, k) for c in cams for k in ccds]
    with ThreadPoolExecutor(4) as p:
        for j, f in zip(J, p.map(one, J)):
            if f: out[j] = f
    return out


def region(u):
    """Size of a cloud of directions (3, n), in degrees: 95% length and 95% width across a fitted curve."""
    m = u.mean(1); m /= np.linalg.norm(m); e = np.cross([0, 0, 1.], m); e /= np.linalg.norm(e); q = np.cross(m, e); z = np.maximum(u.T @ m, .05); Y = np.c_[u.T @ e / z, u.T @ q / z] * DEG; Y = Y - np.median(Y, 0)
    U = np.linalg.svd(Y - Y.mean(0), full_matrices=False)[2]; L, W = (Y @ U.T).T; W = W - np.polyval(np.polyfit(L, W, 3), L); f = lambda v: float(np.diff(np.percentile(v, [2.5, 97.5]))[0]); return f(L), f(W)


def predict(S, sectors=None, V=None, min_frac=.01, log=print):
    """One row per CCD that holds at least min_frac of the samples at mid-sector."""
    days = sector_days(); sectors = [s for s in (sectors or sorted(days)) if s in days]; T = known.mids(); V = V if V is not None else S.get('V'); jd = [T[s] for s in sectors]
    O = Orbits(S['bary'], S['jd'], min(jd) - 20, max(jd) + 20); phase = lambda r, d, R: known.vmag(0., .15, 0, r, d, R); r0 = S['el']['r']; V0 = phase(r0, S['delta'], S['Rsun']); rows = []; nohdr = []
    for s in sectors:
        H = headers(s, log=log)
        if not H: nohdr.append(s); continue
        f = next(iter(H.values())); tm = (f['t0'] + f['t1']) / 2; ob = known.tess(s); u, d, r = O.seen(tm + 2457000, ob(tm)); ra, dec = known.unit2sky(u); m = u.mean(1) / np.linalg.norm(u.mean(1)); L, W = region(u)
        cams = [c for (c, _), h in H.items() if (np.cos(np.deg2rad(19)) < known.sky2unit(h['header']['CRVAL1'], h['header']['CRVAL2']) @ u).any()]
        if not cams: continue
        Vs = None if V is None else V + phase(r, d, np.linalg.norm(ob(tm) - known.sun_state(tm + 2457000)[0][0])) - V0; far = O.seen(tm + 2457000.5, ob(tm + .5))[0]; ends = [O.seen(t + 2457000, ob(t))[0] for t in (f['t0'], f['t1'])]
        for (c, k), h in {**{j: H[j] for j in H if j[0] in cams}, **headers(s, cams, (2, 3, 4), log)}.items():
            w = known.wcs_of(h); x, y = known.sky2pix(w, ra, dec); on = (x > -.5) & (x < 2047.5) & (y > -.5) & (y < 2047.5)
            if on.mean() < min_frac: continue
            X, Y = known.sky2pix(w, *known.unit2sky(far)); g = np.isfinite(x) & np.isfinite(y); pc = lambda v: [round(float(q), 1) for q in np.percentile(v[on], [2.5, 50, 97.5])]
            any_on = on.copy()
            for q in ends: a, b = known.sky2pix(w, *known.unit2sky(q)); any_on |= (a > 0) & (a < 2047) & (b > 0) & (b < 2047)
            rows.append(dict(sector=s, cam=c, ccd=k, btjd=round(tm, 2), frac=round(float(on.mean()), 3), frac_any=round(float(any_on.mean()), 3), x=pc(x), y=pc(y), rate=[round(float(q), 1) for q in np.nanpercentile((2 * np.hypot(X - x, Y - y))[on], [2.5, 50, 97.5])],
                             V=None if V is None else [round(float(q), 2) for q in np.percentile(Vs[on], [2.5, 50, 97.5])], len_px=round(L * 3600 / 21), wid_px=round(W * 3600 / 21, 1), len_deg=round(L, 2), ra=round(float(np.median(ra)), 3), dec=round(float(np.median(dec)), 3)))
            if log: log('  ', json.dumps(rows[-1]), flush=True)
    if nohdr: log('  sectors without headers:', nohdr)
    return rows


# ------------------------------------------------------------------ targeted test in another sector
def targeted(sector, cam, ccd, S, mode='fast', res=.7, nmax=60000, ncontrol=400, reach=300, seed=0, F=None, avoid=(), log=print):
    """Score the bundle in a loaded and cleaned CCD-sector.

    Orbits come from the posterior chain; two orbits are the same if start, middle and end positions agree to about
    `res` px. `covered` is the share of fresh posterior orbits with a bundle track within 1.5 res at all three times: if
    it is well below 1 the region is too large for this bundle and a miss means little. The control moves the whole
    bundle by random offsets (15 to `reach` px), so it has the same number of trials. p = (1 + controls at least as
    high) / (1 + controls). Controls overlap when the bundle is wider than `reach`; `ncontrol` is then not the number of
    independent tests, so p is rough near its floor. `avoid`: (x, y, radius) of known bright bodies at mid-sector; tracks
    there count nowhere. Control tracks within 6 px of the best real track are dropped too, or the peak would be its own control."""
    from .stack import Field
    from .load import ROOT
    rng = np.random.default_rng(seed); F = F or Field(ROOT / f's{sector:04}_{cam}_{ccd}', mode); O = known.tess(sector); w = F.w; ch = S['chain']
    k = rng.choice(len(ch), min(nmax, len(ch)), replace=False); q = pack(S['frame'], ch[k], S['chain_z'][k])
    ra0, dec0 = np.deg2rad(w.all_pix2world([[1023.5, 1023.5]], 0)[0]); u0 = np.array([np.cos(dec0) * np.cos(ra0), np.cos(dec0) * np.sin(ra0), np.sin(dec0)]); tn = np.linspace(F.t[0], F.t[-1], 15); tsc = tn - O(tn) @ u0 / C
    orb = Orbits(q['bary'], q['jd'], min(tsc[0] + 2457000, q['jd'].min()) - 3, max(tsc[-1] + 2457000, q['jd'].max()) + 3, h=2.)
    X = np.array([np.array(known.sky2pix(w, *known.unit2sky(orb.seen(t + 2457000, O(t))[0]))) for t in tsc]).transpose(2, 0, 1)      # n, 15, 2
    in_ = (np.isfinite(X).all((1, 2))) & ((X > 0) & (X < 2047)).all(2).any(1); frac = float(in_.mean()); X = X[in_]; zc = q['z'][in_]
    if len(X) < 10: return dict(on_chip=frac, note='bundle misses the chip')
    nh = max(1, len(X) // 10); key = np.rint(X[:, [0, 7, 14]].reshape(-1, 6) / res).astype(int); _, first = np.unique(key[nh:], axis=0, return_index=True); B = X[nh:][first]
    from scipy.spatial import cKDTree
    dd = cKDTree(B[:, [0, 7, 14]].reshape(-1, 6)).query(X[:nh, [0, 7, 14]].reshape(-1, 6), distance_upper_bound=1.5 * res * np.sqrt(3), p=2)[0]; cov = float(np.isfinite(dd).mean())
    from scipy.interpolate import CubicSpline
    Q = CubicSpline(tn, B, axis=1)(F.t); log(f'  {len(B)} separate tracks from {len(X)} orbits, covered {cov:.2f}, on chip {frac:.2f}', flush=True); from .clib import direct; from . import clean
    def score(off):
        a, b = direct(F.N, F.D, Q[..., 0] + off[0], Q[..., 1] + off[1], np.zeros(len(F.t), 'i4'), 1, clean.UN, clean.UD); b = b[:, 0]; return np.where(b > .25 * len(F.t), a[:, 0] / np.sqrt(np.maximum(b, 1e-3)), 0.)
    mid = Q[:, len(F.t) // 2]
    def drop(c, off, extra=()):
        for x, y, r in (*avoid, *extra): c = np.where(np.hypot(mid[:, 0] + off[0] - x, mid[:, 1] + off[1] - y) < r, 0., c)
        return c
    z = drop(score((0, 0)), (0, 0)); own = [(*mid[z.argmax()], 6.)]; sd = 1.4826 * np.median(np.abs(z - np.median(z))) if len(z) > 3000 else .8; ct = []; allz = []; t0 = time.time()
    while len(ct) < ncontrol and (time.time() - t0 < 1500 or len(ct) < 30):
        o = rng.uniform(-reach, reach, 2)
        if np.hypot(*o) < 15: continue
        c = drop(score(o), o, own)
        if (c != 0).mean() < .7 * (z != 0).mean(): continue                      # moved off the chip
        ct.append(float(c.max())); allz.append(c[::7])
    a = np.concatenate(allz); a = a[a != 0]; m, sd = float(np.median(a)), float(1.4826 * np.median(np.abs(a - np.median(a)))); j = int(z.argmax()); ct = (np.array(ct) - m) / sd; best = float((z[j] - m) / sd)
    return dict(on_chip=frac, tracks=len(B), covered=cov, best=best, x=float(np.interp(F.tref, tn, B[j, :, 0])), y=float(np.interp(F.tref, tn, B[j, :, 1])), rate=float(np.hypot(*(B[j, 14] - B[j, 0])) / (tn[-1] - tn[0])), p=float((1 + (ct >= best).sum()) / (1 + len(ct))),
                ncontrol=len(ct), control=[round(float(v), 2) for v in np.percentile(ct, [5, 50, 95, 99, 100])], track=np.c_[tn, B[j]].round(2).tolist())


def horizons_check(S, desig, sectors, log=print):
    """Compare the cloud with JPL Horizons for a known object at mid-sector of each listed sector."""
    T = known.mids(); t = [T[s] - 2457000 for s in sectors]; O = Orbits(S['bary'], S['jd'], min(t) + 2456990, max(t) + 2457010); B = Orbits(S['best']['bary'], S['best']['jd'], min(t) + 2456990, max(t) + 2457010); out = []
    for s, a in zip(sectors, t):
        A = known.horizons(desig, False, a - .25, a + .25); h = known.sky2unit(np.interp(a, A[0], A[1]), np.interp(a, A[0], A[2])); ob = known.tess(s)(a); u = O.seen(a + 2457000, ob)[0]; b = B.seen(a + 2457000, ob)[0][:, 0]
        L, W = region(u); m = np.median(u, 1); m /= np.linalg.norm(m); e = np.cross([0, 0, 1.], m); e /= np.linalg.norm(e); q = np.cross(m, e); pr = lambda v: np.array([v.T @ e, v.T @ q]) / (v.T @ m) * DEG; Y, H = pr(u), pr(h)
        U = np.linalg.svd(Y - Y.mean(1)[:, None], full_matrices=False)[0]; l, wd = U.T @ Y; hl, hw = U.T @ H; c = np.polyfit(l, wd, 3); rs = wd - np.polyval(c, l)
        sep = np.arccos(np.clip(h @ u, -1, 1)) * DEG * 3600 / 21
        out.append(dict(sector=s, days=round(a - S['t0']), len_px=round(L * 3600 / 21), wid_px=round(W * 3600 / 21, 1), truth_rank_along=round(float((l < hl).mean()), 3), truth_across_px=round(float(hw - np.polyval(c, hl)) * 3600 / 21, 1), across_p025_975=[round(float(v) * 3600 / 21, 1) for v in np.percentile(rs, [2.5, 97.5])],
                        nearest_sample_px=round(float(sep.min()), 1), median_sample_px=round(float(np.median(sep)), 1), best_orbit_px=round(float(np.arccos(min(1, h @ b)) * DEG * 3600 / 21), 1)))
        if log: log('  ', json.dumps(out[-1]), flush=True)
    return out
