"""Exposures of the NOIRLab archive (raw frames too) along a path. siapath.py ORBITS.json OBJ FROM TO STEP(days) SIZE(deg) -> S/q/path_OBJ_FROM.json; list only, no pixels."""
import sys, os, json, numpy as np; a = sys.argv[1:]; from astropy.time import Time; sys.argv = ['x', a[0]]; import sia, ours; from concurrent.futures import ThreadPoolExecutor
S = os.environ['S']; O = json.load(open(a[0]))[a[1]]; T = np.arange(Time(a[2]).mjd, Time(a[3]).mjd, float(a[4])); Q = ours.place(O, T + 2400000.5, 'W84'); sun = [ours.core.P[int(t + 2400000.5 - ours.core.TG), 0] - ours.core.earth(np.array([t + 2400000.5]))[0] for t in T]; out = {}; bad = 0; done = [0]
def f(i):
    q, s = Q[i], sun[i] / np.linalg.norm(sun[i]); u = ours.unit(q['ra'], q['dec'])
    if u @ s > np.cos(np.radians(42)): return []
    r = sia.rows(q['ra'], q['dec'], float(a[5])); done[0] += 1; done[0] % 20 or print(done[0], len(T), len(out), flush=True); return r
with ThreadPoolExecutor(3) as p:
    for t, r in zip(T, p.map(f, range(len(T)))):
        if isinstance(r, str): bad += 1; continue
        for z in r:
            if z['date_obs'][:2] == '20' and abs(Time(z['date_obs'][:19]).mjd - t) < float(a[4]) and z['prodtype'].startswith('image'): out.setdefault(z['date_obs'][:19], set()).add(z['access_url'].split('siaRef=')[1].split('&')[0].split('.fits')[0] + '|' + z['obs_bandpass'][:6] + '|' + z['exptime'])
json.dump({k: sorted(v) for k, v in sorted(out.items())}, open(f'{S}/q/path_{a[1]}_{a[2]}.json', 'w'), indent=0); print('DONE', a[1:], 'failed queries', bad, 'times', len(out), list(sorted(out))[:3], list(sorted(out))[-3:])
