"""miss.py: share of the wide orbit cloud (cloud13.npz) on which a star-like object would have been missed on every night looked at."""
import json, os, numpy as np, orb
D = '/home/user/pairE_data/'; Z = np.load(D + 'cloud13.npz'); X, V = Z['X'], Z['V']; N = json.load(open(D + 'regions3.json')); W = json.load(open(D + 'regions13.json')); G = [('c4d_211119_004953',), ('c4d_170604_102648',), ('c4d_170703_095434',), ('c4d_191107_012713', 'c4d_191107_015141'), ('c4d_201125_012857',), ('c4d_170808_014010', 'c4d_170808_032311'), ('c4d_170605_052657',), ('c4d_210922_040702',), ('c4d_170415_075803',)]
def load(n):
    f = D + n; return json.load(open(f)) if os.path.exists(f) else {}
for m in ('21.3', '21.8'):
    P = np.ones(len(X)); Pw = P.copy(); print('planted star of i', m)
    for g in G:
        best = np.zeros(len(X)); txt = ''
        for k in g:
            for src, reg in ((load(f'res3_{g[0]}.json'), N), (load(f'res6_{g[0]}.json'), W)):
                if k not in src or src[k].get('limit', 0) < 21 or not src[k]['injected'][m][1]: continue
                r = reg[k]; tt, O = orb.ctio(np.array([r['mjd'] + r['exptime'] / 172800.]) + 2400000.5); a, d, _ = orb.seen(X, V, tt, O); e = (a[:, 0] - r['ra']) * np.cos(np.radians(r['dec'])) * 3600; n = (d[:, 0] - r['dec']) * 3600; iv = np.linalg.inv(np.array(r['cov']) + np.eye(2)); inside = iv[0, 0] * e**2 + 2 * iv[0, 1] * e * n + iv[1, 1] * n**2 < 5.99; s = src[k]['injected'][m]; c = inside * s[0] / s[1]; best = np.maximum(best, c); txt += ' %s: inside %.2f, found %d of %d;' % ('wide' if reg is W else 'narrow', inside.mean(), *s)
                if reg is W: Pw *= 1 - c
        if txt: P *= 1 - best; print('  ', g[0], txt, 'chance to be found %.2f' % best.mean())
    print('   missed on all nights %.4f; missed on the two wide looks alone %.4f' % (P.mean(), Pw.mean()))
