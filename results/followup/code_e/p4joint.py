import json, pickle, numpy as np, joint as j, cloud as c, nbody
S = c.load('p4', n=6000)[0]; t2 = j.T('s0039_1_4', 1292.0, 39); g = json.load(open('/root/work/fu13/p4obs.json'))
m = j.J('p4', [t2]); f, a = m.best(S); j.show(f, m, 'two TESS tracks %s' % a); pickle.dump({k: f[k] for k in ('p', 'C', 'chi', 'el')}, open('/root/work/fu13/p4two.pkl', 'wb'))
(ra, de), = nbody.where(f, [g[0][0]], 400)[0]; cd = np.cos(np.radians(de[0])); X = np.array([(ra - ra[0]) * cd, de - de[0]]) * 3600; V = np.cov(X) + .04 * np.eye(2); d = np.array([(g[0][1] - ra[0]) * cd, g[0][2] - de[0]]) * 3600; print('June 10 place from the two sectors %.5f %.5f, errors %.1f %.1f, DECam source minus place E %.1f N %.1f, chi2 %.1f' % (ra[0], de[0], *np.sqrt(np.diag(V)), *d, d @ np.linalg.solve(V, d)))
m = j.J('p4', [t2], g); f2, a = m.best(S); j.show(f2, m, 'with DECam %s' % a); pickle.dump({k: f2[k] for k in ('p', 'C', 'chi', 'el')}, open('/root/work/fu13/p4three.pkl', 'wb'))
