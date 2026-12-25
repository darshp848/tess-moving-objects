"""An orbit from two TESS sectors only (error grows to degrees in other years) against every list.
  link_check.py OUT.json S C K RANGE X Y  S C K RANGE X Y      (a JPL question is asked last)
Orbit: three places per track, 12 arcsec each, n-body (core.py). 400 draws of its covariance give an error ellipse for every day; a listed place counts when it
lies within 4 sigma of that ellipse (2 arcsec floor), a tracklet also has to move like the orbit. Then one orbit is fitted to TESS and the listed places together."""
import csv, datetime as dt, json, re, sys, time, requests, numpy as np
from pathlib import Path
H = Path(__file__).resolve().parent; ROOT = H.parents[1]; sys.path[:0] = [str(H), str(ROOT), str(ROOT / 'tools/d')]
import os; os.environ.setdefault('TESS_KNOWN_CACHE', '/home/user/deskdata/hdr')
import core; from core import DL; from kernels import observe, _drift_all, elements_to_state, K2; from search import geom, known as SK, load
OUT = {}; A = sys.argv[2:]; say = lambda *a, **k: print(*a, flush=True, **k); csv.field_size_limit(10**9)
save = lambda: json.dump(OUT, open(sys.argv[1], 'w'), indent=1, default=lambda x: x.item() if hasattr(x, 'item') else str(x))
sunat = lambda t: core.K[0, 10].compute(t) / core.AU
def obs(t): t = np.atleast_1d(np.asarray(t, float)) + 2457000.; return np.squeeze(core.tess(t) - np.array([sunat(x) for x in t]))
SS = None; TR = []; dist = 9.
for n in range(0, len(A), 6):
    s, c, k, m = int(A[n]), int(A[n + 1]), int(A[n + 2]), A[n + 3]; r = json.load(open(ROOT / f"results/part-p/s{s:04}_{c}_{k}{'_slow' if m == 'slow' else ''}.json")); h = min((h for h in r['peaks']['fwd'] if h['good']), key=lambda h: np.hypot(h['x'] - float(A[n + 4]), h['y'] - float(A[n + 5])))
    f = ROOT / f'data/small/s{s:04}_{c}_{k}/meta.json'
    if f.exists(): M = json.load(open(f)); w = load.get_wcs(M); b = [x['btjd'] for x in M['bins']]; t0, t1 = min(b), max(b)
    else: M = SK.field(s, c, k); w = SK.wcs_of(M); t0, t1 = M['t0'], M['t1']
    t = np.linspace(t0, t1, 3); q = w.all_pix2world(geom.Tile(w, h['tx'] + 128, h['ty'] + 128, t, obs, r['tref']).path(h['delta'], h['va'], h['vb']) + [h['x'], h['y']], 0); T = core.Set(t + 2457000., core.tess(t + 2457000.), core.unit(q[:, 0], q[:, 1]), np.full(3, 12.)); TR.append(dict(sector=s, z=h['z'], delta=h['delta'], jd=T.t.tolist(), ra=q[:, 0].tolist(), dec=q[:, 1].tolist(), wcs='meta.json' if f.exists() else 'one header')); SS = T if SS is None else SS + T; dist = h['delta']
OUT['tracks'] = TR; say(TR); fr = core.Frame(SS); p, chi, ok = core.fit(SS, core.ranging(SS, fr, (6, 7.5, 9, 11, 14, 20)), fr, 200); s = core.ST; r0 = core.resid(p, fr.F, fr.o0, fr.t0, *SS.args()); J = np.stack([core.resid(p + e * s, fr.F, fr.o0, fr.t0, *SS.args()) - r0 for e in np.eye(6)], 1); L = np.linalg.cholesky(np.linalg.inv(J.T @ J)); rg = np.random.default_rng(1); X = core.tostate(p, fr.F, fr.o0); D = []
while len(D) < 400:
    x = core.tostate(p + L @ rg.normal(size=6) * s, fr.F, fr.o0)
    if core.elements(x, fr.t0)['a'] > 0: D.append(x)
