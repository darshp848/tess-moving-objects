"""Session G: rule d1 of s0028_1_3_rules_G.txt. Star-like sources of 2020-11-07 inside the 95% region that have no source within 1 arcsec on the reference nights, then S/N at each place in every other-night viewer image.
The second exposure of the night (021339) is not in the viewer, so the "same place in both exposures" part of the rule cannot be applied; said in the result."""
import pickle, glob, numpy as np, p2_lib as L
L.W = '/root/work/g_b28/'; L.pix.D = L.W + 'img/'
D = pickle.load(open(L.W + 'd1_det_201107.pkl', 'rb'))['det']; ref = [q for f in glob.glob(L.W + 'd1_det_*.pkl') if '201107' not in f for q in pickle.load(open(f, 'rb'))['det']]
print('2020-11-07 star-like detections (chi2 < 9):', len(D), '; inside chi2 < 5.99:', sum(d['chi'] < 5.99 for d in D), '; reference detections:', len(ref), sorted({q['exp'][4:10] for q in ref}))
ra = np.array([q['ra'] for q in ref]); de = np.array([q['dec'] for q in ref]); C = []
for d in D:
    if d['chi'] > 5.99: continue
    s = np.hypot((ra - d['ra']) * np.cos(np.radians(d['dec'])), de - d['dec']) * 3600
    if s.min() > 1.0: C.append(d)
print('no reference source within 1 arcsec:', len(C)); out = []
for d in sorted(C, key=lambda d: -d['sn']):
    try: l = L.lst(d['ra'], d['dec'])
    except Exception: print('  list failed'); continue
    o = []
    for ii, (lay, c, bb) in sorted(l.items()):
        if ii[4:10] == '201107': continue
        try: I = L.Img(lay, c, d['ra'], d['dec'], 60)
        except Exception: continue
        if I.ok:
            z = I.at(d['ra'], d['dec'])
            if z and z[1] == 0: o.append((ii[4:10] + bb, round(z[0], 1)))
    mx = max([x[1] for x in o], default=float('nan')); d['other_n'] = len(o); d['other_max'] = mx; out.append(d)
    print('  RA %.6f Dec %.6f S/N %.1f (fit %.1f) width %.2f chi2 %.1f | other nights %d, highest %.1f %s' % (d['ra'], d['dec'], d['sn'], d['fsn'], d['wr'], d['chi'], len(o), mx, 'PASS-CANDIDATE' if len(o) >= 2 and mx < 3.5 else ''), flush=True)
pickle.dump(out, open(L.W + 'd1_cand.pkl', 'wb')); print('single-night star-like sources absent on other nights:', sum(1 for d in out if d['other_n'] >= 2 and d['other_max'] < 3.5))
