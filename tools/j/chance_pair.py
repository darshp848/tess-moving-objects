"""Chance count for one link: the peaks of the second list (forward without a known object, and reversed with the velocity turned round)
are put at random places on the CCD, keep speed and distance, and go through the box, the speed test, the orbit fit and session P's grade
(orbit, brightness left out, distances inside the sectors). Uses tools/p on branch linker unchanged.
python chance_pair.py F1 M1 X Y F2 M2 x0 x1 y0 y1 v0 v1 [N]"""
import sys, numpy as np, json
sys.path[:0] = ['/home/user/lk/tools/p', '/home/user/lk', '/home/user/lk/tools/c']
import lite, link_all as A
from lite import link
a = sys.argv; f1, m1, X, Y, f2, m2 = a[1], a[2], float(a[3]), float(a[4]), a[5], a[6]; x0, x1, y0, y1, v0, v1 = map(float, a[7:13]); N = int(a[13]) if len(a) > 13 else 300
C = lite.collect(); J1, J2 = C[f1, m1]['json'], C[f2, m2]['json']; L1, L2 = lite.Lite(J1, m1), lite.Lite(J2, m2); rng = np.random.default_rng(7)
h1 = min(J1['peaks']['fwd'], key=lambda h: np.hypot(h['x'] - X, h['y'] - Y)); t1 = L1.track(h1); t1.update(h=h1, delta=h1['delta'], key=(f1, m1))
for name, H in (('forward', [h for h in J2['peaks']['fwd'] if h['good'] and h['z'] >= 6.5 and not h.get('known')]), ('reversed', [dict(h, vx=-h['vx'], vy=-h['vy'], va=-h['va'], vb=-h['vb']) for h in J2['peaks']['rev'] if h['good'] and h['z'] >= 6.5])):
    nb = nv = nl = ng = ne = 0
    # places are drawn inside the widened box only; the weight is the share of the CCD that the box covers
    bx = (max(0, x0 - 15), min(2047, x1 + 15)); by = (max(0, y0 - 15), min(2047, y1 + 15)); w = (bx[1] - bx[0]) * (by[1] - by[0]) / 2048**2
    for h in H:
        if not v0 - .5 < np.hypot(h['vx'], h['vy']) < v1 + .5: continue
        nv += 1
        for _ in range(N):
            q = dict(h, x=rng.uniform(*bx), y=rng.uniform(*by)); q.pop('ends', None)
            try: t2 = L2.track(q)
            except Exception as e: ne += 1; err = e; continue
            t2.update(h=q, delta=h['delta'], key=(f2, m2)); r = link.fit([t1, t2]); ok = link.verdict(r) == 'LINK'; nl += ok
            if ok: ng += all(abs(np.log(d / t['delta'])) < 3 * A.s_d(t) for d, t in zip([r['rho']], [t1]))
    print(name, 'peaks', len(H), 'with the right speed', nv, 'box share', round(w, 4), 'trials each', N, 'linked', nl, 'also right distance', ng, 'errors', ne, (repr(err) if ne else ''), '=> expected chance links', round(w * nl / N, 5), ', with distance', round(w * ng / N, 5), flush=True)
