"""Known-answer test of tools/splits.py (rules: TOOLS-RULES.md, section 2).
  python tools/splits_test.py orbit MPCDIR | arcs MPCDIR OUT.json [arcs per object] [set: 1 or 2]
MPCDIR holds the observations of the known objects from the public API of the Minor Planet Center (data.minorplanetcenter.net/api/get-obs)."""
import json, sys, urllib.parse, urllib.request, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent)); import splits as S
OBJ = ["2014 UZ224", "2015 RR245", "2012 VP113", "54598", "120347", "2011 KT19", "2014 SR349", "2010 WG9"]      # first eight of the list with 12 nights and 3 years or more (2013 RF98 has 2.4 years)
SET2 = ['2013 FY27', '2014 EZ51', '471143', '225088', '2015 KH162', '2010 JO179', '2014 WK509', '10199', '2007 JJ43', '2005 UQ513', '2003 QX113', '2010 RE64']      # for version 2; the first five that qualify are used
ST = {'W84', 'T14', 'F51', 'F52', '568', 'G96', 'V00', '695', 'T09', 'T12', '304'}
SITE_RMS = {}


def hz(**kw):
    q = dict(format='text', OBJ_DATA='NO', MAKE_EPHEM='YES', CSV_FORMAT='YES') | kw; u = 'https://ssd.jpl.nasa.gov/api/horizons.api?' + urllib.parse.urlencode({k: v if k == 'format' else f"'{v}'" for k, v in q.items()})
    for k in range(4):
        try: t = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'research-client'}), timeout=60).read().decode(); return [l.split(',') for l in t.split('$$SOE')[1].split('$$EOE')[0].strip().splitlines()]
        except Exception as e:
            if k == 3: raise
            time.sleep(3 * (k + 1))


def cmd(o): return f'DES={o};' if ' ' in o else f'{o};'


def truth(o, d):
    """JPL's barycentric state every 40 days, 2004 to 2028."""
    f = Path(d) / f"jpl_{o.replace(' ', '_')}.npy"
    if not f.exists(): np.save(f, np.array([[float(x) for x in [r[0]] + r[2:8]] for r in hz(COMMAND=cmd(o), EPHEM_TYPE='VECTORS', CENTER='500@0', START_TIME='JD2453004.5', STOP_TIME='JD2461804.5', STEP_SIZE='40d', VEC_TABLE='2', REF_PLANE='FRAME', OUT_UNITS='AU-D', TIME_TYPE='TDB')]))
    return np.load(f)


def jpl_elements(T, t):
    from scipy.interpolate import CubicHermiteSpline as CH, CubicSpline as CS
    return S.elements(CH(T[:, 0], T[:, 1:4], T[:, 4:])(t), CS(T[:, 0], T[:, 4:])(t), t)


def orbit(d):
    """Take JPL's state at one date and carry it with our program; compare with JPL's own places 10 years either side."""
    for o in OBJ:
        T = truth(o, d); j = np.argmin(abs(T[:, 0] - 2457400)); t0 = T[j, 0]; mj = t0 + np.array([-3650, -2500, -1200, -400, -30, 200, 900, 1800, 2900, 3650.]); r = hz(COMMAND=cmd(o), EPHEM_TYPE='OBSERVER', CENTER='W84@399', TLIST=' '.join(f'{x:.5f}' for x in mj), TLIST_TYPE='JD', TIME_TYPE='UT', QUANTITIES='1', ANG_FORMAT='DEG', EXTRA_PREC='YES')
        from astropy.time import Time
        ra, de = np.array([[float(x[3]), float(x[4])] for x in r]).T; s = S.Obj(Time(mj, format='jd', scale='utc').isot, ['W84'] * len(mj), ra, de, [.05] * len(mj), [.05] * len(mj), t0=t0); k0 = s.k0; assert abs(S.PT[k0] - t0) < 1e-6
        # the model's state is reached at the moment t0 of the object itself, so no light-time shift is needed here
        x, v = T[j, 1:4], T[j, 4:]; te = s.jd.copy(); 
        for _ in range(5): X = S.propagate(x, v, k0, te, S.PT, S.PP, S.MASS)[:, :3] - s.obs; te = s.jd - np.linalg.norm(X, axis=1) / S.C
        u = X / np.linalg.norm(X, axis=1)[:, None]; q = np.einsum('ijk,ik->ij', s.Fi, u); m = q[:, :2] * S.AS; f = s.fit(); print(f"{o:11s} carried +-10 yr: largest difference {np.abs(m).max():.4f} arcsec; fitted to JPL places: rms {np.sqrt((s.miss(f[0])**2).mean()):.4f}", flush=True)


