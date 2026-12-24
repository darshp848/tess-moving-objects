"""Session F: tries to break the p1 result. Leave a DECam night out of the fit and predict it; split the ZTF images."""
import json, pickle, numpy as np, cloud as c, t8, fit as F, fit_p1
W = t8.W; C = json.load(open(W + 'centroids_p1.json'))
G15 = (57089.12623, 110.816164, 7.642028, 0.25, '2015'); G19 = (58801.32385, 118.422123, 4.105569, 0.25, '2019-11'); G20 = (C['200203 g'][0], C['200203 g'][1], C['200203 g'][2], 0.25, '2020-02'); out = {}
for lab, use, left in (('leave_2019-11-14_out', [G15, G20], G19), ('leave_2015-03-08_out', [G19, G20], G15)):
    f, r = fit_p1.run('p1', use, 'L', start_branch='F N- R-'); p = fit_p1.predict(f, [('x', left[0])])[0]; cd = np.cos(np.radians(left[2])); v = np.array([(left[1] - p['ra']) * cd * 3600, (left[2] - p['dec']) * 3600]); out[lab] = dict(dE=round(float(v[0]), 2), dN=round(float(v[1]), 2), sigma=[round(x, 2) for x in p['axes']], chi2=round(float(v @ np.linalg.inv(np.array(p['cov'])) @ v), 2)); print(lab, out[lab])
H = 65
for tgt in ('p1', 'p1c'):
    D = dict(np.load(W + f'ztf_{tgt}_cut.npz', allow_pickle=True)); K = sorted(k[2:] for k in D if k.startswith('m_'))
    for lab, ks in (('odd', K[1::2]), ('even', K[0::2]), ('zg', [k for k in K if '_zg_' in k]), ('zr', [k for k in K if '_zr_' in k]), ('zi', [k for k in K if '_zi_' in k])):
        if not ks: continue
        A = sum(D[k][0].astype('f8') for k in ks); B = sum(D[k][1].astype('f8') for k in ks); sn = A / np.sqrt(np.maximum(B, 1e-9)); s = float(sn[H - 1:H + 2, H - 1:H + 2].max()); pos = sum(1 for k in ks if D[k][0][H, H] > 0) / len(ks)
        out[f'{tgt}_{lab}'] = dict(images=len(ks), sn=round(s, 1), share_positive=round(pos, 2)); print(tgt, lab, len(ks), 'S/N on the F2 path %.1f' % s, 'share of images positive %.2f' % pos)
json.dump(out, open(W + 'break_p1.json', 'w'))
