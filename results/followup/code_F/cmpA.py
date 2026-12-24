"""Session F: places measured by session A (archive-hunt, results/archive/s17_positions.json) against the orbit fitted to ZTF stacks alone.
  cmpA.py START.json CHAIN.pkl POSITIONS.json OUT.json     No pixel is opened here; nothing is fitted to A's positions."""
import sys, json, math, os, pickle, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '../../../tools/b'))
import archives as A, arc, fz
A.SITES.update({'X05': (-30.2446, -70.7494, 2663.), 'W84': (-30.1691, -70.8065, 2207.), '645': (32.7797, -105.8198, 2788.), 'F51': (20.7071, -156.2559, 3052.)})
o = json.load(open(sys.argv[1])); P = fz.Path(o); d = pickle.load(open(sys.argv[2], 'rb')); ch, zc = d['chain'], d['z']; P.set_ref(ch[int(zc.argmax())], 55000, 61440)
rng = np.random.default_rng(5); q = np.r_[ch[[int(zc.argmax())]], ch[rng.choice(len(ch), min(800, len(ch)), replace=False)]]; out = []
for r in json.load(open(sys.argv[3])):
    t = np.array([r['jd_mid'] - 2400000.5]); ob = A.earth(t)[0].reshape(-1, 3) + A.topo(r['site'], tuple(t)); U = P.sky(q, t, ob)[:, 0]; ra = np.degrees(np.arctan2(U[:, 1], U[:, 0])) % 360; de = np.degrees(np.arcsin(U[:, 2])); c = math.cos(math.radians(r['dec']))
    E, N = ((ra - r['ra'] + 180) % 360 - 180) * c * 3600, (de - r['dec']) * 3600; C = np.cov(np.c_[E[1:], N[1:]].T); w, v = np.linalg.eigh(C)
    out.append(dict(image=r['image'], mjd=float(t[0]), years_from_fit_epoch=float((t[0] - P.t0) / 365.25), best_minus_measured=[float(E[0]), float(N[0])], median_minus_measured=[float(np.median(E)), float(np.median(N))], cloud_sigma_major_minor=[float(w[1] ** .5), float(w[0] ** .5)]))
    print('%-34s %9.3f  %+6.2f yr   orbit minus measured: E %+8.2f N %+8.2f arcsec   cloud sigma %.2f x %.2f' % (r['image'][:34], t[0], out[-1]['years_from_fit_epoch'], E[0], N[0], w[1] ** .5, w[0] ** .5))
json.dump(out, open(sys.argv[4], 'w'), indent=1)
