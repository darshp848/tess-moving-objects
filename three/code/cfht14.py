"""A33 in the three CFHT images of 18 July 2014 (three/pred/A33.md, prediction 1). All chips of the cutouts."""
import os, sys, json, numpy as np, warnings; warnings.filterwarnings('ignore')
import imgs, tie, ours, core; from astropy.io import fits; from astropy.wcs import WCS; from astropy.time import Time
S = os.environ['S']; O = json.load(open(S + '/ours0.json'))['A33']; IDS = ('1728522', '1728523', '1728524')
def chips(i):
    out = []
    for x in fits.open(f'{S}/cfht/{i}.fits'):
        if x.data is None or x.data.ndim != 2: continue
        h = x.header; mjd = Time(h['DATE-OBS'] + 'T' + h['UTC-OBS']).mjd + float(h['EXPTIME']) / 172800; d = x.data.astype(np.float32); bad = (d <= 0) | (d > 60000); C = tie.make(f"{i}-{h['EXTNAME']}", d, bad, WCS(h), float(h['EXPTIME']), mjd, float(h['PHOT_C']) - .13 - .1 * (float(h['AIRMASS']) - 1), .186, float(h['GAIN']), 2); print(C.name, d.shape, 'fwhm %.2f' % C.fwhm, 'lim5 %.2f' % (C.zp - 2.5 * np.log10(5 * C.sd / C.flux1 / C.exp)), 'gaia', C.nt, 'scatter', C.s.round(3), 'shift', C.B[0].round(2), 'mid', Time(mjd, format='mjd').isot, flush=True); out.append(C)
    return out
def peaks(C, lo=3.5):
    from scipy.ndimage import maximum_filter
    Z = np.nan_to_num(C.sn, nan=-9); p = np.argwhere((Z == maximum_filter(Z, 5)) & (Z >= lo)); p = p[(p[:, 0] > 12) & (p[:, 0] < Z.shape[0] - 12) & (p[:, 1] > 12) & (p[:, 1] < Z.shape[1] - 12)]; r = np.array([C.sky(x, y) for y, x in p]); return np.c_[r, Z[p[:, 0], p[:, 1]], p[:, 1], p[:, 0]]
if __name__ == '__main__':
    A = {i: chips(i) for i in IDS}; import pickle
    P = {i: [(C, peaks(C)) for C in A[i]] for i in IDS}; T = [A[i][0].mjd for i in IDS]; q = ours.place(O, [t + 2400000.5 for t in T], 'T14'); c = np.cos(np.radians(q[0]['dec'])); mv = [((a['ra'] - q[0]['ra']) * c * 3600, (a['dec'] - q[0]['dec']) * 3600) for a in q]; print('motion', np.round(mv, 2)); pa = np.radians(q[0]['pa']); hl, hw = 6 * q[0]['long'], 6 * q[0]['short']
    G = {i: np.concatenate([np.c_[p, np.full(len(p), k)] for k, (C, p) in enumerate(P[i])]) for i in IDS}; X = {i: np.c_[(g[:, 0] - q[0]['ra']) * c * 3600, (g[:, 1] - q[0]['dec']) * 3600] - np.array(mv[n]) for n, (i, g) in enumerate(G.items())}   # moved back along the object's motion
    from scipy.spatial import cKDTree
    tr = {i: cKDTree(X[i]) for i in IDS}; L = []
    for n, i in enumerate(IDS):                             # start from every image, so that a source lost in one image still counts
        for m, x in enumerate(X[i]):
            hit = [(tr[j].query(x, distance_upper_bound=.4)) for j in IDS]; v = [G[j][h[1], 2] if np.isfinite(h[0]) else 0 for j, h in zip(IDS, hit)]
            if sum(a >= 5 for a in v) >= 2 and v[n] == max(v): L.append((x[0], x[1], *v, *[h[1] if np.isfinite(h[0]) else -1 for h in hit]))
    print('sources S/N 3.5+:', [len(G[i]) for i in IDS], 'chains on the motion', len(L))
    M = []                                                  # rule: not fixed. A star shifted by the motion cannot stay within 0.4 arcsec in images 1 and 2 (1.1 arcsec apart)
    for r in L:
        e, d = r[0] + q[0]['ra'] * 0, r[1]; al = e * np.sin(pa) + d * np.cos(pa); ac = e * np.cos(pa) - d * np.sin(pa); o = []
        for n, i in enumerate(IDS):
            if r[5 + n] < 0: o.append(None); continue
            g = G[i][int(r[5 + n])]; C = P[i][int(g[5])][0]; o.append(tie.measure(C, g[3], g[4], 'r'))
        ok = [z for z in o if z and z['sn'] >= 5]; good = len(ok) >= 2 and all(.55 <= z['width'] <= 1.7 and z['ratio'] <= 1.9 for z in ok) and 22.5 <= np.mean([z['mag'] for z in ok]) <= 24.5
        M.append(dict(along=float(al), across=float(ac), sn=[round(float(v), 1) for v in r[2:5]], good=bool(good), meas=o))
    inr = [m for m in M if abs(m['along']) <= hl and abs(m['across']) <= max(hw, 1.5)]; print('region half size %.0f x %.1f' % (hl, hw)); [print(json.dumps(m)) for m in inr]; g = [m for m in M if m['good']]; print('good chains in the whole cutouts', len(g)); json.dump(M, open(S + '/q/cfht14.json', 'w'))
    al = np.array([m['along'] for m in g]); ac = np.array([m['across'] for m in g]); rng = np.random.default_rng(1); lo, hi = X[IDS[0]].min(0), X[IDS[0]].max(0); hits = n = 0
    while n < 1000:
        w = rng.uniform(lo, hi); r = np.hypot(*w)
        if r < 18: continue
        n += 1; A_, B_ = w[0] * np.sin(pa) + w[1] * np.cos(pa), w[0] * np.cos(pa) - w[1] * np.sin(pa); hits += bool(((abs(al - A_) <= hl) & (abs(ac - B_) <= max(hw, 1.5)) & ~((abs(al) <= hl) & (abs(ac) <= max(hw, 1.5)))).any())
    print('moved regions with a good chain: %d of %d' % (hits, n))
