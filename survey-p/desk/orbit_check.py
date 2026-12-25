"""One orbit from ground places against every list.   orbit_check.py CHAIN.json CLOUD.json OUT.json     (survey-p/KNOWN-DESK.md names the sources)
The orbit is fitted here again: ground places with their own errors, TESS places 12 arcsec. 400 draws from its covariance give the error of every place."""
import json, sys, csv, re, time, requests, numpy as np
from pathlib import Path
H = Path(__file__).resolve().parent; ROOT = H.parents[1]; sys.path[:0] = [str(H), str(ROOT / 'tools/d')]
import core
from core import DL
from known import Known, ang, vec
from kernels import _drift_all
J, C = json.load(open(sys.argv[1])), json.load(open(sys.argv[2])); OUT = {}; T0 = time.time(); K = Known(DL); z = K.z; H0 = float(sys.argv[4]) if len(sys.argv) > 4 else 22.6
def say(*a): print(*a, flush=True)
G = J['ground']; t = np.array([g['jd'] for g in G]) + 69.2 / 86400; S = core.Set(t, core.earth(t), core.unit(np.array([g['ra'] for g in G]), np.array([g['dec'] for g in G])), np.array([g['sig'] for g in G]))
q = C['tess']; t = np.array(q['jd']); S = S + core.Set(t, core.tess(t), core.unit(np.array(q['ra']), np.array(q['dec'])), np.full(len(t), 12.)); fr = core.Frame(S); p, chi, ok = core.fit(S, core.ranging(S, fr, (25, 35, 43, 55, 80)), fr, 200)
s = core.ST; r0 = core.resid(p, fr.F, fr.o0, fr.t0, *S.args()); A = np.stack([(core.resid(p + e * s, fr.F, fr.o0, fr.t0, *S.args()) - r0) for e in np.eye(6)], 1); cov = np.linalg.inv(A.T @ A); L = np.linalg.cholesky(cov); rg = np.random.default_rng(1)
X = core.tostate(p, fr.F, fr.o0); D = [core.tostate(p + L @ rg.normal(size=6) * s, fr.F, fr.o0) for _ in range(400)]
def elem(X):
    e = core.elements(X, fr.t0); k = int(round(fr.t0 - core.TG)); x = X[:3] - core.P[k, 0]; v = X[3:] - (core.P[k + 1, 0] - core.P[k - 1, 0]) / 2; h = np.cross(x, v); return e, h / np.linalg.norm(h)
el, pole = elem(X); es = [elem(d)[0] for d in D]; OUT['fit'] = dict(chi2=round(chi, 1), numbers=2 * len(S.t), epoch_jd_tdb=fr.t0, state=X.tolist(), elements={k: [round(float(v), 4), round(float(np.std([e[k] for e in es])), 4)] for k, v in el.items()}); say('fit', OUT['fit'])
def place(X, t, ob=None): t = np.atleast_1d(np.asarray(t, float)); U = core.look(np.asarray(X), fr.t0, t, core.earth(t) if ob is None else ob, core.P, core.MASS); return U / np.linalg.norm(U, axis=1)[:, None]
yr = np.arange(2010.5, 2027.); tj = 2451544.5 + (yr - 2000) * 365.25; P0 = place(X, tj); err = np.max([ang(place(d, tj), P0) * 3600 for d in D[:200]], 0) if False else np.percentile([ang(place(d, tj), P0) * 3600 for d in D], 95, axis=0)
rd = lambda u: (np.degrees(np.arctan2(u[..., 1], u[..., 0])) % 360, np.degrees(np.arcsin(u[..., 2])))
OUT['places'] = [(float(y), round(float(a), 4), round(float(b), 4), round(float(e), 1)) for y, a, b, e in zip(yr, *rd(P0), err)]; say('places (year, RA, Dec, 95% error arcsec)', OUT['places'])
# 1 every MPC orbit and comet by place, 2018 to 2026
near = {}
for y in (2018.6, 2020.6, 2022.6, 2023.75, 2024.7, 2025.7, 2026.7):
    t = 2451544.5 + (y - 2000) * 365.25; k, St = K.grid(t); st = np.array(St); from kernels import observe; o = observe(st, t - z['tj'][k], K.sun(t), core.earth(np.array([t]))[0]); a = ang(o[:, :3], place(X, t)[0]) * 60; V = K.mag(o, np.arange(len(a)), t - 2457000); far = z['a'] > 5.5
    i = np.argsort(a)[:3]; j = np.flatnonzero(far)[np.argsort(a[far])[:3]]; near[y] = dict(any=[(str(z['name'][n]), round(float(a[n]), 2), round(float(V[n]), 1), round(float(o[n, 4]), 1)) for n in i], distant=[(str(z['name'][n]), round(float(a[n]), 1), round(float(V[n]), 1), round(float(o[n, 4]), 1)) for n in j]); K._g.clear()
    say(y, 'arcmin', near[y])
