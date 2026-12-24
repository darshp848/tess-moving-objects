"""DECam 2018 nights of the S17 object with an orbit that used no DECam image. Rule: RULES.txt"""
import json, numpy as np, eph, fit, places, hunt
R = '../../results/archive/'; P = [p for p in json.load(open(R + 's17_positions.json')) if p.get('use', True)]; o = json.load(open(R + 's17_orbit8.json')); ob = [dict(jd=p['jd_mid'], ra=p['ra'], dec=p['dec'], se=float(np.hypot(p['sig'][0], .02)), sn=float(np.hypot(p['sig'][1], .02)), site=p['site'], tag=p['image']) for p in P if not p['image'].startswith('c4d')]
z = json.load(open(R + 's17_orbit0.json')); s0 = np.array(o['state']); W = (s0, np.linalg.inv(np.array(z['cov']) * 1e8)); S, C, c2, r = fit.fit(s0, o['epoch'], ob, prior=W); print('orbit without DECam: chi2 %.1f for %d numbers' % (c2, 2 * len(ob))); orb = dict(state=S.tolist(), cov=C.tolist(), epoch=o['epoch'], chi2=float(c2), n=2 * len(ob), source='SDSS, Pan-STARRS and ZTF nights, no DECam'); json.dump(orb, open(R + 's17_orbit_nodecam.json', 'w'), indent=0)
D = [p for p in P if p['image'].startswith('c4d')]; Q = places.places(orb, [(p['jd_mid'], 'W84') for p in D]); out = []
for p, q in zip(D, Q):
    e, n = (p['ra'] - q['ra']) * np.cos(np.radians(p['dec'])) * 3600, (p['dec'] - q['dec']) * 3600; sg = np.sqrt(np.diag(q['cov'])); print(p['image'], 'measured minus predicted E %+.2f N %+.2f, predicted error %.2f %.2f' % (e, n, *sg)); rec = dict(image=p['image'], dE=float(e), dN=float(n), pred_err=sg.tolist())
    if p['key'].startswith('decam'):
        h = hunt.hunt(p['image'], q, half=int(110 / hunt.P), nshift=0); ok = lambda v: .6 <= v['w'] <= 1.4; T = [v for v in h['trans'] if ok(v)]; iv = np.linalg.inv(np.array(q['cov']) + np.eye(2) * .09); rng = np.random.default_rng(5); c = 0; xy = np.array([[v['E'], v['N']] for v in T])
        far = [v for v in xy if v @ iv @ v > 5.99]; m = 0
        while m < 1000:
            s = rng.uniform(-100, 100, 2)
            if np.hypot(*s) < 5: continue
            m += 1; d = xy - s; c += bool((np.einsum('ij,jk,ik->i', d, iv, d) < 5.99).any())
        hit = [v for v in T if np.array([v['E'], v['N']]) @ iv @ np.array([v['E'], v['N']]) < 5.99]; rec.update(hits=[{k: v[k] for k in ('sn', 'E', 'N', 'mag', 'w', 'others', 'n')} for v in hit], shifted_pass=c, shifted=1000, transients_in_field=len(far)); print('   in the ellipse:', rec['hits'], '; shifted places that pass', c, 'of 1000; other one-night sources in 200" x 200":', len(far))
    out.append(rec)
json.dump(out, open(R + 's17_decam_small.json', 'w'), indent=0, default=float)
