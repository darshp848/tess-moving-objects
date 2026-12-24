"""Could the S1 1-2 peak (z 33.1) and the S29 1-1 peak (z 30.2) be one body? Crude two-body test, no fit.
Take the sky places at the start and end of the S1 track (twopeaks.json), try every pair of distances from TESS there
(6 to 30 au), form the heliocentric state, carry it 762 days as a two-body orbit about the Sun and compare with the S29 track.
  TESS_KNOWN_CACHE=... python review/reversed/link2.py"""
import sys, json, numpy as np
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import asteroids as A
from search import known as K
tw = {r['field']: r for r in json.load(open(Path(__file__).resolve().parent / 'twopeaks.json'))}; a, b = tw['s0001_1_2'], tw['s0029_1_1']
unit = lambda s: K.sky2unit(s['ra'], s['dec'])
def helio(sec, t):
    sun = K.sun_state(t + 2457000)[0][0]; return K.tess(sec)(t) - sun
t1, t3 = a['sky'][0]['btjd'], a['sky'][2]['btjd']; u1, u3 = unit(a['sky'][0]), unit(a['sky'][2]); R1, R3 = helio(1, t1), helio(1, t3)
tb = np.array([s['btjd'] for s in b['sky']]); ub = np.array([unit(s) for s in b['sky']]); Rb = np.array([helio(29, t) for t in tb])
g = np.arange(6, 30, .02); D1, D3 = np.meshgrid(g, g, indexing='ij'); k = np.abs(D1 - D3) < .6; D1, D3 = D1[k], D3[k]      # radial speed up to 0.026 au/day
P1 = R1[:, None] + D1 * u1[:, None]; P3 = R3[:, None] + D3 * u3[:, None]; tm = (t1 + t3) / 2; Pm = (P1 + P3) / 2; V = (P3 - P1) / (t3 - t1)
r = np.linalg.norm(Pm, axis=0); Pm = Pm + A.GM * Pm / r ** 3 * (t3 - t1) ** 2 / 8      # chord to arc: the midpoint of the true path lies outside the chord
en = (V ** 2).sum(0) / 2 - A.GM / r; ok = en < 0; res = []
for j, t in enumerate(tb):
    P = A.kepler(Pm, V, t - tm); d = P - Rb[j][:, None]; dn = np.linalg.norm(d, axis=0); res.append(np.degrees(np.arccos(np.clip((d / dn * ub[j][:, None]).sum(0), -1, 1))))
res = np.array(res); miss = res.max(0); miss[~ok] = 999; i = np.argmin(miss)
aa = -A.GM / (2 * en[i]); h = np.cross(Pm[:, i], V[:, i]); e = np.sqrt(max(0, 1 + 2 * en[i] * (h @ h) / A.GM ** 2)); eps = np.deg2rad(23.4393); hz = h @ np.array([0, -np.sin(eps), np.cos(eps)])
out = dict(best_miss_deg=[float(x) for x in res[:, i]], d1=float(D1[i]), d3=float(D3[i]), r_au=float(r[i]), a=float(aa), e=float(e), incl=float(np.degrees(np.arccos(hz / np.linalg.norm(h)))), n_tried=int(k.sum()), n_bound=int(ok.sum()),
           n_within_0p2deg=int((miss < .2).sum()), n_within_1deg=int((miss < 1).sum()), fitted_delta_s1=a['delta'], fitted_delta_s29=b['delta'])
# chance: the same test against the S29 place moved by 5 and 10 deg along RA
ctl = {}
for sh in (-10, -5, 5, 10):
    ub2 = np.array([K.sky2unit(s['ra'] + sh, s['dec']) for s in b['sky']]); m2 = np.zeros(len(D1))
    for j, t in enumerate(tb):
        P = A.kepler(Pm, V, t - tm); d = P - Rb[j][:, None]; dn = np.linalg.norm(d, axis=0); m2 = np.maximum(m2, np.degrees(np.arccos(np.clip((d / dn * ub2[j][:, None]).sum(0), -1, 1))))
    m2[~ok] = 999; ctl[sh] = float(m2.min())
out['control_best_miss_deg_shifted_ra'] = ctl
# predicted motion at S29 for the best orbit
P = np.array([A.kepler(Pm[:, [i]], V[:, [i]], t - tm)[:, 0] - Rb[j] for j, t in enumerate(tb)]); out['pred_delta_s29'] = float(np.linalg.norm(P[1]))
un = P / np.linalg.norm(P, axis=1)[:, None]; out['pred_rate_px_day'] = float(np.degrees(np.arccos(np.clip(un[0] @ un[2], -1, 1))) * 3600 / 21 / (tb[2] - tb[0])); out['obs_rate_px_day_s29'] = float(np.degrees(np.arccos(np.clip(ub[0] @ ub[2], -1, 1))) * 3600 / 21 / (tb[2] - tb[0]))
print(json.dumps(out, indent=1)); json.dump(out, open(Path(__file__).resolve().parent / 'link2.json', 'w'), indent=1)