OUT['mpc_place'] = near
# 2 distant ones n-body, 2010 to 2026, and by plane and size
i = np.flatnonzero((z['a'] > 25) & (z['kind'] == 'A')); y0, ep = z['y0'][i], z['ep'][i]; R = []
for n in range(len(i)):
    k = int(round(ep[n] - core.TG)); Y = np.r_[y0[n][:3] + core.P[k, 0], y0[n][3:] + (core.P[k + 1, 0] - core.P[k - 1, 0]) / 2]; U = core.look(Y, core.TG + k, tj, core.earth(tj), core.P, core.MASS); U /= np.linalg.norm(U, axis=1)[:, None]; h = np.cross(y0[n][:3], y0[n][3:]); R.append((ang(U, P0).min(), ang(U, P0).max(), ang(h / np.linalg.norm(h), pole)))
R = np.array(R); f = lambda n: dict(name=str(z['name'][i[n]]), min_deg=round(R[n, 0], 3), max_deg=round(R[n, 1], 2), pole_deg=round(R[n, 2], 2), a=round(float(z['a'][i[n]]), 2), e=round(float(z['e'][i[n]]), 3), arc=str(z['arc'][i[n]]))
OUT['mpc_2010_2026'] = [f(n) for n in np.argsort(R[:, 0])[:6]]; k = np.flatnonzero(np.abs(z['a'][i] / el['a'] - 1) < .1); OUT['mpc_plane'] = [f(n) for n in k[np.argsort(R[k, 2])[:6]]]; OUT['mpc_plane_any_size'] = [f(n) for n in np.argsort(R[:, 2])[:6]]; say(len(i), 'MPC orbits a > 25; nearest at any date', OUT['mpc_2010_2026'], '\n plane and size', OUT['mpc_plane'], '\n plane alone', OUT['mpc_plane_any_size'])
# 3 objects at THEIR dates: MPC one opposition (q > 4), OrbitSift, Giorgi
Q = dict(np.load(DL / 'work/pool.npz')); d = ang(place(X, Q['t'].ravel(), Q['obs'].reshape(-1, 3)), Q['u'].reshape(-1, 3)).reshape(-1, 3).max(1); OUT['their_dates'] = [dict(name=str(Q['name'][n]), deg=round(float(d[n]), 2), arc_days=round(float(Q['arc'][n]), 1), dates=np.round(Q['t'][n][[0, 2]], 1).tolist()) for n in np.argsort(d)[:8]]; say(len(d), 'objects at their own dates', OUT['their_dates'])
B = np.load(DL / 'work/pub.npz'); d = ang(place(X, B['t'], B['obs']), vec(B['ra'], B['dec'])); n = np.argsort(d)[:200]; seen = {}
for m in n: seen.setdefault(str(B['name'][B['num'][m]]), round(float(d[m]), 3))
OUT['published_positions'] = list(seen.items())[:6]; say(len(d), 'published positions', OUT['published_positions'])
# 4 tracklets, with the same search on shifted paths as the chance level
I = dict(np.load(DL / 'itf_all.npz')); tt = I['t']; g = np.arange(tt.min() - 2, tt.max() + 2, 1.); PG = place(X, g)
def tracks(dra, dde):
    a, b = rd(PG); W = vec(a + dra / np.cos(np.radians(b)), b + dde); k = np.clip(np.searchsorted(g, tt) - 1, 0, len(g) - 2); w = (tt - g[k])[:, None]; u = W[k] * (1 - w) + W[k + 1] * w; u /= np.linalg.norm(u, axis=1)[:, None]; d = ang(u, vec(I['ra'], I['dec'])) * 3600; a, b = a + dra / np.cos(np.radians(b)), b + dde
    vx = ((a[k + 1] - a[k] + 180) % 360 - 180) * np.cos(np.radians(b[k])) * 3600; vy = (b[k + 1] - b[k]) * 3600; dv = np.hypot(I['vx'] - vx, I['vy'] - vy); e = np.hypot(.7 / np.maximum(I['dt'], .003), 3.); return d, dv, (dv < 3 * e) & (I['n'] > 1), vx, vy
