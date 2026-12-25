"""Faint spread-out light around a source seen again. Light in circles over the star-shape flux, all images together, compared with stars of the same chips and with empty places.
coma.py A33 ; rule: spread-out light is claimed only if the weighted mean ratio in the 3 arcsec circle is over that of stars by 3 sigma."""
import sys, os, json, numpy as np, decam
W = os.environ['OPEN_WORK']; nm = sys.argv[1]; P = json.load(open(f'{W}/final_{nm}.json')); AP = (1.5, 2., 3.); H = 40; yy, xx = np.mgrid[-H:H + 1, -H:H + 1]; rng = np.random.default_rng(4); T = []
def circ(C, x, y):
    i, j = int(round(x)), int(round(y)); ny, nx = C.a.shape
    if min(i, j) < H or i + H + 1 > nx or j + H + 1 > ny: return None
    a, b = C.a[j - H:j + H + 1, i - H:i + H + 1], C.bad[j - H:j + H + 1, i - H:i + H + 1]; r = np.hypot(xx + i - x, yy + j - y) * .262; s = (r > 6) & (r < 10) & ~b
    if b[r <= AP[-1]].any() or s.sum() < 300: return None
    v = a[s]; m = np.median(v); q = 1.4826 * np.median(abs(v - m)); m = np.median(v[abs(v - m) < 2.5 * q]); p = np.exp(-r ** 2 / 2 / (C.sig * .262) ** 2); w = (r < 3) & ~b
    return np.array([(p * (a - m))[w].sum() / (p * p)[w].sum() * p.sum()] + [(a - m)[r <= A].sum() for A in AP])
for p in P:
    try: C = decam.Chip(f"decam-{p['expnum']}-{p['chip']}", 25.)
    except Exception as e: print(p['image'], 'failed', repr(e)[:80], flush=True); continue
    x, y = C.pix([p['ra_deg']], [p['dec_deg']])[0]; v = circ(C, x, y)
    if v is None: print(p['image'], 'not usable', flush=True); continue
    import sep; a = np.ascontiguousarray(np.where(C.bad, 0, C.a).astype('f4')); sd = 1.4826 * np.median(abs(a[~C.bad][::97] - np.median(a[~C.bad][::97]))); S = sep.extract(a, 5, err=sd, mask=np.ascontiguousarray(C.bad)); sx, sy, sf = S['x'], S['y'], S['flux']
    near = np.sort(np.hypot(sx[:, None] - sx[None], sy[:, None] - sy[None]), 1)[:, 1] * .262 if len(sx) < 9000 else np.full(len(sx), 99); rn = np.hypot(sx - x, sy - y) * .262; nb = rn[(rn > 1.5) & (rn < 6)]
    st = [circ(C, a_, b_) for a_, b_ in zip(sx[(near > 10) & (S['a'] / S['b'] < 1.2) & (abs(S['a'] / C.sig - 1) < .35) & (sf > 60 * sd)], sy[(near > 10) & (S['a'] / S['b'] < 1.2) & (abs(S['a'] / C.sig - 1) < .35) & (sf > 60 * sd)])][:200]
    st = np.array([s[1:] / s[0] for s in st if s is not None and s[0] > 0]); fr = np.median(st, 0); B = []; ny, nx = C.a.shape
    while len(B) < 200:
        u = rng.uniform([60, 60], [nx - 60, ny - 60])
        if np.hypot(sx - u[0], sy - u[1]).min() * .262 > 5:
            b = circ(C, *u)
            if b is not None: B.append(b)
    B = np.array(B); D = B[:, 1:] - B[:, :1] * fr; s = 1.4826 * np.median(abs(D - np.median(D, 0)), 0); ex = (v[1:] - v[0] * fr - np.median(D, 0)) / v[0]; T.append(dict(image=p['image'], band=p['band'], excess=ex.round(3).tolist(), err=(s / v[0]).round(3).tolist(), stars=fr.round(3).tolist(), nstar=len(st), neighbours=nb.round(1).tolist())); print(T[-1], flush=True)
K = [t for t in T if not t['neighbours']]; r = {}
for lab, X in (('all', T), ('no neighbour within 6 arcsec', K)):
    if X: e = np.array([t['excess'] for t in X]); w = 1 / np.array([t['err'] for t in X]) ** 2; r[lab] = dict(n=len(X), circles_arcsec=AP, excess=((e * w).sum(0) / w.sum(0)).round(3).tolist(), err=(w.sum(0) ** -.5).round(3).tolist()); print(lab, r[lab])
json.dump(dict(object=nm, images=T, mean=r), open(f'{W}/coma_{nm}.json', 'w'), indent=1)
