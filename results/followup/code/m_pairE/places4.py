"""places4.py: where the four-sector orbit clouds put the object in four exposures, the share of each cloud inside the regions already searched, and the chance that both wide looks missed it. No pixels."""
import sys, json, numpy as np; sys.path[:0] = ['/home/user/pairE_data/linker/tools/c', '.']
import orb, ephem
D = '/home/user/pairE_data/'; N = json.load(open(D + 'regions3.json')); W = json.load(open(D + 'regions13.json')); T = json.load(open(D + 'tracks4.json'))['tracks']; F = {k: json.load(open(f'{D}res6_{k}.json'))[k]['injected'] for k in ('c4d_170604_102648', 'c4d_211119_004953')}; out = {}
L = [('c4d_170604_102648', W, 'wide'), ('c4d_211119_004953', W, 'wide'), ('c4d_170604_102648', N, 'narrow'), ('c4d_211119_004953', N, 'narrow'), ('c4d_170703_095434', N, 'narrow'), ('c4d_191107_012713', N, 'narrow'), ('c4d_191107_015141', N, 'narrow')]
for name, f in (('three sectors, 13" (as searched)', 'cloud13'), ('four sectors, 5"', 'cloud4'), ('four sectors, 13"', 'cloud4_13')):
    Z = np.load(D + f + '.npz'); X, V = Z['X'], Z['V']; el = orb.elements(X, V); print('==', name, len(X), 'orbits', {k: np.round(np.percentile(el[k], [2.5, 50, 97.5]), 4).tolist() for k in ('r', 'q', 'e', 'i', 'node')}, 'unbound %.2f' % (el['ratio'] > 1).mean(), 'lowest chi2 %.1f' % Z['chi2'].min()); ins = {}; out[name] = dict(elements={k: np.percentile(el[k], [2.5, 50, 97.5]).tolist() for k in ('r', 'q', 'e', 'i', 'node')}, places={})
    for t in T:
        tt = np.array(t['t'])[[30]]; r, d, _ = orb.seen(X[::10], V[::10], tt, ephem.tess(tt)); s = np.array(t['sky'])[30]; print('   minus TESS path at BTJD %.1f: E %.1f +- %.1f N %.1f +- %.1f' % (tt[0] - 2457000, *[g((x)) for x in ((r[:, 0] - s[0]) * np.cos(np.radians(s[1])) * 3600, (d[:, 0] - s[1]) * 3600) for g in (np.mean, np.std)]))
    for k, G, nm in L:
        r = G[k]; tt, O = orb.ctio(np.array([r['mjd'] + r['exptime'] / 172800.]) + 2400000.5); a, d, _ = orb.seen(X, V, tt, O); x, y, _, c = orb.ell(a[:, 0], d[:, 0]); w, U = np.linalg.eigh(c); cd = np.cos(np.radians(r['dec'])); e = (a[:, 0] - r['ra']) * cd * 3600; n = (d[:, 0] - r['dec']) * 3600; iv = np.linalg.inv(np.array(r['cov']) + np.eye(2)); q = iv[0, 0] * e**2 + 2 * iv[0, 1] * e * n + iv[1, 1] * n**2; ins[k, nm] = q < 5.99; de, dn = (x - r['ra']) * cd * 3600, (y - r['dec']) * 3600
        rec = dict(ra=float(x), dec=float(y), sigma=np.sqrt(w).tolist(), pa=float(np.degrees(np.arctan2(U[0, 1], U[1, 1])) % 180), offset_e=float(de), offset_n=float(dn), chi2_of_centre=float(iv[0, 0] * de**2 + 2 * iv[0, 1] * de * dn + iv[1, 1] * dn**2), share_inside=float((q < 5.99).mean())); out[name]['places'][k + ' ' + nm] = rec
        print('   %s %s: RA %.5f Dec %.5f sigma %.1f x %.1f PA %.0f | from the searched centre E %.1f N %.1f = %.1f", chi2 %.2f | inside %.3f' % (k, nm, x, y, *np.sqrt(w), rec['pa'], de, dn, np.hypot(de, dn), rec['chi2_of_centre'], rec['share_inside']))
    for m, vm in (('21.3', '21.6'), ('21.8', '22.1')):
        P = np.ones(len(X))
        for k in F: P *= 1 - ins[k, 'wide'] * F[k][m][0] / F[k][m][1]
        out[name]['missed V ' + vm] = float(P.mean()); print('   V %s: missed in both wide looks %.4f' % (vm, P.mean()), {k[4:10]: F[k][m] for k in F})
    print('   inside both wide regions %.3f' % (ins['c4d_170604_102648', 'wide'] & ins['c4d_211119_004953', 'wide']).mean())
json.dump(out, open(D + 'places4.json', 'w'), indent=1)
