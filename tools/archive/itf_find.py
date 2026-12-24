"""Positions of the MPC isolated tracklet file near an orbit. python itf_find.py ORBIT.json RADIUS_ARCSEC [shift days ...]   exact place per station; radius added to 3 sigma of the orbit"""
import sys, json, numpy as np, eph, fit, ls1
B = ls1.SP + '/itf/'; Z = np.load(B + 'itf.npz'); o = json.load(open(sys.argv[1])); rad = float(sys.argv[2]); sh = [0.] + [float(x) for x in sys.argv[3:]]; txt = np.memmap(B + 'itf.txt', np.uint8, 'r').reshape(-1, 81)
for l in open(B + 'obscodes.html', encoding='latin1'):
    try: eph.SITES.setdefault(l[:3], (float(l[4:13]), float(l[13:21]), float(l[21:30])))
    except ValueError: pass
jd, ra, de = Z['jd'], Z['ra'], Z['dec']; k = (jd > 2440000) & (jd < 2461500); idx = np.where(k)[0]; T = np.arange(np.floor(jd[k].min()) - 1, 2461502., 1.); q = fit.draw(np.array(o['state']), np.array(o['cov']), 60); F = eph.integrate(q, o['epoch'], T[0] - 40, T[-1] + 40); R0, D0 = eph.sky(F, T, 'geo'); R1 = np.unwrap(R0[0], period=360); N = 0
for s in sh:
    t = jd[k] + s; r = np.interp(t, T, R1) % 360; d = np.interp(t, T, D0[0]); c = np.cos(np.radians(d)); far = np.hypot((ra[k] - r + 180) % 360 - 180, 0) * c; m = idx[(abs(de[k] - d) < .06) & (far < .06)]; hits = []
    for i in m:
        L = txt[i].tobytes().decode('latin1'); st = L[77:80]
        try: a, b = eph.sky(F, [jd[i] + s], st if st in eph.SITES else 'geo')
        except Exception: a, b = eph.sky(F, [jd[i] + s], 'geo')
        a0, b0, C = eph.cov(a[:, 0], b[:, 0]); C = np.array(C); e = np.array([(ra[i] - a[0, 0]) * np.cos(np.radians(b0)), de[i] - b[0, 0]]) * 3600; x = float(e @ np.linalg.inv(C + np.eye(2) * (rad / 3) ** 2) @ e)
        if x < 9: hits.append((jd[i], e, x, L.rstrip()))
    N += (s != 0) * len(hits)
    if s == 0:
        print('coarse', len(m), 'match', len(hits)); [print(f'{j:.5f} E {e[0]:+.2f} N {e[1]:+.2f} chi2 {x:.1f} | {l}') for j, e, x, l in sorted(hits, key=lambda h: h[0])]; json.dump([[j, e.tolist(), x, l] for j, e, x, l in hits], open(ls1.SP + '/itf_' + o.get('name', sys.argv[1].split('/')[-1][:3]) + '.json', 'w'))
    else: print('shift', s, 'coarse', len(m), 'match', len(hits))
