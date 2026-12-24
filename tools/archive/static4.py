"""Control for the one-night stacks in a crowded field: shifted places whose peak is not within 1.5" of a source of the deep Pan-STARRS stack catalogue, and the same veto at the real place. The stars are placed for the time of every image, because they move through a stack that follows the object.
python static4.py s17|p4 DIR ORBIT.json OUT.json night ..."""
import sys, json, io, numpy as np, night, ls1, ps1nights_lib as L
nm, d, orb, out = sys.argv[1:5]; L.setup(nm, orb); O = []
for n in sys.argv[5:]:
    I = L.load(d, int(n)); o, st, k = night.run(n, I, .25, verbose=0); c, s = night.noise(st); a, q, _, dm = night.place(o['jd_mid'], 'F51'); C = np.mean([i['C'] for i in k], 0); g = np.cos(np.radians(q))
    t = ls1.get('https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/stack.csv', dict(ra=f'{a:.6f}', dec=f'{q:.6f}', radius=.024, pagesize=50000, columns='[raStack,decStack,gPSFMag,rPSFMag,iPSFMag,zPSFMag]')).text; A = np.genfromtxt(io.StringIO(t), delimiter=',', skip_header=1); V = [night.off(*night.place(i['jd'], 'F51')[:2], A[:, 0], A[:, 1]) for i in k]; E = np.concatenate([v[0] for v in V]); N = np.concatenate([v[1] for v in V]); A = np.concatenate([A] * len(k)); mag = np.nanmin(np.where(A[:, 2:6] > 0, A[:, 2:6], 99), 1); rr = np.where(mag < 15, 12, np.where(mag < 17, 6, np.where(mag < 20, 3, 1.5)))
    rng = np.random.default_rng(7); T = []; tot = 0
    while len(T) < 600 and tot < 20000:
        tot += 1; e, m = rng.uniform(-56, 56, 2)
        if np.hypot(e, m) < 9 or np.hypot(e, m) > 58: continue
        z = night.peak(st, C, e, m, c, s)
        if z is None: continue
        if (np.hypot(E - z['E'], N - z['N']) < rr).any() or (np.hypot(E - e, N - m) < rr).any(): continue
        T.append((z['sn'], night.width(st, z['E'], z['N'], o['fwhm'] / 2.355 / st['g'])[0]))
    T = np.array(T); w = abs(T[:, 1] - 1) < .4; r = dict(night=n, sn=o['sn'], veto_at_place=bool((np.hypot(E - o['dE'], N - o['dN']) < rr).any()), nearest_fixed=float(np.hypot(E - o['dE'], N - o['dN']).min()), controls=len(T), controls_pass=int(((T[:, 0] >= 5) & w).sum()), controls_as_high=int((T[:, 0] >= o['sn']).sum()), control_max=float(T[:, 0].max()), control_median=float(np.median(T[:, 0]))); O.append(r); print(r, flush=True)
json.dump(O, open(out, 'w'), indent=0)
