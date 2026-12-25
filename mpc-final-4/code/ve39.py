"""2025 VE39 lies 4 arcmin from A35 in 2024 by its listed orbit. Its own measured places (MPC observations service) against the orbit from the file alone, and one orbit through both.
  SPLITS=.. SPLITS_CACHE=.. python ve39.py FILE.psv OUT.json"""
import sys, os, json, math, requests, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import run_splits as R; S = R.S
P = R.read(sys.argv[1]); s = R.make(P); p, c0, cov = s.fit()
r = requests.get('https://data.minorplanetcenter.net/api/get-obs', json=dict(desigs=['2025 VE39'], output_format=['ADES_DF']), headers={'User-Agent': 'python-client'}, timeout=50); r.raise_for_status(); D = r.json()[0]['ADES_DF']; codes = {}
for k in sorted({d['stn'] for d in D} - set(S.STN)):
    z = requests.get('https://data.minorplanetcenter.net/api/obscodes', json=dict(obscode=k), timeout=30).json(); S.STN[k] = (float(z['longitude']), float(z['rhocosphi']), float(z['rhosinphi']))
D = sorted(D, key=lambda d: d['obstime' if 'obstime' in d else 'obsTime']); T = [d.get('obstime') or d.get('obsTime') for d in D]; t = S.Obj(T, [d['stn'] for d in D], [d['ra'] for d in D], [d['dec'] for d in D], [.2] * len(D), [.2] * len(D), t0=s.t0)
u = S.model(p, s.F, s.o0, s.k0, t.jd, t.obs, S.PT, S.PP, S.MASS); a = np.degrees(np.arctan2(u[:, 1], u[:, 0])) % 360; d = np.degrees(np.arcsin(u[:, 2])); e, n = (t.ra - a) * np.cos(np.radians(t.de)) * 3600, (t.de - d) * 3600
Q = P + [dict(obsTime=x, stn=y['stn'], ra=y['ra'], dec=y['dec'], rmsRA='.2', rmsDec='.2') for x, y in zip(T, D)]; b = R.make(Q).fit(); O = dict(positions=len(D), first=T[0], last=T[-1], measured_minus_a35=[dict(utc=x, stn=y['stn'], east=float(f), north=float(g), arcsec=float(math.hypot(f, g))) for x, y, f, g in zip(T, D, e, n)], chi2_one_orbit_through_both=b[1], dof=2 * len(Q) - 6)
json.dump(O, open(sys.argv[2], 'w'), indent=1); print(O['positions'], O['first'], O['last'], O['measured_minus_a35'][0], O['measured_minus_a35'][-1], b[1], O['dof'])