el = core.elements(X, fr.t0); E_ = {k: np.percentile([core.elements(d, fr.t0)[k] for d in D], [2.5, 97.5]).round(3).tolist() for k in el}; pole = lambda i, n: np.stack([np.sin(i) * np.sin(n), -np.sin(i) * np.cos(n), np.cos(i)], -1); me = pole(np.radians(el['i']), np.radians(el['node']))
off = core.off(p, SS, fr); OUT['orbit'] = dict(chi2=round(chi, 2), free=6, epoch=fr.t0, state=X.tolist(), elements={k: round(float(v), 3) for k, v in el.items()}, range95=E_, residuals=off.round(1).tolist()); say('ORBIT', OUT['orbit'])
g = np.arange(2455197.5, 2461410, 1.); og = core.earth(g)
def look(x): U = core.look(x, fr.t0, g, og, core.P, core.MASS); return (U / np.linalg.norm(U, axis=1)[:, None])
B = look(X); e = np.stack([-B[:, 1], B[:, 0], 0 * B[:, 0]], 1); e /= np.linalg.norm(e, axis=1)[:, None]; n_ = np.cross(B, e); C = np.zeros((len(g), 2, 2))
for x in D: u = look(x); v = np.stack([(u * e).sum(1), (u * n_).sum(1)], 1) * core.AS; C += v[:, :, None] * v[:, None]
C = C / len(D) + 4 * np.eye(2); W = np.linalg.eigvalsh(C)**.5; yrs = [2010.7, 2014.7, 2018.7, 2020.7, 2022.7, 2023.75, 2024.7, 2025.7, 2026.7]; ix = [int((y - 2000) * 365.25 + 2451544.5 - g[0]) for y in yrs]
rd = lambda u: (np.degrees(np.arctan2(u[..., 1], u[..., 0])) % 360, np.degrees(np.arcsin(u[..., 2]))); OUT['places'] = [(y, *(round(float(v), 4) for v in rd(B[i])), *W[i].round(1).tolist()) for y, i in zip(yrs, ix)]; say('PLACES year ra dec 1-sigma arcsec', OUT['places'])
def rel(t, u, shift=(0, 0)):
    """offset (E, N, arcsec) from the orbit at time t, distance in sigma, orbit motion arcsec/day"""
    k = np.clip(np.searchsorted(g, t) - 1, 0, len(g) - 2); w = (t - g[k])[:, None]; b = B[k] * (1 - w) + B[k + 1] * w; d = u - b; v = np.stack([(d * e[k]).sum(1), (d * n_[k]).sum(1)], 1) * core.AS - np.array(shift) * 3600; mv = (B[k + 1] - B[k]); mv = np.stack([(mv * e[k]).sum(1), (mv * n_[k]).sum(1)], 1) * core.AS; I = np.linalg.inv(C[k]); far = (u * b).sum(1) < .7; q = np.einsum('ni,nij,nj->n', v, I, v)**.5; q[far] = 1e6; return v, q, mv
def joint(t, ob, u, sig):
    S = SS + core.Set(t, ob, u, np.full(len(t), sig)); r = core.fit(S, [p], fr, 60); o = core.off(r[0], S, fr); y = core.elements(core.tostate(r[0], fr.F, fr.o0), fr.t0); return dict(chi2=round(float(r[1]), 1), tess_max=round(float(np.hypot(*o[:len(SS.t)].T).max()), 1), their_max=round(float(np.hypot(*o[len(SS.t):].T).max()), 1), a=round(float(y['a']), 2), e=round(float(y['e']), 3), i=round(float(y['i']), 2))
# tracklets
I = np.load(DL / 'itf_all.npz'); t, ra, de, vx, vy, dt_, mag, num, key = (I[k] for k in ('t', 'ra', 'dec', 'vx', 'vy', 'dt', 'mag', 'n', 'key')); U = core.unit(ra, de); R_ = np.linalg.norm(X[:3] - core.P[int(fr.t0 - core.TG), 0])
def match(shift=(0, 0), lim=4.): v, q, mv = rel(t, U, shift); dv = np.hypot(vx - mv[:, 0], vy - mv[:, 1]); w = (q < lim) & (num > 1) & (dv < 3 * np.hypot(.7 / np.maximum(dt_, .003), 15.)) & ~((mag < 19) | (mag > 24)); return np.flatnonzero(w), v, q, dv, mv
w, v, q, dv, mv = match(); T = []
for n in w[np.argsort(q[w])][:40]:
    tt = np.array([t[n], t[n] + dt_[n]]); a1, d1 = ra[n] + vx[n] * dt_[n] / 3600 / np.cos(np.radians(de[n])), de[n] + vy[n] * dt_[n] / 3600; code = str(key[n])[-3:]; ob = core.ground(tt - 69.2 / 86400, code); ob = core.earth(tt) if ob is None else ob; T.append(dict(tracklet=str(key[n]), jd=round(float(t[n]), 3), year=round(2000 + (float(t[n]) - 2451544.5) / 365.25, 2), off=v[n].round(0).tolist(), sigma=round(float(q[n]), 2), mag=round(float(mag[n]), 1), n=int(num[n]), dv=round(float(dv[n]), 1), motion=round(float(np.hypot(*mv[n])), 1), joint=joint(tt, ob, core.unit(np.array([ra[n], a1]), np.array([de[n], d1])), .5)))
