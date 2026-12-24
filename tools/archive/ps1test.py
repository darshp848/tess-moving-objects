"""Test of the PS1 single-exposure detections at the predicted places. python ps1test.py ORBIT.json DET.json OUT.json SITE"""
import sys, json, numpy as np, eph, fit, collections
o = json.load(open(sys.argv[1])); D = json.load(open(sys.argv[2])); FN = {'1': 'g', '2': 'r', '3': 'i', '4': 'z', '5': 'y'}; rng = np.random.default_rng(5); q = fit.draw(np.array(o['state']), np.array(o['cov']), 200); J = [a + 2400000.5 for n in D for a, _ in n['exposures']]; F = eph.integrate(q, o['epoch'], min(J) - 2, max(J) + 2); out = []; tot = np.zeros(300); nx = 0
for n in D:
    A = np.array([[float(x[k]) if x[k] not in ('', None) else np.nan for k in ('obsTime', 'ra', 'dec', 'psfFlux', 'psfFluxErr', 'raErr', 'decErr', 'filterID', 'psfQfPerfect', 'detectID')] for x in n['det']]) if n['det'] else np.zeros((0, 10)); c = np.cos(np.radians(n['dec'])); mine = np.floor(A[:, 0]) == n['night']; T = A[mine]; O = A[~mine]
    for t, f in n['exposures']:
        r, d = eph.sky(F, [t + 2400000.5], 'F51'); r0, d0, C = eph.cov(r[:, 0], d[:, 0]); r0, d0 = float(r[0, 0]), float(d[0, 0]); iv = np.linalg.inv(np.array(C) + np.eye(2) * .09); K = T[abs(T[:, 0] - t) < 60 / 86400]; nx += 1
        if not len(K): out.append(dict(mjd=t, filt=f, n=0)); continue
        dt = (K[:, 0] - t)[:, None]; r2, d2 = eph.sky(F, [np.median(K[:, 0]) + 2400000.5], 'F51'); r0, d0 = float(r2[0, 0]), float(d2[0, 0]); XY = np.c_[(K[:, 1] - r0) * c, K[:, 2] - d0] * 3600; sn = K[:, 3] / K[:, 4]; oth = np.c_[(O[:, 1] - r0) * c, O[:, 2] - d0] * 3600
        def ok(s):
            z = XY - s; h = np.where((((z @ iv) * z).sum(1) < 5.99) & (sn >= 5))[0]; return [k for k in h if not len(oth) or np.hypot(*(oth - XY[k]).T).min() > 1.]
        h = ok(np.zeros(2)); a, u = rng.uniform(10, 50, 300), rng.uniform(0, 2 * np.pi, 300); tot += [len(ok(np.array([x * np.cos(y), x * np.sin(y)]))) > 0 for x, y in zip(a, u)]; near = np.argsort(np.hypot(*XY.T))[:1]; k = h[0] if h else near[0]
        g = dict(mjd=float(np.median(K[:, 0])), filt=f, n=len(K), hit=bool(h), E=float(XY[k, 0]), N=float(XY[k, 1]), sn=float(sn[k]), mag=float(8.9 - 2.5 * np.log10(max(K[k, 3], 1e-9))), depth=float(8.9 - 2.5 * np.log10(5 * np.median(K[:, 4]))), ra=float(K[k, 1]), dec=float(K[k, 2]), raErr=float(K[k, 5]), decErr=float(K[k, 6]), qf=float(K[k, 8]), detectID=str(int(K[k, 9])), place=[r0, d0]); out.append(g)
        if h or np.hypot(g['E'], g['N']) < 2: print(f"{g['mjd']:.5f} {f} {'PASS' if h else 'near'} E {g['E']:+.2f} N {g['N']:+.2f} S/N {g['sn']:.1f} mag {g['mag']:.2f} depth {g['depth']:.2f} qf {g['qf']:.2f} n {len(K)}")
json.dump(out, open(sys.argv[3], 'w'), indent=0); H = [x for x in out if x.get('hit')]; print('exposures', nx, 'with detections in the box', sum(x['n'] > 0 for x in out), 'pass', len(H), 'nights', len({int(x['mjd']) for x in H}), '; shifted places: mean passes per 85 exposures %.2f, largest %d' % (tot.mean(), tot.max()))
