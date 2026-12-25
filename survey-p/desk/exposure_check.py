"""Known objects at the exact time and place of each ground position of a signal, and the final orbit against all lists of places. Under 1 GB of memory.
  exposure_check.py POSITIONS.json ORBIT.json OUT.json [SKYDEX_CLONE [MORE_POSITIONS.json]] [--no-jpl]
JPL's identification service from the observatory of each DECam place (asteroids and comets in one question, box +-0.05 deg), and our own copy of the MPC orbits and JPL comets
at the same moments (from the Earth's centre plus the site). Then every text table of the SkyDex clone that has places and dates."""
import csv, datetime as dt, json, re, sys, time, requests, numpy as np
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parents[1] / 'tools/d')]; import core; from core import DL; from kernels import observe
csv.field_size_limit(10**9); P = json.load(open(sys.argv[1])); P = P.get('P4', P)['positions'] + (json.load(open(sys.argv[5])) if len(sys.argv) > 5 else []); O = json.load(open(sys.argv[2])); X = np.array(O['state_barycentric_icrf_au_auperday']); E0 = O['epoch_jd_tdb']; OUT = dict(jpl=[], mpc=[])
jd = lambda s: 2440587.5 + dt.datetime.fromisoformat(s.replace('Z', '+00:00')).timestamp() / 86400
def place(t, ob): U = core.look(X, E0, np.asarray(t, float), ob, core.P, core.MASS); return U / np.linalg.norm(U, axis=1)[:, None]
sep = lambda a, b: 2 * np.degrees(np.arcsin(np.clip(np.linalg.norm(a - b, axis=-1) / 2, 0, 1))) * 3600
def sx(v, h=False): m = 'M' if v < 0 else ''; x = round(abs(v) / (15 if h else 1) * 3600, 1); return m + f'{int(x // 3600):02}-{int(x % 3600 // 60):02}-{x % 60:04.1f}'
num = lambda v: float(str(v).replace("E+", "e").replace("E", "e"))
with np.load(DL / 'objects.npz') as z: tj, name, a, ep, y0 = z['tj'], z['name'].astype('S28'), z['a'].astype('f4'), z['ep'], z['y0'].astype('f8')
S = np.load(DL / 'states.npy', mmap_mode='r'); seen = set()
for p in P:
    if p['stn'] != 'W84' or p['utc_mid'] in seen: continue
    seen.add(p['utc_mid']); u = jd(p['utc_mid']); t = float(core.utc2tdb(u)); ob = core.ground(u, 'W84'); me = core.unit(p['ra_deg'], p['dec_deg']); row = dict(utc=p['utc_mid'], orbit_minus_place_arcsec=round(float(sep(place([t], ob)[0], me)), 2))
    k = int(np.argmin(abs(tj - t))); sun = core.P[0, 0] * 0 + core.K[0, 10].compute(t) / core.AU; o = observe(np.array(S[k], float), t - tj[k], sun, ob[0]); d = sep(o[:, :3], me); d[o[:, 3] == 0] = 9e9
    for n in np.flatnonzero(d < 2.5 * 3600):                                 # the stored orbits begin in July 2018: near ones run again from their own epoch, all planets
        c = int(round(ep[n] - core.TG)); y = np.r_[y0[n][:3] + core.P[c, 0], y0[n][3:] + (core.P[c + 1, 0] - core.P[c - 1, 0]) / 2]; w = core.look(y, core.TG + c, np.array([t]), ob, core.P, core.MASS)[0]; d[n] = sep(w / np.linalg.norm(w), me)
    i = np.argsort(d)[:4]; f = np.flatnonzero(a > 5.5); f = f[np.argsort(d[f])[:2]]
    row.update(within_30=int((d < 30).sum()), nearest=[(name[n].decode(), round(float(d[n]), 1)) for n in i], nearest_distant=[(name[n].decode(), round(float(d[n] / 60), 1)) for n in f]); OUT['mpc'].append(row); print('MPC orbits', row, flush=True); del o, d