def load(d):
    """Observations as sent, with the errors sent, or the scatter of the station (robust, all eight objects together)."""
    D = {}; r = {}
    for o in OBJ:
        P = [p for p in json.load(open(Path(d) / f"{o.replace(' ', '_')}.json")) if p['stn'] in ST and p['obstime'] >= '2010' and p.get('ra')]; g = [bool(p.get('rmsra')) and bool(p.get('rmsdec')) for p in P]
        s = S.Obj([p['obstime'] for p in P], [p['stn'] for p in P], [p['ra'] for p in P], [p['dec'] for p in P], [float(p['rmsra']) if q else .15 for p, q in zip(P, g)], [float(p['rmsdec']) if q else .15 for p, q in zip(P, g)]); s.given = np.array(g)[np.argsort([p['obstime'] for p in P])]
        k = np.ones(s.n, bool)
        for _ in range(4): f = s.fit(k) if _ == 0 else s.fit(k, start=f[0]); m = s.miss(f[0]); u = 1.4826 * np.median(abs(m[k])); k = (abs(m) < 5 * max(u, .03)).all(1)
        s.best = f; s.m = m; D[o] = s
        for st in set(s.stn): r.setdefault(st, []).append(m[(s.stn == st) & ~s.given].ravel())
    for st, v in r.items(): v = np.concatenate(v); SITE_RMS[st] = float(max(1.4826 * np.median(abs(v)), .03)) if len(v) > 3 else .15
    for s in D.values():
        for i in np.where(~s.given)[0]: s.sg[i] = s.sr[i] = s.sd[i] = SITE_RMS[s.stn[i]]
        s.best = s.fit(start=s.best[0])
    return D


def draw(s, rng):
    """A sparse arc like ours: 6 to 12 nights over 3 years or more, 1 or 2 positions a night."""
    while True:
        N = rng.choice(s.nights, min(rng.integers(6, 13), s.nights), replace=False); i = np.concatenate([rng.choice(np.where(s.night == q)[0], min(rng.integers(1, 3), (s.night == q).sum()), replace=False) for q in N]); i.sort()
        if np.ptp(s.jd[i]) > 3 * 365.25: return i


