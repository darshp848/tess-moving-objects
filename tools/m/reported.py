"""UNFINISHED: prints the joint orbit only; the comparison with reported orbits was not written. No result rests on it. Is a pair of tracks a reported object whose place along the orbit was not published?
Each reported orbit (a, e, i, node, peri fixed as printed) is moved with ONE free number, the mean anomaly, to both sectors at once and compared with the two tracks (5 places each, 20 days).
  PYTHONPATH=tools/p:tools/c python reported.py SUPP.json.gz F1 MODE1 X1 Y1 F2 MODE2 X2 Y2     run in a worktree of branch linker
Two readings of the printed elements are tried: around the Sun and around the barycentre. Two-body motion for two years (error far below a pixel). All other reported orbits are the controls."""
import sys, gzip, json, numpy as np
a = sys.argv[1:]; sys.argv = ['x']
import third
from lite import link, known, ephem
J = json.load(gzip.open(a[0])); J = [r for r in J if None not in (r['a'], r['e'], r['i'], r['node'], r['peri']) and 0 <= r['e'] < 1 and r['a'] > 5]
ts = [third.track(a[i], a[i + 1], float(a[i + 2]), float(a[i + 3])) for i in (1, 5)]; q = link.fit(ts); C = known.CLIGHT; T = []; U = []; O = []
D = link.Data(sorted(ts, key=lambda t: t['line']['start'])); p = np.array(q['par']); u0 = p[0] * D.F[0] + p[1] * D.F[1] + D.F[2]; X = D.o0 + u0 / p[4]; V = (p[2] * D.F[0] + p[3] * D.F[1] + p[5] * u0) / p[4]     # state of the joint orbit: stands for the tracks
k0 = int(round(D.t0 - link.PT[0])); E = np.radians(84381.448 / 3600); R = np.array([[1, 0, 0], [0, np.cos(E), np.sin(E)], [0, -np.sin(E), np.cos(E)]])
if __name__ == '__main__':
    print('joint orbit', {k: round(float(q[k]), 3) for k in ('chi2', 'prob', 'r', 'a', 'e', 'i')}); print('fields of a track:', list(ts[0])[:20]); print('line:', {k: (np.shape(v) or v) for k, v in ts[0]['line'].items()})
