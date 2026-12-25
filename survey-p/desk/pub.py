"""Published positions and short-arc objects for the test in the other direction (our orbit at THEIR dates).  pub.py [DATADIR]
  work/pub.npz    OrbitSift (arXiv 2611.14330, ancillary files) and Giorgi (Zenodo 25157200, S4 and S5): every position, plus one n-body orbit
                  per object fitted to its positions (core.fit)
  work/pool.npz   three dates per object (first, middle, last): the two lists above and all MPC objects of one opposition with q > 4 au,
                  whose places come from their own orbit at the dates they were observed (there the orbit is good)
Reading of the files follows identity2/code/lists.py (branch identity-2)."""
import csv, glob, sys, time, datetime as dt, numpy as np
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); import core
from core import DL
T0 = time.time(); W = DL / 'work'; W.mkdir(exist_ok=True); iso = lambda s: 2440587.5 + dt.datetime.fromisoformat(s.replace('Z', '+00:00')).timestamp() / 86400; O = {}; skip = {}
def put(k, j, o, ra, de, m): O.setdefault(k, {})[round(j, 5)] = (float(core.utc2tdb(j)), o[0], ra, de, m)
for f in sorted(glob.glob(str(DL / 'sift/x/anc/*.psv'))):
    head = None
    for l in open(f, encoding='utf8'):
        if l[0] in '#!' or not l.strip(): head = None if l[0] in '#!' else head; continue
        q = [x.strip() for x in l.rstrip('\n').split('|')]
        if 'obsTime' in q: head = q; continue
        r = dict(zip(head, q)); n = r.get('trkSub') or r.get('provID') or r['permID']; j = iso(r['obsTime']); st = r['stn']
        o = core.earth(core.utc2tdb([j])) + np.array([[float(r[f'pos{k}']) for k in (1, 2, 3)]]) / core.AU if st == '273' else core.ground(j, st)
        if o is None: skip[st] = skip.get(st, 0) + 1; continue
        put('OrbitSift ' + n, j, o, float(r['ra']), float(r['dec']), float(r.get('mag') or 'nan'))
for f in ('Table_S5_linked_detections.csv', 'Table_S4_L2_astrometry.csv'):
    for r in csv.DictReader(open(DL / 'giorgi' / f)):
        j = float(r['mjd_mid_utc']) + 2400000.5; o = core.ground(j, r['station'])
        if o is None: skip[r['station']] = skip.get(r['station'], 0) + 1; continue
        put('Giorgi ' + r['catalogue_name'], j, o, float(r['ra_deg']), float(r['dec_deg']), float(r['mag'] or 'nan'))
names = list(O); print('objects', len(names), 'positions', sum(map(len, O.values())), 'stations without coordinates', skip, flush=True)
P, X, bad = [], [], 0
for n, k in enumerate(names):
    t, o, ra, de, m = map(np.array, zip(*[v for _, v in sorted(O[k].items())])); u = core.unit(ra, de); S = core.Set(t, o, u, np.full(len(t), .3)); st = np.full(7, np.nan); rms = np.nan
    if len(t) >= 3 and np.ptp(t) > 2:
        fr = core.Frame(S); b = core.fit(S, core.ranging(S, fr), fr, 60)
        if b: st = np.r_[core.tostate(b[0], fr.F, fr.o0), fr.t0]; rms = float(np.sqrt((core.off(b[0], S, fr)**2).mean()))
    bad += not rms < 1; P.append((t, o, ra, de, m)); X.append((*st, rms, np.ptp(t)))
    if n % 400 == 0: print(f'{time.time()-T0:.0f}s fitted {n} of {len(names)}', flush=True)
print('orbits with rms over 1 arcsec or none', bad); X = np.array(X); num = np.concatenate([np.full(len(p[0]), i) for i, p in enumerate(P)])
np.savez(W / 'pub.npz', name=np.array(names), state=X[:, :6], epoch=X[:, 6], rms=X[:, 7], arc=X[:, 8], num=num, **{k: np.concatenate([p[i] for p in P]) for i, k in enumerate(('t', 'obs', 'ra', 'dec', 'mag'))})
A = []                                                                      # name, t3, obs3, u3, arc
for k, p in zip(names, P): i = [0, len(p[0]) // 2, -1]; A.append((k, p[0][i], p[1][i], core.unit(p[2][i], p[3][i]), np.ptp(p[0]), np.nanmedian(p[4]) if np.isfinite(p[4]).any() else np.nan))
z = np.load(DL / 'objects.npz'); arc = z['arc']; days = np.char.find(arc, 'days') > 0; i = np.flatnonzero(days & (z['kind'] == 'A') & (z['q'] > 4) & (z['last'] > 0)); nm, y0, ep, last, H = z['name'], z['y0'], z['ep'], z['last'], z['H']; print('MPC objects of one opposition, q > 4:', len(i), flush=True)
for c, n in enumerate(i):
    s = str(int(last[n])); l = dt.date(int(s[:4]), int(s[4:6]), int(s[6:])).toordinal() + 1721425.; d = float(str(arc[n]).split()[0]); t = np.array([l - d, l - d / 2, l]) if d > 0 else np.array([l, l + .02, l + .04]); k = int(round(ep[n] - core.TG))
    Y = np.r_[y0[n][:3] + core.P[k, 0], y0[n][3:] + (core.P[k + 1, 0] - core.P[k - 1, 0]) / 2]; ob = core.earth(t); D = core.look(Y, core.TG + k, t, ob, core.P, core.MASS); g = np.linalg.norm(D, axis=1)
    A.append((str(nm[n]), t, ob, D / g[:, None], d, H[n] + 5 * np.log10(g[0] * np.linalg.norm(D[0] + ob[0] - core.P[int(round(t[0] - core.TG)), 0]))))
    if c % 4000 == 0: print(f'{time.time()-T0:.0f}s MPC {c} of {len(i)}', flush=True)
np.savez(W / 'pool.npz', name=np.array([a[0] for a in A]), t=np.array([a[1] for a in A]), obs=np.array([a[2] for a in A]), u=np.array([a[3] for a in A]), arc=np.array([a[4] for a in A]), V=np.array([a[5] for a in A], float)); print('pool', len(A), f'{time.time()-T0:.0f}s')