def job(a):
    o, d, n, L, sd = a; OBJ[:] = L; D = load(d); s = D[o]; rng = np.random.default_rng(sd + OBJ.index(o)); T = truth(o, d); out = []; others = [q for q in OBJ if q != o]
    for k in range(n):
        i = draw(s, rng); mk = lambda ra, de: S.Obj(s.utc[i], s.stn[i], ra, de, s.sr[i], s.sd[i]); A = mk(s.ra[i], s.de[i]); R = S.analyse(A, full=False); rg, kk = S.ranges(A, A.best); J = jpl_elements(T, A.t0)
        rec = dict(obj=o, kind='true', nights=A.nights, n=A.n, arc=float(np.ptp(A.jd) / 365.25), chi_p=R['fit']['p'], flags=R['flags'], v1=R['flags_v1'], suspect=R['suspect'], cover={q: bool(rg[q][1] - 1e-9 <= J[q] <= rg[q][2] + 1e-9) for q in ('r', 'a', 'e', 'i')}, width_a=rg['a'][2] - rg['a'][1], raised=kk); out.append(rec)
        # the same arc with artificial noise of exactly the assumed size
        mb = A.miss(A.best[0]); zz = rng.normal(size=(A.n, 2)) * A.sg; cc = np.cos(np.radians(A.de)); Y = S.analyse(mk(A.ra + (zz[:, 0] - mb[:, 0]) / 3600 / cc, A.de + (zz[:, 1] - mb[:, 1]) / 3600), full=False); out.append(dict(obj=o, kind='synthetic', chi_p=Y['fit']['p'], flags=Y['flags'], v1=Y['flags_v1']))
        # wrong link: one night takes the motion of another object, off the true place by 0.5 to 30 arcsec
        w = rng.integers(A.nights); m = A.night == w; r = float(np.exp(rng.uniform(np.log(.5), np.log(30)))); th = rng.uniform(0, 2 * np.pi); q = D[others[rng.integers(len(others))]]; f = q.fit(start=q.best[0])[0]
        jq = q.t0 + rng.uniform(-600, 600); h = .5; g = []           # motion of the other object, arcsec a day, at a random date
        ox = S.Obj(np.array(['2016-01-01T00:00:00'] * 2), ['W84'] * 2, [0, 0], [0, 0], [1, 1], [1, 1]); jj = np.array([jq - h, jq + h]); u = S.model(f, q.F, q.o0, q.k0, jj, S.earth(jj), S.PT, S.PP, S.MASS); fr = S.frame(np.degrees(np.arctan2(u[0, 1], u[0, 0])), np.degrees(np.arcsin(u[0, 2]))); mu = (fr @ u[1])[:2] * S.AS / (2 * h)
        dt = A.jd[m] - A.jd[m][0]; ra, de = A.ra.copy(), A.de.copy(); c = np.cos(np.radians(de[m][0])); base = (ra[m][0], de[m][0]); nz = rng.normal(size=(m.sum(), 2)) * A.sg[m]
        ra[m] = base[0] + (r * np.cos(th) + mu[0] * dt + nz[:, 0]) / 3600 / c; de[m] = base[1] + (r * np.sin(th) + mu[1] * dt + nz[:, 1]) / 3600
        B = S.Obj(A.utc, A.stn, ra, de, A.sr, A.sd); Q = S.analyse(B, full=False); nq = next((z for z in Q['without_night'] if z['left_out'] == B.label(w)), {})
        out.append(dict(obj=o, kind='wrong', r=r, nights=B.nights, n=B.n, chi_p=Q['fit']['p'], flags=Q['flags'], v1=Q['flags_v1'], suspect=Q['suspect'], truth=B.label(w), named=Q['suspect'] == B.label(w), named_v1=Q['suspect_v1'] == B.label(w), night_p=nq.get('p'), notice=nq.get('notice'), pred_err=nq.get('pred_err'), dof=Q['fit']['dof']))
    # far-away source, once
    m = A.night == 0; ra = A.ra.copy(); ra[m] += 1.; Q = S.analyse(S.Obj(A.utc, A.stn, ra, A.de, A.sr, A.sd), full=False); out.append(dict(obj=o, kind='far', flags=Q['flags'], v1=Q['flags_v1'])); return out, dict(SITE_RMS)


def gap(d, n=12):
    """Nights in two groups 8 years or more apart (the case of A14): does the start find the right orbit?"""
    tot = bad = 0
    for L in (list(OBJ), SET2[:5]):
        OBJ[:] = L; D = load(d)
        for o in L:
            s = D[o]; rng = np.random.default_rng(77 + L.index(o)); T = truth(o, d); nt = np.array([s.jd[s.night == k][0] for k in range(s.nights)]); done = 0; w = []
            for _ in range(400):
                a, b = rng.integers(s.nights, size=2)
                if nt[b] - nt[a] < 8 * 365.25: continue
                g = [np.where((nt >= nt[q]) & (nt < nt[q] + 40))[0] for q in (a, b)]
                if min(map(len, g)) < 2: continue
                i = np.sort(np.concatenate([np.where(s.night == k)[0][:2] for q in g for k in rng.choice(q, min(3, len(q)), replace=False)])); A = S.Obj(s.utc[i], s.stn[i], s.ra[i], s.de[i], s.sr[i], s.sd[i]); f = A.fit(); e = S.elements(*A.state(f[0]), A.t0); J = jpl_elements(T, A.t0); sa = S.ranges(A, f, n=0)[0]['a']; w.append((f[1] / (2 * A.n - 6), abs(e['a'] / J['a'] - 1))); bad += w[-1][0] > 30; tot += 1; done += 1
                if done == n: break
            print(f'{o:11s} arcs {done}', 'chi-square per free number, highest %.1f; a against JPL, worst %.4f' % tuple(np.max(w, 0)) if w else '', flush=True)
    print('no good orbit found:', int(bad), 'of', tot)


