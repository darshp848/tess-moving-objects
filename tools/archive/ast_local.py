"""Places of bright numbered asteroids (MPCORB, own N-body integration) in the first and last image of every Mt Lemmon / Bok / Spacewatch night. No SkyBoT. python ast_local.py OUT NAME [NAME ...]"""
import sys, json, gzip, time, numpy as np, requests, eph; from astropy.time import Time; from scipy.integrate import solve_ivp; from concurrent.futures import ThreadPoolExecutor; from catch_geo import inside
R = '../../results/archive/'; out = sys.argv[1]; SITE = dict(catalina_lemmon='G96', catalina_bokneosurvey='V00', spacewatch='691'); N = []
for nm in sys.argv[2:]:
    G = {}
    for v in json.load(open(R + f'{nm}_catch.json'))['images']:
        if v['edge_arcsec'] > 12: G.setdefault((int(v['jd_mid'] - .2), v['source'], '' if v['source'] == 'spacewatch' else v['product'].split('_')[-3]), []).append(v)
    N += [(nm, k, sorted(L, key=lambda v: v['jd_mid'])) for k, L in sorted(G.items()) if len(L) >= 2]
import os; FC = '/tmp/claude-0/s/710951617327/scratchpad/fov.json'; CA = json.load(open(FC)) if os.path.exists(FC) else {}
if os.environ.get('NEED'):     # only nights with a corrected date or without a "right" so far
    import glob; OK = {(d['object'], tuple(d['key'])) for f in glob.glob(R + 'cssok*_*.json') for d in json.load(open(f)) if d['state'] == 'right'}; N = [(nm, k, L) for nm, k, L in N if (nm, k) not in OK and os.environ.get('SRC', '') in k[1]]
def fov(x):
    nm, k, L = x; a, b = L[0], L[-1]; ja, jb = sorted((a.get('jd_header', a['jd_mid']), b.get('jd_header', b['jd_mid'])))
    if a['product'] in CA and b['product'] in CA: return CA[a['product']], CA[b['product']]
    for q in range(6):
        try: F = {v['product_id']: v['fov'] for v in requests.get('https://catch-api.astro.umd.edu/fixed', params=dict(ra=f"{a['ra']:.5f}", dec=f"{a['dec']:.5f}", sources=k[1], start_date=Time(ja - .05, format='jd').iso[:16], stop_date=Time(jb + .05, format='jd').iso[:16], radius=3), timeout=60).json()['data']}; CA.update(F); return F[a['product']], F[b['product']]
        except Exception: time.sleep(2 + 2 * q)
    return None
with ThreadPoolExecutor(3) as ex: FV = list(ex.map(fov, N))
json.dump(CA, open(FC, 'w')); print(time.strftime('%H:%M:%S', time.gmtime()), 'nights', len(N), 'corners', sum(f is not None for f in FV), flush=True); E = []
from functools import lru_cache
@lru_cache(None)
def epj(e): return Time(f"{unp(e[0])}{e[1:3]}-{unp(e[3]):02d}-{unp(e[4]):02d}").jd
unp = lambda c: int(c) if c.isdigit() else ord(c) - 55 if c.isupper() else ord(c) - 61
for l in gzip.open('/tmp/claude-0/s/710951617327/scratchpad/MPCORB.DAT.gz', 'rt', errors='replace'):
    if len(l) < 160 or not l[8:13].strip().replace('.', '').replace('-', '').isdigit() or l[5:7] != '  ': continue
    try: H = float(l[8:13])
    except ValueError: continue
    if H > float(__import__("os").environ.get("HMAX", "16.2")): continue
    e = l[20:25]
    try: E.append((l[:5], H, epj(e), *[float(x) for x in (l[26:35], l[37:46], l[48:57], l[59:68], l[70:79], l[92:103])]))
    except (ValueError, IndexError): continue
ep = np.array([x[2] for x in E]); u = np.unique(ep, return_counts=True); m = ep == u[0][u[1].argmax()]; E = [x for x, k in zip(E, m) if k]; T0 = float(u[0][u[1].argmax()]); A = np.array([x[1:] for x in E], float); print('asteroids', len(E), 'epoch', T0, flush=True)
H, _, M, w, om, i, e, a = A.T; M, w, om, i = np.radians([M, w, om, i]); n = np.sqrt(eph.GM / a ** 3); ob = np.radians(84381.448 / 3600); cw, sw, co, so, ci, si = np.cos(w), np.sin(w), np.cos(om), np.sin(om), np.cos(i), np.sin(i)
PQ = np.array([[co * cw - so * sw * ci, so * cw + co * sw * ci, sw * si], [-co * sw - so * cw * ci, -so * sw + co * cw * ci, cw * si]]); PQ = np.stack([PQ[:, 0], PQ[:, 1] * np.cos(ob) - PQ[:, 2] * np.sin(ob), PQ[:, 1] * np.sin(ob) + PQ[:, 2] * np.cos(ob)], 1)
def kep(t, k=slice(None)):
    m = M[k] + n[k] * (t - T0); x = m + e[k] * np.sin(m)
    for _ in range(12): x = x - (x - e[k] * np.sin(x) - m) / (1 - e[k] * np.cos(x))
    r = a[k] * (1 - e[k] * np.cos(x)); X = a[k] * (np.cos(x) - e[k]); Y = a[k] * np.sqrt(1 - e[k] ** 2) * np.sin(x); vx = -a[k] ** 2 * n[k] / r * np.sin(x); vy = a[k] ** 2 * n[k] / r * np.sqrt(1 - e[k] ** 2) * np.cos(x); return (PQ[0][:, k] * X + PQ[1][:, k] * Y), (PQ[0][:, k] * vx + PQ[1][:, k] * vy)
