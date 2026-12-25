"""Orbits of the cloud that pass within TOL arcsec of the best track of a sum: python narrow.py C5 -> predicted places on unused Mt Lemmon nights within 45 to 110 days. Saves $S/g96/<no>_narrow.npz"""
import sys, os, json, time, numpy as np, glist, cloud; from astropy.time import Time
no = sys.argv[1]; TOL = float(sys.argv[2]) if len(sys.argv) > 2 else 3.; r = json.load(open(f'{glist.P}res/{no}_45.json')); P = []; O = []
for sd in range(100, 130):
    C = glist.make(no, n=4000, seed=sd); d = 0
    for t, a, b in r['track']: ra, de = C.places(t, 'g96'); d = np.maximum(d, np.hypot(((ra - a + 180) % 360 - 180) * np.cos(np.radians(b)) * 3600, (de - b) * 3600))
    k = np.unique(C.p[d < TOL].round(9), axis=0); P.append(k)
    if sum(map(len, P)) > 400: break
P = np.concatenate(P); print(no, 'orbits', len(P), 'from', sd - 99, 'clouds', flush=True)
C = glist.make(no, n=max(len(P), 10)); C.p = P; orb = cloud.orbit; C.S = orb.pack(C.fr, P, np.zeros(len(P))); C.span = 0; C.reach(130); el = C.S['el']; print({k: np.round(np.percentile(el[k], [16, 50, 84]), 2).tolist() for k in ('a', 'e', 'i', 'r')})
T0 = C.mjd0; out = []
for a, b in ((-110, -45), (45, 110)):
    pl = [C.places(T0 + d, 'g96') for d in np.linspace(a, b, 5)]; r0, d0 = np.median(pl[2][0]), np.median(pl[2][1]); rad = min(119, max(np.percentile(np.hypot((q[0] - r0) * np.cos(np.radians(d0)), q[1] - d0), 98) for q in pl) * 60 + 2)
    for v in glist.ask(r0, d0, T0 + a, T0 + b, rad):
        nm = v['product_id'].split(':')[-1]; t = glist.fix((v['mjd_start'] + v['mjd_stop']) / 2, nm); ra, de = C.places(t, 'g96'); fr = float((glist.inside(v['fov'], ra, de) > 20).mean())
        if fr > .2: out.append(dict(name=nm, t=t, listed=(v['mjd_start'] + v['mjd_stop']) / 2, frac=round(fr, 3), f='x', exp=v['exposure'], cut=v['cutout_url'].split('?')[0], ra=round(float(np.median(ra)), 5), dec=round(float(np.median(de)), 5), err=[round(float((ra.std()) * 3600 * np.cos(np.radians(np.median(de)))), 1), round(float(de.std() * 3600), 1)]))
out.sort(key=lambda q: q['t']); [print(q['name'], round(q['t'] - T0, 1), q['frac'], q['ra'], q['dec'], q['err'], q['exp']) for q in out]; json.dump(dict(no=no, images=out, p=P.tolist()), open(f'{glist.P}{no}_narrow.json', 'w'))