def few(d, n=60):
    """Arcs of 4 to 6 nights within 1 to 5 years; true, one wrong night, two wrong nights moved alike. Counts for a, b2, either."""
    from collections import Counter
    K = Counter(); tot = Counter()
    for L in (list(OBJ), SET2[:5]):
        OBJ[:] = L; D = load(d)
        for o in L[:5]:
            s = D[o]; rng = np.random.default_rng(500 + L.index(o)); nt = np.array([s.jd[s.night == k][0] for k in range(s.nights)]); j = 0
            for _ in range(4000):
                if j == n // 10 * 3: break
                N = 4 + j % 3; q = rng.choice(s.nights, N, replace=False)
                if not 365 < np.ptp(nt[q]) < 1826: continue
                j += 1; i = np.sort(np.concatenate([np.where(s.night == k)[0][:2] for k in q])); r = np.exp(rng.uniform(np.log(3), np.log(30))); th = rng.uniform(0, 2 * np.pi)
                for w in (0, 1, 2):
                    A = S.Obj(s.utc[i], s.stn[i], s.ra[i], s.de[i], s.sr[i], s.sd[i]); W = rng.choice(A.nights, w, replace=False); m = np.isin(A.night, W); c = np.cos(np.radians(A.de)); B = S.Obj(A.utc, A.stn, A.ra + m * r * np.cos(th) / 3600 / c, A.de + m * r * np.sin(th) / 3600, A.sr, A.sd); R = S.analyse(B, full=False); a = R['fit']['p'] < .001; b = any(x[0] == 'b' for x in R['flags']); tot[N, w] += 1; K[N, w, 'a'] += a; K[N, w, 'b2'] += b; K[N, w, 'either'] += bool(R['flags'])
    for N in (4, 5, 6):
        for w in (0, 1, 2): print(f'{N} nights, {w} wrong: {tot[N, w]} arcs, flagged by chi-square {K[N, w, "a"]}, by the night test {K[N, w, "b2"]}, by either {K[N, w, "either"]}')


if __name__ == '__main__':
    if sys.argv[1] == 'orbit': orbit(sys.argv[2])
    elif sys.argv[1] == 'few': few(sys.argv[2])
    elif sys.argv[1] == 'gap': gap(sys.argv[2])
    else:
        d, out = sys.argv[2:4]; n = int(sys.argv[4]) if len(sys.argv) > 4 else 40; st = int(sys.argv[5]) if len(sys.argv) > 5 else 1; L = OBJ
        if st == 2:
            L = []
            for o in SET2:
                P = [p for p in json.load(open(Path(d) / f"{o.replace(' ', '_')}.json")) if p['stn'] in ST and p['obstime'] >= '2010']; t = sorted(p['obstime'] for p in P)
                if len({(p['stn'], p['obstime'][:10]) for p in P}) >= 12 and int(t[-1][:4]) + int(t[-1][5:7]) / 12 - int(t[0][:4]) - int(t[0][5:7]) / 12 > 3: L.append(o)
            L = L[:5]
        for o in L: truth(o, d)
        with ProcessPoolExecutor(3) as p: Z = list(p.map(job, [(o, d, n, list(L), 100 if st == 1 else 9000) for o in L]))
        json.dump(dict(objects=list(L), site_rms=Z[0][1], cases=[c for z, _ in Z for c in z]), open(out, 'w')); print('done')