del S, name, a, y0
if len(sys.argv) > 4:
    G = Path(sys.argv[4]); g = np.arange(2446100., 2462000., 2.); U = place(g, core.earth(g)); near = []; nf = nt = 0; R_ = ('ra', 'ra_deg', 'radeg', 'ra_obs', 'ra_j2000', 'ra_icrs', 'ra_obs_deg', 'ra_meas', 'ra_geo_deg'); D_ = tuple(x.replace('ra', 'dec', 1) for x in R_) + ('de',)
    def tm(k, v):
        try: f = float(v)
        except ValueError:
            try: return 2440587.5 + dt.datetime.fromisoformat(v.strip().replace('Z', '').replace(' ', 'T')).replace(tzinfo=dt.timezone.utc).timestamp() / 86400
            except ValueError: return None
        return f if 2.44e6 < f < 2.47e6 else f + 2400000.5 if 4e4 < f < 7e4 else f + 2457000 if 'btjd' in k and 0 < f < 6000 else None
    for p in sorted(G.rglob('*')):
        if p.suffix.lower() not in ('.csv', '.psv', '.tsv', '.txt') or not p.is_file() or p.stat().st_size > 3e7: continue
        L = [l for l in open(p, encoding='utf8', errors='replace').read().splitlines() if l.strip() and l[0] not in '#!']
        if len(L) < 2: continue
        s = max(',|\t', key=L[0].count); h = [x.strip().lower() for x in next(csv.reader([L[0]], delimiter=s))]; ia, id_ = next((i for i, x in enumerate(h) if x in R_), None), next((i for i, x in enumerate(h) if x in D_), None); ti = [i for i, x in enumerate(h) if re.search(r'jd|date|time|epoch|utc', x)]
        if ia is None or id_ is None or not ti: continue
        R = []
        for r in csv.reader(L[1:], delimiter=s):
            if len(r) != len(h): continue
            try: x, y = float(r[ia]), float(r[id_])
            except ValueError: continue
            j = next((v for v in (tm(h[i], r[i]) for i in ti) if v), None)
            if j and g[0] < j < g[-1]: R.append((j, x, y))
        if not R: continue
        R = np.array(R); nf += 1; nt += len(R); k = np.clip(np.searchsorted(g, R[:, 0]) - 1, 0, len(g) - 2); w = ((R[:, 0] - g[k]) / 2)[:, None]; u = U[k] * (1 - w) + U[k + 1] * w; d = sep(u / np.linalg.norm(u, axis=1)[:, None], core.unit(R[:, 1], R[:, 2])); m = d.argmin(); near.append((round(float(d[m] / 3600), 3), str(p.relative_to(G)), R[m].round(3).tolist()))
    OUT['skydex'] = dict(tables=nf, places=nt, nearest=sorted(near)[:8]); print('SkyDex', OUT['skydex'], flush=True)
json.dump(OUT, open(sys.argv[3], 'w'), indent=1, default=float)
for p in [] if '--no-jpl' in sys.argv else P:                               # JPL last: the service can take minutes per question
    if p['utc_mid'] not in seen: continue
    seen.discard(p['utc_mid'])
    q = {'mpc-code': 'W84', 'obs-time': dt.datetime.fromisoformat(p['utc_mid'].replace('Z', '+00:00')).strftime('%Y-%m-%d_%H:%M:%S'), 'fov-ra-center': sx(p['ra_deg'], True), 'fov-dec-center': sx(p['dec_deg']), 'fov-ra-hwidth': .05, 'fov-dec-hwidth': .05, 'two-pass': 'true', 'suppress-first-pass': 'true'}
    for kind in ('any',):
        r = None; err = ''
        for n in range(4):
            try:
                w = requests.get('https://ssd-api.jpl.nasa.gov/sb_ident.api', params=q, timeout=280)
                if w.status_code == 200: r = w.json(); break
                err = f'{w.status_code} {w.text[:160]}'
                if w.status_code == 400 and q['mpc-code'] == 'W84': q['mpc-code'] = '807'; continue
            except (requests.RequestException, ValueError) as e: err = type(e).__name__
            time.sleep(5 * (n + 1))
        if r is None: j = dict(failed=err)
        else:
            F = r.get('fields_second') or r.get('fields') or []; D = r.get('data_second_pass') or r.get('data') or []; c = next((i for i, f in enumerate(F) if 'center' in f and 'orm' in f), None); L = sorted(((num(v[c]), v[0], v[c + 1]) for v in D), key=lambda v: v[0]) if D and c is not None else []
            j = dict(n=len(D), observer=r.get('observer', {}).get('location'), time=r.get('observer', {}).get('obs_date'), nearest=L[:3], fields=F if D else None, keys=sorted(r))
        j.update(utc=p['utc_mid'], kind=kind, code=q['mpc-code']); OUT['jpl'].append(j); print('JPL', j, flush=True); time.sleep(1)
    json.dump(OUT, open(sys.argv[3], 'w'), indent=1, default=float)
import resource; print('memory MB', resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1000); json.dump(OUT, open(sys.argv[3], 'w'), indent=1, default=float)