sh = [len(match(s)[0]) for s in ((3, 1), (-3, -1), (6, 2), (-6, -2), (9, 4), (-9, -4), (2, 3), (-2, -3), (0, 4), (0, -4))]; near = np.argsort(np.hypot(*v.T) + (q > 1e5) * 1e9)[:5]; OUT['tracklets'] = dict(total=len(t), in_ellipse=int((q < 4).sum()), with_motion=len(w), list=T, shifted=sh); say('TRACKLETS in 4 sigma', int((q < 4).sum()), 'with motion', len(w), 'shifted paths', sh); [say('  ', x) for x in sorted(T, key=lambda x: x['joint']['chi2'])[:15]]
np.savez(sys.argv[1].replace('.json', '_itf.npz'), n=w); del I, ra, de, U, v, q, dv, mv, key, vx, vy; save()
# objects and positions at their dates
Q = np.load(DL / 'work/pool.npz'); a3, tq = Q['arc'], Q['t']; q3 = np.stack([rel(tq[:, k], Q['u'][:, k])[1] for k in range(3)], 1); q3[(tq < g[0]) | (tq > g[-1])] = np.nan
old = (tq.max(1) < g[0]); qm = np.nanmax(np.where(np.isnan(q3), -1, q3), 1); qm[old] = 1e6; names = Q['name']; i = np.argsort(qm)[:12]; OUT['their_dates'] = [dict(name=str(names[n]), sigma=round(float(qm[n]), 1), arc=float(a3[n]), joint=joint(tq[n], Q['obs'][n], Q['u'][n], .7)) for n in i]; OUT['their_dates_older_than_2010'] = int(old.sum()); say('OWN DATES', *OUT['their_dates'], sep='\n  ')
Z = np.load(DL / 'work/pub.npz'); v, q, _ = rel(Z['t'], core.unit(Z['ra'], Z['dec'])); q[(Z['t'] < g[0]) | (Z['t'] > g[-1])] = 1e6; i = np.argsort(q)[:300]; seen = {}; [seen.setdefault(str(Z['name'][Z['num'][n]]), (round(float(q[n]), 1), round(float(np.hypot(*v[n]) / 3600), 2), round(float(Z['t'][n]), 1))) for n in i]; OUT['published'] = list(seen.items())[:6]; say('PUBLISHED name (sigma, deg, jd)', OUT['published']); save()
# reported orbits, own signals
y = json.load(open(DL / 'supp.json')); d = np.degrees(np.arccos(np.clip(pole(np.radians([r['i'] for r in y]), np.radians([r['node'] for r in y])) @ me, -1, 1))); i = np.argsort(d)[:300]; OUT['reported_plane'] = [(y[n]['name'], y[n]['mpc'], y[n]['a'], y[n]['e'], y[n]['i'], round(float(d[n]), 2), y[n]['src'][:40]) for n in i if abs(y[n]['a'] / el['a'] - 1) < .3][:6]; say('REPORTED plane within 30% in size', OUT['reported_plane'])
y = json.load(open(H / 'our_orbits.json')); o = []
for n, r in y.items(): x = np.array(r['state'], float); e0 = float(np.round(r['epoch'] - core.TG) + core.TG); x[:3] += (e0 - r['epoch']) * x[3:]; E1 = core.elements(x, e0); u = core.look(x, e0, g[ix[6:7]], og[ix[6:7]], core.P, core.MASS)[0]; o.append((round(float(np.degrees(np.arccos(np.clip(u @ B[ix[6]] / np.linalg.norm(u), -1, 1)))), 1), n, round(float(E1['a']), 1), round(float(E1['e']), 2), round(float(E1['i']), 1), round(float(np.degrees(np.arccos(np.clip(pole(np.radians(E1['i']), np.radians(E1['node'])) @ me, -1, 1)))), 1)))
OUT['ours'] = sorted(o); say('OURS (deg away 2024.7, name, a, e, i, pole deg)', sorted(o)[:4], [x for x in o if x[1] in ('A8', 'A9', 'A10', 'A17')]); save()
# MPC orbits
with np.load(DL / 'objects.npz') as z: tj, name, a, ec, y0, ep = z['tj'], z['name'].astype('S28'), z['a'].astype('f4'), z['e'].astype('f4'), z['y0'].astype('f4'), z['ep']; Hm = z['H'].astype('f4')
h = np.cross(y0[:, :3], y0[:, 3:]); h /= np.linalg.norm(h, axis=1)[:, None]; eps = np.radians(23.4392911); h = h @ np.array([[1, 0, 0], [0, np.cos(eps), -np.sin(eps)], [0, np.sin(eps), np.cos(eps)]]).astype('f4'); d = np.degrees(np.arccos(np.clip(h @ me.astype('f4'), -1, 1))); f = np.flatnonzero(abs(a / el['a'] - 1) < .3); f = f[np.argsort(d[f])[:8]]; OUT['mpc_plane'] = [(name[n].decode(), round(float(a[n]), 1), round(float(ec[n]), 2), round(float(d[n]), 1), round(float(Hm[n]), 1)) for n in f]; say('MPC plane and size', OUT['mpc_plane']); del h, y0
St = np.load(DL / 'states.npy', mmap_mode='r'); OUT['mpc_place'] = {}
for m in TR:
    tm = m['jd'][1]; k = int(np.argmin(abs(tj - tm))); o = observe(np.array(St[k], float), tm - tj[k], sunat(tm), core.earth(np.array([tm]))[0]); u = core.look(X, fr.t0, np.array([tm]), core.earth(np.array([tm])), core.P, core.MASS)[0]; d = np.degrees(np.linalg.norm(o[:, :3] - u / np.linalg.norm(u), axis=1)) * 3600; i = np.argsort(d)[:4]; f = np.flatnonzero(a > 5.5); f = f[np.argsort(d[f])[:4]]; OUT['mpc_place'][m['sector']] = dict(any=[(name[n].decode(), round(float(d[n])), round(float(o[n, 4]), 1)) for n in i], distant=[(name[n].decode(), round(float(d[n] / 60), 1), round(float(o[n, 4]), 1)) for n in f]); say('MPC place arcsec / arcmin, r', m['sector'], OUT['mpc_place'][m['sector']]); del o, d
