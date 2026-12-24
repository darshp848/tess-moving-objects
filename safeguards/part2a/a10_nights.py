"""A10, single nights of 22 and 23 October 2019 (rule of 18:42 UTC in ../RULES.md). a10_nights.py fit | test
fit: worker B's arc.main, unchanged, from the published start values, on the saved image lists with both nights taken out.
test: 3,000 orbits of that chain summed over each night alone; 300 sets moved as a block; one common orbit.
The published start values hold the offset (2, -2 arcsec, error 4) found in the ZTF sum of 198 images, which included both nights.
With the word 'tess' at the end: the same with offset 0 and error 12 arcsec, as information only."""
import net, sys, os, json, pickle, numpy as np
sys.path.insert(0, net.W + 'svb'); import ztf_stack as Z; Z.get = net.get
import archives as A; A.UA.clear(); A.UA.update(net.UA)
import arc, nights
V = 'tess' in sys.argv[2:]; OLD, W = net.W + 'a10/', net.W + ('a10nt/' if V else 'a10n/'); OUT = {58778: '2019-10-22', 58779: '2019-10-23'}; os.makedirs(W, exist_ok=True)
load = lambda f: pickle.load(open(f, 'rb')); L = {n: load(OLD + n) for n in ('list_0_13.pkl', 'list_13_25.pkl', 'list_25_45.pkl')}; hold = [r for v in L.values() for r in v if int(nights.night(r['mjd'])) in OUT]
if sys.argv[1] == 'fit':
    for n, v in L.items(): k = [r for r in v if int(nights.night(r['mjd'])) not in OUT]; pickle.dump(k, open(W + n, 'wb')); print(n, len(v), 'kept', len(k), flush=True)
    o = json.load(open(OLD + 'start.json'))
    if V: o.update(p0=[0., 0.], epos=12.)          # information only: the TESS place with its 12 arcsec error, no ZTF offset
    json.dump(o, open(W + 'start.json', 'w')); sys.argv = ['arc.py', W + 'start.json', W[:-1], '13', '25', '45']; arc.main(); sys.exit()
P = arc.Path(json.load(open(W + 'start.json'))); C = load(W + 'chain_45.pkl'); ch = C['chain']; q = ch[np.random.default_rng(2).choice(len(ch), 3000)]; res = json.load(open(W + 'arc.json'))['windows']; EX = 130
out = dict(rule='safeguards/RULES.md, 18:42 UTC, 24 December 2026', held_out=list(OUT.values()), fit=[{k: w.get(k) for k in ('window', 'images', 'z_all', 'rmag', 'elements', 'new_only_best', 'null_max')} for w in res], nights={}); fit_ok = res[-1]['z_all'] >= 5; Zs = []; wide = 0
for n, d in OUT.items():
    I = arc.Images([r for r in hold if int(nights.night(r['mjd'])) == n], P, ch, extra=EX); x, y = I.xy(P, q); x, y = x.T, y.T; cx, cy = np.median(x, 1)[:, None], np.median(y, 1)[:, None]; h = np.hypot(x - cx, y - cy); r95, rmax = float(np.median(np.percentile(h, 95, 1))), float(np.median(h.max(1)))
    lo = rmax + 15; hi = I.H - 3 - float(np.abs(np.r_[x, y]).max()); g = np.random.default_rng(3); rr, ph = np.sqrt(g.uniform(lo**2, max(hi, lo + 1)**2, 300)), g.uniform(0, 2 * np.pi, 300); s = nights.Sum(I.psi, I.phi, x, y, I.t, ctl=np.c_[rr * np.cos(ph), rr * np.sin(ph)])
    a, b = s.read(x, y); a, b = a.sum(0), b.sum(0); z = s.z(a, b); k = int(z.argmax()); D = s.displaced(); Zs.append(z); wide = max(wide, 2 * r95)
    out['nights'][d] = dict(images_listed=len(I.t) + I.lost, images_used=len(I.t), sn_highest=round(float(z.max()), 2), sn_median_over_orbits=round(float(np.median(z)), 2), r_mag=round(float(25 - 2.5 * np.log10(a[k] / b[k])), 2), region95_radius_arcsec=round(r95, 2), region_max_radius_arcsec=round(rmax, 2), displaced=len(D), displaced_distance_arcsec=[round(lo, 1), round(hi, 1)], displaced_max=round(float(D.max()), 2), displaced_median=round(float(np.median(D)), 2), passes=bool(z.max() >= 5 and z.max() > D.max())); print(d, json.dumps(out['nights'][d]), flush=True)
m = np.minimum(*Zs); k = int(m.argmax()); out['common_orbit'] = dict(sn=[round(float(v[k]), 2) for v in Zs], passes=bool(m[k] >= 5), orbits_with_both_over_5=int((m >= 5).sum()), of=len(m)); out['region_width_arcsec'] = round(wide, 1)
out['result'] = 'no decision' if wide > 60 or not fit_ok else 'PASS' if out['common_orbit']['passes'] and all(v['passes'] for v in out['nights'].values()) else 'FAIL'
print(json.dumps(out['common_orbit']), out['result']); nights.save('a10_nights_tess_start.json' if V else 'a10_nights.json', out)
