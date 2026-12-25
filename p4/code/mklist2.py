"""Second blind list: one region with the predicted place and two controls per image, as mklist.py. Gaia did not answer, so only Pan-STARRS (over 6 arcsec) was asked. Controls lie toward the middle of the exposure.  mklist2.py PRED.json CENTERS.json OUTLIST KEYNAME FIRSTID"""
import sys, os, json, hashlib, secrets, numpy as np, mklist as m
P = json.load(open(sys.argv[1])); X = json.load(open(sys.argv[2])); g = np.random.default_rng(secrets.randbits(64)); out = []; H = os.path.dirname(os.path.abspath(__file__)); k0 = int(sys.argv[5])
for n, q in P.items():
    ra, de = q['ra'], q['dec']; c = np.cos(np.radians(de)); cat = [m.ps1(ra, de)]; far = lambda z: [float(np.hypot((v[:, 0] - z[0]) * c, v[:, 1] - z[1]).min() * 3600) for v in cat]; print(n, 'nearest catalogue source to the place', [round(v, 1) for v in far((ra, de))]); sp = []; to = X[n].get('toward')
    while len(sp) < 2:
        r, a = np.sqrt(g.uniform(40**2, 120**2)), g.uniform(0, 2 * np.pi); e, d = r * np.cos(a), r * np.sin(a)
        if to and e * (to[0] - ra) * c + d * (to[1] - de) < 0: continue
        z = (ra + e / 3600 / c, de + d / 3600); f = far(z)
        if f[0] > 6 and all(np.hypot((z[0] - y[0]) * c, z[1] - y[1]) * 3600 > 25 for y in sp): sp.append(z)
    for k, z in enumerate([(ra, de)] + sp): r, a = 5 * np.sqrt(g.uniform()), g.uniform(0, 2 * np.pi); out.append((g.uniform(), dict({x: y for x, y in X[n].items() if x != 'toward'}, band=q['band'], ra=round(z[0] + r * np.cos(a) / 3600 / c, 5), dec=round(z[1] + r * np.sin(a) / 3600, 5)), 'P4' if k == 0 else 'control', z))
out.sort(key=lambda x: x[0]); json.dump([dict(id='R%02d' % (k0 + i), **e) for i, (_, e, _, _) in enumerate(out)], open(H + '/../second/' + sys.argv[3], 'w'), indent=1); k = json.dumps(dict(salt=secrets.token_hex(16), key={'R%02d' % (k0 + i): dict(what=w, ra=z[0], dec=z[1]) for i, (_, _, w, z) in enumerate(out)}), indent=1); open(m.S + '/' + sys.argv[4], 'w').write(k); print('SHA-256', hashlib.sha256(k.encode()).hexdigest(), len(out))
