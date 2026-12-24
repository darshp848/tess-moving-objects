"""Session G: rule d2 of s0028_1_3_rules_G.txt on the detections of s28_scan.py.
s28_pairs.py KEY : pairs of star-like sources in two exposures >= 20 minutes apart whose shift equals the shift the orbit cloud predicts at that place (within TOL arcsec in E and N),
neither source having a partner within 0.7 arcsec in the other exposure. Null: predicted shift reversed, turned +90 and -90 degrees. Then S/N at both places on other nights."""
import sys, pickle, itertools, numpy as np, p2_lib as L
L.W = '/root/work/g_b28/'; L.pix.D = L.W + 'img/'
k = sys.argv[1]; TOL = 1.0; S, im = pickle.load(open(L.W + k + '.pkl', 'rb')); Dd = pickle.load(open(L.W + k + '_det.pkl', 'rb')); det = Dd['det']
T = {i[:17]: (m, np.array(p[0]), np.array(p[1])) for i, m, b, p in im}; ex = sorted({d['exp'] for d in det}, key=lambda e: T[e][0]); print(k, 'exposures with detections:', [(e, sum(d['exp'] == e for d in det)) for e in ex])
def frame(e):
    m, ra, de = T[e]; a0, d0 = np.median(ra), np.median(de); cd = np.cos(np.radians(d0)); X = np.array([(ra - a0) * cd, de - d0]) * 3600; C = np.cov(X) + 4 * np.eye(2); w, v = np.linalg.eigh(C); return dict(a0=a0, d0=d0, cd=cd, iv=np.linalg.inv(C), ax=v[:, 1], u=X.T @ v[:, 1], X=X)
F = {e: frame(e) for e in ex}
for d in det:
    f = F[d['exp']]; x = np.array([(d['ra'] - f['a0']) * f['cd'], d['dec'] - f['d0']]) * 3600; d['chi'] = float(x @ f['iv'] @ x); d['u'] = float(x @ f['ax'])
by = {e: [d for d in det if d['exp'] == e] for e in ex}
def near(d, e, rad=.7):
    cd = np.cos(np.radians(d['dec'])); return any(np.hypot((q['ra'] - d['ra']) * cd, q['dec'] - d['dec']) * 3600 < rad for q in by[e])
for d in det: d['fixed'] = any(near(d, e) for e in ex if e != d['exp'])
print('  detections %d, of them with a partner at the same place in another exposure (fixed) %d, inside chi2 < 5.99 and not fixed: %d' % (len(det), sum(d['fixed'] for d in det), sum((not d['fixed']) and d['chi'] < 5.99 for d in det)))
def model(i, j):
    mi, ri, di = T[i]; mj, rj, dj = T[j]; f = F[i]; dE = (rj - ri) * f['cd'] * 3600; dN = (dj - di) * 3600; A = np.c_[np.ones(len(f['u'])), f['u']]; cE = np.linalg.lstsq(A, dE, rcond=None)[0]; cN = np.linalg.lstsq(A, dN, rcond=None)[0]
    return cE, cN, float((dE - A @ cE).std()), float((dN - A @ cN).std())
def search(rot):
    out = []
    for i, j in itertools.combinations(ex, 2):
        if (T[j][0] - T[i][0]) * 1440 < 20: continue
        cE, cN, sE, sN = model(i, j)
        for a in by[i]:
            if a['fixed'] or a['chi'] > 5.99: continue
            p = np.array([cE[0] + cE[1] * a['u'], cN[0] + cN[1] * a['u']]); p = rot @ p; cd = np.cos(np.radians(a['dec']))
            for b in by[j]:
                if b['fixed'] or b['chi'] > 5.99: continue
                s = np.array([(b['ra'] - a['ra']) * cd, b['dec'] - a['dec']]) * 3600
                if abs(s[0] - p[0]) < TOL and abs(s[1] - p[1]) < TOL: out.append((i, j, a, b, s, p, (sE, sN)))
    return out
R0 = np.eye(2); NULL = {'reversed': -np.eye(2), '+90': np.array([[0, -1.], [1, 0]]), '-90': np.array([[0, 1.], [-1, 0]])}
for i, j in itertools.combinations(ex, 2):
    cE, cN, sE, sN = model(i, j); print('  %s -> %s (%.0f min): predicted shift at the centre E %.2f N %.2f arcsec, change along the ellipse %.2f, %.2f per 1000 arcsec, scatter %.2f %.2f' % (i[11:], j[11:], (T[j][0] - T[i][0]) * 1440, cE[0], cN[0], cE[1] * 1000, cN[1] * 1000, sE, sN))
P = search(R0); print('  PAIRS that pass the shift test: %d ; null directions:' % len(P), {n: len(search(r)) for n, r in NULL.items()})
for i, j, a, b, s, p, sc in P:
    print('   %s %s -> %s %s  RA %.6f Dec %.6f -> %.6f %.6f  shift E %.2f N %.2f (predicted %.2f %.2f)  S/N %.1f %.1f  mag %.2f %.2f  chi2 %.1f %.1f  u %.0f' % (i[11:], a['ccd'][-3:], j[11:], b['ccd'][-3:], a['ra'], a['dec'], b['ra'], b['dec'], s[0], s[1], p[0], p[1], a['sn'], b['sn'], a['mag'], b['mag'], a['chi'], b['chi'], a['u']), flush=True)
    for q in (a, b):
        try: l = L.lst(q['ra'], q['dec'])
        except Exception as x: print('      list failed'); continue
        o = []
        for ii, (lay, c, bb) in sorted(l.items()):
            if ii[4:10] == q['exp'][4:10]: continue
            try: I = L.Img(lay, c, q['ra'], q['dec'], 60)
            except Exception: continue
            if I.ok:
                z = I.at(q['ra'], q['dec'])
                if z and z[1] == 0: o.append((ii[4:10] + bb, round(z[0], 1)))
        print('      other nights at %.6f %.6f: %d images, highest S/N %.1f' % (q['ra'], q['dec'], len(o), max([x[1] for x in o], default=float('nan'))), o[:14])
pickle.dump(P, open(L.W + k + '_pairs.pkl', 'wb'))
