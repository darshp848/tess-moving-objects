"""Where every open peak should be in other sectors. python tools/p/ahead.py RUN.json OUT.json
Cloud: bound orbits that fit the straight-line track within its errors, uniform in velocity, flat in log distance (4.5 to 150 au).
All 16 CCDs of a sector are asked, headers from search/known.field (cached). A row is kept when at least 3% of the cloud is on the CCD."""
import json, sys, time
from concurrent.futures import ThreadPoolExecutor
from multiprocessing import Pool
import numpy as np
import lite
from lite import link, ephem, known
from search import orbit
GM = link.GM
PROCS = int(__import__("os").environ.get("LINK_PROCS", 2)); days = orbit.sector_days; H = {}


def cloud(tr, n=500, seed=1):
    """Parameters of link.model, one row per orbit."""
    import link_all; sd = link_all.s_d(tr); lim = 2.5 * sd; rng = np.random.default_rng(seed); L = tr['line']; D = link.Data([tr]); k = int(round(D.t0 - link.PT[0])); sun, sv = link.PP[k, 0], (link.PP[k + 1, 0] - link.PP[k - 1, 0]) / 2; out = []; W = []
    # calibrate a,b,da,db on a few distances, then a smooth curve in g for each radial speed (one Newton step is exact enough after that)
    N = 6 * n; g = 1 / np.exp(rng.uniform(*((np.log(4.5), np.log(150)) if not lim else (max(np.log(3.5), np.log(tr['delta']) - lim), np.log(tr['delta']) + lim)), N)); f = rng.uniform(-1, 1, N); tm = (L['start'] + L['stop']) / 2 - D.t0; t = D.t - D.t0; A = np.linalg.pinv(np.stack([np.ones(len(t)), t], 1))
    for i in range(N):
        ve = np.sqrt(2 * GM * g[i]); p = np.array([0, 0, 0, 0, g[i], f[i] * ve * g[i]])
        for _ in range(3): q = A @ (D.Y - D.pred(p)); p[:2] += q[0]; p[2:4] += q[1]
        dr = rng.normal(0, L['sigma_rate'] / link.AS, 2); p[2:4] += dr; p[:2] += rng.normal(0, L['sigma_pos'] / link.AS, 2) - dr * tm; u = p[0] * D.F[0] + p[1] * D.F[1] + D.F[2]; x = D.o0 + u / g[i] - sun; v = (p[2] * D.F[0] + p[3] * D.F[1] + p[5] * u) / g[i] - sv; r = np.linalg.norm(x)
        if v @ v * r / (2 * GM) >= .98: continue
        if lim and abs(np.log(np.linalg.norm(u) / g[i] / tr['delta'])) > lim: continue
        out.append(p); W.append((1 / g[i] / np.sqrt(2 * GM / r))**2 * np.exp(-.5 * (np.log(np.linalg.norm(u) / g[i] / tr['delta']) / sd)**2))
    if len(out) < 20: return D, np.array(out)
    W = np.array(W); j = rng.choice(len(out), n, p=W / W.sum()); return D, np.array(out)[j]


def headers(sectors, cams=(1, 2, 3, 4), ccds=(1, 2, 3, 4)):
    J = [(s, c, k) for s in sectors for c in cams for k in ccds if (s, c, k) not in H]
    def one(j):
        try: return known.field(*j)
        except Exception as e: return None
    with ThreadPoolExecutor(4) as p:
        for j, h in zip(J, p.map(one, J)): H[j] = h


CEN = {}
def cen(s, c, k):
    q = H.get((s, c, k))
    if q is None: return None
    if (s, c, k) not in CEN: w = known.wcs_of(q); CEN[s, c, k] = w, link.unit(*w.all_pix2world([[1023.5, 1023.5]], 0)[0])
    return CEN[s, c, k]


