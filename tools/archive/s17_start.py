"""Orbit of the S17 object from worker B's ZTF arc (Aug 2019 to Jan 2020), as eight pseudo-positions on B's best two-body path, refitted with planets.
Errors 2.0"/2.355*1.5/S/N of each half window (S/N published by worker B), floor 0.1"."""
import json, subprocess, sys, numpy as np, eph, fit
SP = sys.argv[1]; sys.path.insert(0, SP + '/b')
import arc, archives as A
o = json.loads(subprocess.check_output(['git', '-C', eph.ROOT, 'show', 'origin/survey-b:results/followup/s0017_1_3_955_1606_arc.json'])); st = o['start']; p = np.array([o['windows'][-1]['best']]); P = arc.Path(st)
T = [(-59, 7.76), (-34, 7.68), (-19, 8.93), (-6, 7.5), (6, 7.5), (19, 8.93), (34, 7.68), (59, 7.76)]; mjd = np.array([st['mjd'] + a for a, _ in T]); U = P.sky(p, mjd, arc.observer(mjd))[0]
obs = [dict(jd=m + 2400000.5, ra=float(np.degrees(np.arctan2(u[1], u[0])) % 360), dec=float(np.degrees(np.arcsin(u[2]))), se=max(.1, 1.27 / (z / 2 ** .5)), sn=max(.1, 1.27 / (z / 2 ** .5)), site='I41', tag='B') for m, u, (_, z) in zip(mjd, U, T)]
s0 = json.load(open(eph.ROOT + '/results/archive/start_states.json'))['s17']; S, C, c2, r = fit.fit(s0['state'], s0['epoch'], obs); print('chi2', c2); print(np.round(r, 3).tolist())
q = fit.draw(S, C, 2000); E = [eph.elements(x, s0['epoch']) for x in q]
for k in ('a', 'e', 'i', 'node', 'peri', 'M', 'r'): v = np.array([e[k] for e in E]); print(k, np.round(np.nanpercentile(v, [16, 50, 84]), 3), o['windows'][-1]['elements'].get(k))
json.dump(dict(state=S.tolist(), cov=C.tolist(), epoch=s0['epoch'], source='worker B ZTF arc 2019, 8 pseudo-positions'), open(eph.ROOT + '/results/archive/s17_orbit0.json', 'w'))