del St, name, a; save()
# JPL
def sx(v, h=False): m = 'M' if v < 0 else ''; x = round(abs(v) / (15 if h else 1) * 3600, 1); return m + f'{int(x // 3600):02}-{int(x % 3600 // 60):02}-{x % 60:04.1f}'
OUT['jpl'] = []
from astropy.time import Time
for m in TR if '--no-jpl' not in sys.argv else []:
    tm = m['jd'][1]; u = core.look(X, fr.t0, np.array([tm]), core.earth(np.array([tm])), core.P, core.MASS)[0]; a1, d1 = rd(u / np.linalg.norm(u)); q = {'mpc-code': '500', 'obs-time': Time(tm, format='jd', scale='tdb').utc.strftime('%Y-%m-%d_%H:%M:%S'), 'fov-ra-center': sx(float(a1), True), 'fov-dec-center': sx(float(d1)), 'fov-ra-hwidth': .1, 'fov-dec-hwidth': .1, 'two-pass': 'true', 'suppress-first-pass': 'true'}; r = 'failed'
    for n in range(3):
        try:
            z = requests.get('https://ssd-api.jpl.nasa.gov/sb_ident.api', params=q, timeout=290)
            if z.status_code == 200: z = z.json(); r = dict(warning=z.get('warning'), rows=[(v[0], v[5], v[6]) for v in z.get('data_second_pass', [])]); break
            r = f'failed {z.status_code}'
        except (requests.RequestException, ValueError) as x: r = 'failed ' + type(x).__name__
        time.sleep(5)
    OUT['jpl'].append((q['obs-time'], q['fov-ra-center'], q['fov-dec-center'], r)); say('JPL', OUT['jpl'][-1]); save()
import resource; say('memory MB', resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1000)
