import json, pickle, sys, numpy as np, joint as j, nbody, p4tr
from search import orbit, known
sys.path.insert(0, '/root/work/fu13'); import p4w
C = [[57842.5249, 215.688727, -25.411209, .35, '2089318 gri', 'T14'], [57842.5259, 215.688540, -25.411265, .35, '2089319 gri', 'T14']]; A = p4tr.tr('P111Q4l'); B = p4tr.tr('P103bVE'); g = json.load(open('/root/work/fu13/p4obs.json')); t2 = j.T('s0039_1_4', 1292.0, 39)
f = p4w.orb('p4now'); [p4tr.off(f, c, c[4]) for c in C]
P, _ = nbody.where(f, [C[0][0]], 500, nbody.code('T14')); r, d = P[0]; V = np.cov(np.array([(r - r[0]) * .903, d - d[0]]) * 3600); w, u = np.linalg.eigh(V); n = u[:, 0]; print('across the error line: %s arcsec' % [round(float(np.array([(c[1] - x[0]) * .903 * 3600, (c[2] - y[0]) * 3600]) @ n), 2) for c, (x, y) in zip(C, nbody.where(f, [c[0] for c in C], 2, nbody.code('T14'))[0])], 'along sd %.1f' % w[1]**.5)
G = B + C + g + A; m = j.J('p4', [t2], G); q = m.fit(f['p']); j.show(q, m, 'final'); pickle.dump({k: q[k] for k in ('p', 'C', 'chi', 'el')}, open('/root/work/fu13/p4fin.pkl', 'wb')); json.dump(G, open('/root/work/fu13/p4all.json', 'w'))
print('ground residual arcsec', [(o[4], np.round(np.array(e) * o[3], 2).tolist()) for o, e in zip(G, q['r'][2 * m.nt:-2].reshape(-1, 2))])
import copy; S = orbit.pack(q['fr'], q['p'][None], np.zeros(1)); print('bary', S['bary'][0].tolist(), 'jd', S['jd'][0])
# ground only
m0 = j.J('p4', [], G); m0.D = m0.D[m0.nt:]; m0.nt = 0; z = m0.fit(q['p']); print('ground only chi2 %.2f' % z['chi'], {a: round(v, 4) for a, v in z['el'].items()})
S = orbit.pack(z['fr'], z['p'][None], np.zeros(1)); O = orbit.Orbits(S['bary'], S['jd'], 2458590, 2459400)
for nm, (ts, us, ob) in (('S11', j.T('s0011_1_3', 220.1, 11)), ('S39', t2)):
    k = []
    for a, v in zip(ts, us): x = known.unit2sky(O.seen(a + 2457000, ob(a))[0]); y = known.unit2sky(v[:, None]); k.append(((y[0][0] - x[0][0]) * np.cos(np.radians(y[1][0])) * 3600, (y[1][0] - x[1][0]) * 3600))
    print(nm, 'TESS path minus ground-only orbit', np.round(k, 1).tolist())