use = np.zeros(len(E), bool); near = []
for nm, k, L in N:
    j = eph.utc2tdb(L[0]['jd_mid']); o = np.ravel(eph.observer(np.array([L[0]['jd_mid']]), '568')) - np.ravel(eph.body(10, j)); p, _ = kep(j); d = p - o[:, None]; D = np.linalg.norm(d, axis=0); r = np.linalg.norm(p, axis=0); c, s = np.radians([L[0]['ra'], L[0]['dec']]); un = np.array([np.cos(s) * np.cos(c), np.cos(s) * np.sin(c), np.sin(s)]); near.append(np.where((un @ d / D > np.cos(np.radians(7.))) & (H + 5 * np.log10(r * D) < float(__import__("os").environ.get("VMAX", "20")) + .1))[0]); use[near[-1]] = True
ix = np.where(use)[0]; print(time.strftime('%H:%M:%S', time.gmtime()), 'to integrate', len(ix), flush=True); t = np.array([[eph.utc2tdb(L[0]['jd_mid']), eph.utc2tdb(L[-1]['jd_mid'])] for _, _, L in N]).ravel(); so_ = np.argsort(-t); P = np.empty((len(ix), len(t), 6), np.float64)
sun, vs = np.ravel(eph.body(10, T0)), np.ravel(eph.bodyv(10, T0))[-3:]
for c in range(0, len(ix), 5000):
    q = ix[c:c + 5000]; p, v = kep(T0, q); y0 = np.r_[p + sun[:, None], v + vs[:, None]].ravel(); nn = len(q)
    def acc(tt, y):
        y = y.reshape(6, nn); ac = np.zeros((3, nn))
        for b, mm in eph.BOD: d = y[:3] - eph.body(b, tt)[:, None]; ac -= eph.GM * mm * d / (d * d).sum(0) ** 1.5
        return np.r_[y[3:], ac].ravel()
    te = t[so_]; bk = te < T0; assert bk.all(); z = solve_ivp(acc, (T0, te.min() - 1), y0, method='DOP853', rtol=1e-10, atol=1e-12, t_eval=te, max_step=60); P[c:c + 5000][:, so_] = z.y.reshape(6, nn, -1).transpose(1, 2, 0); print(time.strftime('%H:%M:%S', time.gmtime()), c + nn, 'of', len(ix), flush=True)
pos = {v: k for k, v in enumerate(ix)}; O = []
for q, ((nm, k, L), f) in enumerate(zip(N, FV)):
    r = dict(object=nm, key=list(k), night=Time(k[0] + .7, format='jd').iso[:10], images=[dict(product=v['product'], jd_mid=v['jd_mid'], cutout=v['cutout']) for v in (L[0], L[-1])], asteroids=[]); O.append(r)
    if f is None: continue
    g = [pos[v] for v in near[q]]; pl = []
    for s, v in enumerate((L[0], L[-1])):
        y = P[g][:, 2 * q + s]; ob_ = np.ravel(eph.observer(np.array([v['jd_mid']]), SITE[k[1]])); d = y[:, :3] - ob_
        for _ in range(3): lt = np.linalg.norm(d, axis=1) / eph.C; d = y[:, :3] - y[:, 3:] * lt[:, None] - ob_
        D = np.linalg.norm(d, axis=1); pl.append((np.degrees(np.arctan2(d[:, 1], d[:, 0])) % 360, np.degrees(np.arcsin(d[:, 2] / D)), D, np.linalg.norm(y[:, :3] - np.ravel(eph.body(10, t[2 * q])), axis=1)))
    V = H[near[q]] + 5 * np.log10(pl[0][2] * pl[0][3]) + .035 * np.degrees(np.arccos(np.clip((pl[0][2] ** 2 + pl[0][3] ** 2 - 1) / 2 / pl[0][2] / pl[0][3], -1, 1))) + .15
    for z in np.argsort(V):
        if 15.8 < V[z] < float(__import__("os").environ.get("VMAX", "20")) and all(inside(f[s], pl[s][0][z], pl[s][1][z]) > 200 for s in (0, 1)): r['asteroids'].append(dict(num=E[near[q][z]][0], V=round(float(V[z]), 1), places=[(round(float(pl[s][0][z]), 6), round(float(pl[s][1][z]), 6)) for s in (0, 1)]))
json.dump(O, open(out, 'w'), indent=0); print(time.strftime('%H:%M:%S', time.gmtime()), 'asteroids per night', [len(r['asteroids']) for r in O])