d, dv, mo, vx, vy = tracks(0, 0); n = np.argsort(d)[:12]; row = lambda m: dict(tracklet=str(I['key'][m]), jd=round(float(tt[m]), 3), arcsec=round(float(d[m]), 1), mag=round(float(I['mag'][m]), 1), n=int(I['n'][m]), motion_differs=round(float(dv[m]), 1), our_motion=round(float(np.hypot(vx[m], vy[m])), 1), motion_fits=bool(mo[m]))
OUT['tracklets'] = dict(total=len(tt), nearest=[row(m) for m in n], within_30=int((d < 30).sum()), within_30_motion=int(((d < 30) & mo).sum()), within_120_motion=[row(m) for m in np.flatnonzero((d < 120) & mo)]); c = []
for a, b in [(x, y) for x in (-2, -1, 0, 1, 2) for y in (-1, 0, 1) if (x, y) != (0, 0)]: q_ = tracks(a, b); c.append((int((q_[0] < 30).sum()), int(((q_[0] < 30) & q_[2]).sum()), int(((q_[0] < 120) & q_[2]).sum())))
OUT['tracklets']['shifted_paths'] = c; say('tracklets', OUT['tracklets'])
# 5 reported orbits
B, lim, Hs, rec = K.supp; r = []
for (y, epo), v in zip(B, rec):
    h = np.cross(y[:3], y[3:]); w = float(ang(h / np.linalg.norm(h), pole)); pl = None
    if epo:
        t = 2460571.5; st = np.array([y], float); _drift_all(st, np.array([t - epo])); pl = round(float(ang(observe(st, 0., K.sun(t), core.earth(np.array([t]))[0])[0, :3], place(X, t)[0])), 2)
    r.append((w, dict(name=v['name'], mpc=v['mpc'], a=round(v['a'], 2), e=round(v['e'], 3), i=round(v['i'], 2), pole_deg=round(w, 2), place_deg=pl, src=v['src'])))
r.sort(key=lambda q: q[0]); OUT['reported_plane'] = [q[1] for q in r[:8]]; OUT['reported_place'] = sorted([q[1] for q in r if q[1]['place_deg'] is not None], key=lambda q: q['place_deg'])[:5]; say(len(r), 'reported orbits; plane', OUT['reported_plane'], '\n place in Sept 2024', OUT['reported_place'])
# 6 our own
O = json.load(open(H / 'our_orbits.json')); r = []
for n, o in O.items():
    x = np.array(o['state'], float); g_ = float(np.round(o['epoch'] - core.TG) + core.TG); x[:3] += (g_ - o['epoch']) * x[3:]; t = np.array([fr.t0]); U = core.look(x, g_, t, core.earth(t), core.P, core.MASS)[0]; e = core.elements(x, g_); r.append((round(float(ang(U / np.linalg.norm(U), place(X, t)[0])), 1), n, round(float(e['a']), 1), round(float(e['i']), 1)))
OUT['ours'] = sorted(r)[:5]; say('our orbits: degrees away', OUT['ours']); OUT['C_same_sector'] = [r['name'] for r in csv.DictReader(open(ROOT / 'results/OBJECTS.csv')) if re.match(r'S(83|56) ', r['name'])]; say('list entries in S83 or S56', OUT['C_same_sector'])
# 7 JPL sb_ident, geocentre
def sx(v, h=False): m = 'M' if v < 0 else ''; v = abs(v) / (15 if h else 1); x = round(v * 3600, 1); return m + f'{int(x // 3600):02}-{int(x % 3600 // 60):02}-{x % 60:04.1f}'
OUT['jpl'] = {}
for day in ('2024-09-18_00:00:00', '2025-10-15_06:00:00'):
    from astropy.time import Time
    t = Time(day.replace('_', ' '), scale='utc').tdb.jd; a, b = rd(place(X, t)[0]); q = {'mpc-code': '500', 'obs-time': day, 'fov-ra-center': sx(float(a), True), 'fov-dec-center': sx(float(b)), 'fov-ra-hwidth': .1, 'fov-dec-hwidth': .1, 'two-pass': 'true', 'suppress-first-pass': 'true'}; res = 'failed'
    for n in range(4):
        try:
            w = requests.get('https://ssd-api.jpl.nasa.gov/sb_ident.api', params=q, timeout=200); 
            if w.status_code == 200: w = w.json(); k = 'data_second_pass' if 'data_second_pass' in w else 'data'; res = dict(fields=w.get('fields_second') or w.get('fields'), rows=(w.get(k) or [])[:12], n=len(w.get(k) or [])); break
            res = f'failed {w.status_code} {w.text[:200]}'
        except (requests.RequestException, ValueError) as e: res = 'failed ' + type(e).__name__
        time.sleep(5 * (n + 1))
    OUT['jpl'][day] = res; say('JPL', day, sx(float(a), True), sx(float(b)), res)
json.dump(OUT, open(sys.argv[3], 'w'), indent=1, default=float); say(f'{time.time()-T0:.0f} s')