def ahead(tr, sectors):
    rows = []
    if not sectors: return rows
    D, P = cloud(tr)
    if len(P) < 20: return rows
    T = {s: (H[s, 1, 1]['t0'] + H[s, 1, 1]['t1']) / 2 + 2457000 for s in sectors if H.get((s, 1, 1)) and s != tr['sector']}; ss = sorted(s for s in T if ephem._te[0, 0] < T[s] - 1 and T[s] + 1 < ephem._te[-1, 0]); ts = np.array([T[s] + q for s in ss for q in (-.25, .25)]); o = ephem.tess(ts); U = np.array([link.model(p, D.F, D.o0, D.t0, ts, o, link.PT[0], link.PP, link.MASS) for p in P])
    xs = link.elements
    for i, s in enumerate(ss):
        a, b = U[:, 2 * i], U[:, 2 * i + 1]; m = (a + b) / 2; m /= np.linalg.norm(m, axis=1)[:, None]
        for c in (1, 2, 3, 4):
            for k in (1, 2, 3, 4):
                z = cen(s, c, k)
                if z is None or (m @ z[1]).max() < np.cos(np.radians(9.5)): continue
                x, y = known.sky2pix(z[0], *known.unit2sky(m.T)); on = (x > 0) & (x < 2047) & (y > 0) & (y < 2047)
                if on.mean() < .03: continue
                xa, ya = known.sky2pix(z[0], *known.unit2sky(a.T)); xb, yb = known.sky2pix(z[0], *known.unit2sky(b.T)); v = 2 * np.hypot(xb - xa, yb - ya)[on]; pc = lambda q: [round(float(w), 1) for w in np.nanpercentile(q, [2.5, 97.5])]
                X = np.c_[x[on], y[on]] - [x[on].mean(), y[on].mean()]; w = np.linalg.svd(X, full_matrices=False)[2]; L, B = (X @ w.T).T; deg = min(3, max(1, len(L) // 20)); B = B - np.polyval(np.polyfit(L, B, deg), L); vx, vy = 2 * (xb - xa)[on], 2 * (yb - ya)[on]
                rows.append(dict(sector=s, cam=c, ccd=k, frac=round(float(on.mean()), 2), x=pc(x[on]), y=pc(y[on]), v=pc(v), vx=pc(vx), vy=pc(vy), band=[round(float(np.diff(np.percentile(L, [2.5, 97.5]))[0])), round(float(np.diff(np.percentile(B, [2.5, 97.5]))[0]))], fast=round(float((v > 5.6).mean()), 2)))
    return rows


def one(a):
    t, S = a; return ahead(t, S)


class Fake:
    """A CCD nobody has searched yet, with a typical peak list: straight tracks with the pixel velocities of peaks found elsewhere."""
    def __init__(self, s, c, k, peaks, m):
        self.m = m
        q = H[s, c, k]; self.meta = dict(sector=s, cam=c, ccd=k); self.w = known.wcs_of(q); self.mode = 'x'; self.tref = (q['t0'] + q['t1']) / 2; h = (q['t1'] - q['t0']) / 2; self.t = np.linspace(self.tref - h, self.tref + h, 61); self.cen = link.frame_at(*self.w.all_pix2world([[1023.5, 1023.5]], 0)[0]); self.pk0 = (self.t[0] + 2457000, self.t[-1] + 2457000); self.pk = dict(fwd=[], rev=[]); e, n = ecl(self.cen[2]); pix = lambda d: np.array(known.sky2pix(self.w, *known.unit2sky((self.cen[2] + d) / np.linalg.norm(self.cen[2] + d))))[:, 0]; g = 1e-3; J = np.stack([pix(g * e) - pix(-g * e), pix(g * n) - pix(-g * n)], 1) / (2 * g) * 21 / link.AS
        for p in peaks: v = J @ p['ecl']; h = dict(x=1000., y=1000., z=p['z'], vx=v[0], vy=v[1], delta=0., va=v[0], vb=v[1], tx=0, ty=0); t = self.track(h); t.update(h=h, delta=p['delta'], key=['', self.m], V=p['V'], known=None); self.pk['fwd'].append(t)
    def tile(self, h):
        f = self
        class T:
            n = f.cen[2]
            @staticmethod
            def path(d, a, b): return np.outer(f.t - f.tref, [a, b])
        return T
    track = lite.Lite.track


def chance_ahead(a):
    """Expected chance links (c1) of a peak in a field not searched yet: list of the median length, velocities of real lists."""
    import desk, link_all as A
    tr, (s, c, k), pool, nlist, seed = a; rng = np.random.default_rng(seed)
    if not pool: return None
    f = Fake(s, c, k, [pool[i] for i in rng.choice(len(pool), min(24, len(pool)), replace=False)], pool[0]['key'][1])
    if f.pk0[0] < tr['line']['start']: return None if True else 0
    S = desk.Src(tr, {s: f.pk0}); r = A.chance1(S, f, rng, 24000, 40)[0]; return r / len(f.pk['fwd']) * nlist


EPS = np.radians(23.4392911); POLE = np.array([0, -np.sin(EPS), np.cos(EPS)])
def ecl(u):
    e = np.cross(POLE, u); e /= np.linalg.norm(e); return e, np.cross(u, e)


def pool_rates(q):
    """Motion of a peak along and across the ecliptic, px/day of 21 arcsec, from its line."""
    L = q['line']; f = link.frame_at(L['ra'], L['dec']); v = (L['rate_ra'] * f[0] + L['rate_dec'] * f[1]) / 21; e, n = ecl(f[2]); return float(v @ e), float(v @ n)


def asteroids(s, c, k):
    """True where circular orbits at 2.2 to 3.3 au move slower than 25 px/day and the field centre is within 15 deg of the ecliptic."""
    q = cen(s, c, k); jd = (H[s, c, k]['t0'] + H[s, c, k]['t1']) / 2 + 2457000; o = ephem.earth([jd])[0]; vo = (ephem.earth([jd + .5]) - ephem.earth([jd - .5]))[0]; i = int(round(jd - link.PT[0])); sun = link.PP[i, 0]; u = q[1]
    if abs(np.degrees(np.arcsin(u @ POLE))) > 15: return False
    for a in (2.2, 2.7, 3.3):
        R = o - sun; b = R @ u; d = -b + np.sqrt(max(b * b - R @ R + a * a, 0)); x = R + d * u; w = np.cross(POLE, x / a); w *= np.sqrt(GM / a) / np.linalg.norm(w); v = w - vo; v -= (v @ u) * u
        if np.degrees(np.linalg.norm(v) / d) * 3600 / 21 < 25: return True
    return False


def pooled(a):
    """c3 of PROTOCOL-P: expected chance links of track tr in an average list on CCD (s, c, k), with partners at least as strong as zmin.
    Partners: all forward peaks without a known object of the same range from all lists (pool), own speed and direction to the ecliptic, random places."""
    import desk, link_all as A
    tr, (s, c, k), pool, nlists, seed = a; pool = [q for q in pool if q['z'] >= tr['zmin']]
    if not pool: return 0., 0
    rng = np.random.default_rng(seed); n = min(len(pool), 1500); headers([s], (c,), (k,)); f = Fake(s, c, k, [pool[i] for i in rng.choice(len(pool), n, replace=False)], pool[0]['key'][1])
    if len(f.pk['fwd']) == 0: return 0., 0
    S = desk.Src(tr, {s: f.pk0}); r, nl, _ = A.chance1(S, f, rng, 150000, 250, 20); return r * len(pool) / n / nlists, nl


COST = lambda s: 12 if s < 27 else 22 if s < 56 else 45


def claims():
    """{field: (branch, time)} from every claims file and every result."""
    import re; out = {}
    for b in lite.branches():
        for l in lite.git('ls-tree', '-r', '--name-only', b).splitlines():
            m = re.search(r'results/part-(?!check)\w+/s(\d{4})_(\d)_(\d)(_slow)?\.json$', l)
            if m: out[int(m[1]), int(m[2]), int(m[3])] = (b.replace('origin/', ''), 'done')
    for b in lite.branches():
        for l in lite.git('ls-tree', '--name-only', b).splitlines():
            if re.match('CLAIMS-[A-Z]\\.csv', l):
                for r in lite.git('show', f'{b}:{l}').splitlines()[1:]:
                    q = r.split(',')
                    if len(q) > 3 and q[0].strip().isdigit(): out.setdefault(tuple(int(v) for v in q[:3]), (b.replace('origin/', '').replace('HEAD', 'linker'), q[-1] if 'T' in q[-1] else q[3]))
    return out


if __name__ == '__main__':
    t0 = time.time(); S = [int(s) for s in known.mids() if s < 200]; headers(S, (1, 2, 3, 4), (1,)); headers(S); print('headers', sum(v is not None for v in H.values()), f'{time.time()-t0:.0f} s', flush=True)
    if sys.argv[1] == '-': sys.exit()
    import csv, notes, re; R = json.load(open(sys.argv[1])); notes.label(R['peaks']); st = {(r['field'], r['range'], int(float(r['x'])), int(float(r['y']))): r for r in csv.DictReader(open(lite.R / 'tools/p/states.csv'))}; O = []
    for p in R['peaks']:
        if p['dir'] != 'fwd' or p['z'] < 7.5 or p['known'] or p['noisy']: continue
        q = next((v for (f, m, x, y), v in st.items() if f == p['key'][0] and m == p['key'][1] and abs(x - p['x']) < 4 and abs(y - p['y']) < 4), None); p['w'] = float(q['weight']) if q else .8 if p['z'] >= 10 else .6 if p['z'] >= 9 else .4 if p['z'] >= 8 else .15; p['state'] = q['state'] if q else 'open'
        if not q and p['key'][1] == 'fast' and p['v'] >= 14 and p['z'] < 9: p['w'] /= 3
        if p['kind'] == 'bad' and not q: p['w'] = 0.; p['state'] = 'artefact or residue (field owner)'
        if p['w'] > .05 and not q and re.search(r'Probably \d{4} [A-Z]{2}\d+|is \d{4} [A-Z]{2}\d+|,weak,NEAR|NEAR 20\d\d [A-Z]{2}\d+', p['note'], re.I): p['w'] = .05; p['state'] = 'probably a known object (field owner or session K)'
        O.append(p)
    with Pool(PROCS) as p: rows = p.map(one, [(dict(q), S if q['w'] > 0 else []) for q in O], chunksize=1)
    print(len(O), 'peaks without a match,', sum(map(len, rows)), 'peak-field rows', f'{time.time()-t0:.0f} s', flush=True)
    fw = [q for q in R['peaks'] if q['dir'] == 'fwd' and not q['known']]; nl = {m: np.median([sum(1 for q in R['peaks'] if tuple(q['key']) == (f, m) and not q['known'] and q['dir'] == d) for f, mm, *_ in R['lists'] if mm == m for d in ('fwd', 'rev')]) for m in ('fast', 'slow')}
    jobs = []; back = []
    for q in fw: q['ecl'] = pool_rates(q)
    for o, rr in zip(O, rows):
        for r in rr:
            r['mode'] = 'fast' if r['fast'] > .5 else 'slow'; pool = [q for q in fw if q['key'][1] == r['mode'] ]; r['chance'] = None
            if o['w'] > 0 and r['frac'] >= .15 and r['sector'] > o['sector'] : jobs.append((dict(o), (r['sector'], r['cam'], r['ccd']), pool, max(nl[r['mode']], 4), 7)); back.append(r)
    cf = lite.C / 'ahead_chance_v2.json'; CC = json.load(open(cf)) if cf.exists() else {}; key = lambda j: f"{j[0]['id']} {j[1]}"; todo = [j for j in jobs if key(j) not in CC]       # one value per peak and field, from the lists at the time it was first asked
    with Pool(PROCS) as p: CC.update({key(j): c for j, c in zip(todo, p.map(chance_ahead, todo, chunksize=2))})
    cf.write_text(json.dumps(CC, default=float))
    for r, j in zip(back, jobs): c = CC[key(j)]; r['chance'] = None if c is None else round(c, 3)
    json.dump(dict(time=time.strftime('%H:%M', time.gmtime()), peaks=[dict(o, rows=r) for o, r in zip(O, rows)], nlist=nl), open(sys.argv[2], 'w'), default=float); print('written', f'{time.time()-t0:.0f} s')
