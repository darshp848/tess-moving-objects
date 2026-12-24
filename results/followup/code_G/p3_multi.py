"""p3_multi.py pred.json out.json IMAGE [IMAGE ...] : the rule for long error ellipses, several exposures of one or two nearby nights together.
For every listed exposure: all peaks of the smoothed image (S/N >= 3.5) in a band around the major axis of the predicted ellipse (out to 2.45 sigma along it,
+-BAND arcsec across it), each with its highest S/N within 0.6 arcsec on every other night. A candidate is a star-like peak (free width within 30% of the stars)
with other-night S/N < 3.5 in at least 2 images. A group is a candidate with S/N >= 5 in one exposure and candidates (S/N >= 3.5) at the same offset from the
predicted place (TOL arcsec) in every other exposure that covers that offset. Groups inside the ellipse (chi2 < 5.99) are the test; groups in copies of the
ellipse shifted across the track are the chance rate."""
import p3_env, pix, sys, json, time, os, numpy as np
from scipy.ndimage import gaussian_filter, maximum_filter, zoom
from scipy.optimize import least_squares
A = pix.A; BAND = float(os.environ.get('P3_BAND', 150.)); TOL = 1.5; NOTH = int(os.environ.get('P3_NOTH', 99)); W = p3_env.W; LC = W + 'lst_cache.json'; LST = json.load(open(LC)) if os.path.exists(LC) else {}; MAPS = {}
def lst(ra, de):
    k = '%.4f,%.4f' % (ra, de)
    if k not in LST: LST[k] = {i: list(v) for i, v in pix.lst(ra, de).items()}; json.dump(LST, open(LC, 'w')); time.sleep(.3)
    return LST[k]
def night(i): t = A.decam_sec(i); return (int(t[0]) if t[1] > 12 * 3600 else int(t[0]) - 0)  # UT date; CTIO nights do not cross UT noon
def same(i, j): a, b = A.decam_sec(i), A.decam_sec(j); return a[0] == b[0] and abs(a[1] - b[1]) < 5
def smap(y, c, keep=False):
    if (y, c) not in MAPS or (keep and MAPS[(y, c)][4] is None):
        a, w, hd = pix.ccd(y, c); a = np.array(a, np.float32); bad = ~np.isfinite(a) | (a == 0); a[bad] = np.nan; n = 64; H, Wd = a.shape[0] // n * n, a.shape[1] // n * n
        with np.errstate(all='ignore'): b = np.nanmedian(a[:H, :Wd].reshape(H // n, n, Wd // n, n), axis=(1, 3))
        b = np.where(np.isfinite(b), b, np.nanmedian(b)); bg = zoom(b, (a.shape[0] / b.shape[0], a.shape[1] / b.shape[1]), order=1); s = np.where(bad, 0, a - bg); sg = pix.seeing(np.where(bad, np.nanmedian(a), a)); G = gaussian_filter(s, sg); sd = 1.48 * np.median(abs(G[~bad][::7] - np.median(G[~bad][::7]))); B = maximum_filter(bad, 5)
        MAPS[(y, c)] = ((G / sd).astype(np.float32), B, w, sg, s.astype(np.float32) if keep else None)
    return MAPS[(y, c)]
def width(s, x, y, sg):
    n = 6; xi, yi = int(round(x)), int(round(y)); b = s[yi - n:yi + n + 1, xi - n:xi + n + 1]
    if b.shape != (13, 13): return np.nan
    yy, xx = np.indices(b.shape) - n; no = 1.48 * np.median(abs(b - np.median(b))) + 1e-9; f = lambda p: ((p[0] * np.exp(-((xx - p[1])**2 + (yy - p[2])**2) / 2 / p[3]**2) + p[4] - b) / no).ravel()
    try: r = least_squares(f, [b[n, n], 0, 0, sg, 0], bounds=([-np.inf, -2, -2, .3, -np.inf], [np.inf, 2, 2, 8, np.inf])); return float(r.x[3] / sg)
    except Exception: return np.nan
def run(P, ims):
    out = {}; C = {}
    for im in ims:
        pr = P[im]; a0, d0 = pr['ra'], pr['dec']; V = np.array(pr['cov']); iv = np.linalg.inv(V); ww, vv = np.linalg.eigh(V); s1 = np.sqrt(ww[1]); u = vv[:, 1]; cd = np.cos(np.radians(d0)); n = max(3, int(np.ceil(4.9 * s1 / 50)) + 1); mine = {}; oth = {}
        pts = set()
        for t in np.linspace(-2.45 * s1 - 5, 2.45 * s1 + 5, max(3, int(4.9 * s1 / 40) + 2)):
            for dq in np.linspace(-BAND, BAND, max(3, int(2 * BAND / 40) + 2)):
                e = t * u[0] - dq * u[1]; nn = t * u[1] + dq * u[0]; pts.add((round((a0 + e / 3600 / cd) / .06) * .06, round((d0 + nn / 3600) / .045) * .045))   # snapped to a 165 x 162 arcsec grid, shared by all exposures
        for ra_, de_ in sorted(pts):
            for i, v in lst(ra_, de_).items():
                (mine if same(i, im) else oth if A.decam_sec(i)[0] != A.decam_sec(im)[0] else {}).setdefault((i, v[0], v[1]), v[2])
        nts = sorted({A.decam_sec(m[0])[0] for m in oth}, key=lambda d: abs(int(d) - int(A.decam_sec(im)[0])))[:NOTH]; oth = {m: b for m, b in oth.items() if A.decam_sec(m[0])[0] in nts}
        print('==', im, pr['filt'], 'RA %.5f Dec %.5f 1-sigma %.1f x %.1f, chips of this exposure %d, other-night chips %d' % (a0, d0, s1, np.sqrt(ww[0]), len(mine), len(oth)), flush=True); T = []
        for (i, y, c) in mine:
            try: G, B, w, sg, s = smap(y, c, True)
            except Exception as x: print('   no image', c, str(x)[:60]); continue
            pk = np.argwhere((G == maximum_filter(G, 7)) & (G >= 3.5) & ~B); R, D = w.all_pix2world(pk[:, 1], pk[:, 0], 0); E = (R - a0) * cd * 3600; N = (D - d0) * 3600; al = E * u[0] + N * u[1]; ac = -E * u[1] + N * u[0]; k = (abs(al) < 2.45 * s1 + 5) & (abs(ac) < BAND)
            for j in np.flatnonzero(k): T.append([float(E[j]), float(N[j]), float(G[pk[j, 0], pk[j, 1]]), float(R[j]), float(D[j]), c, int(pk[j, 1]), int(pk[j, 0]), float(al[j]), float(ac[j])])
        print('   peaks S/N >= 3.5 in the band:', len(T), flush=True); K = []
        for q in T:
            v = []
            for (i, y, c) in oth:
                try: G, B, w, sg, s = smap(y, c)
                except Exception: continue
                x, z = map(float, w.all_world2pix(q[3], q[4], 0)); xi, zi = int(round(x)), int(round(z))
                if not (3 <= xi < G.shape[1] - 3 and 3 <= zi < G.shape[0] - 3) or B[zi, xi]: continue
                v.append(float(G[zi - 2:zi + 3, xi - 2:xi + 3].max()))
            if len(v) >= 2 and max(v) < 3.5:
                G, B, w, sg, s = smap([m for m in mine if m[2] == q[5]][0][1], q[5], True); wd = width(s, q[6], q[7], sg)
                if .7 < wd < 1.3: K.append(q + [max(v), len(v), wd])
        C[im] = K; print('   single-night star-like candidates: %d (S/N >= 5: %d)' % (len(K), sum(q[2] >= 5 for q in K)), flush=True); out[im] = dict(pred=pr, n_peaks=len(T), cand=K, chips=[m[2] for m in mine], other=len(oth))
        cov = {}
        for j in ims: cov[j] = None
    # groups by common offset
    ims = [i for i in ims if i in C]; G_ = []
    for a in ims:
        for q in C[a]:
            if q[2] < 5: continue
            g = {a: q}; miss = []
            for b in ims:
                if b == a: continue
                m = [r for r in C[b] if np.hypot(r[0] - q[0], r[1] - q[1]) < TOL]
                if m: g[b] = max(m, key=lambda r: r[2])
                else: miss.append(b)
            G_.append((q, g, miss))
    pr = P[ims[0]]; V = np.array(pr['cov']); iv = np.linalg.inv(V); ww, vv = np.linalg.eigh(V); u = vv[:, 1]; s2 = np.sqrt(ww[0]); res = []
    for sh in [0.] + [k * 2.45 * s2 * s for k in range(2, 20) for s in (1, -1) if k * 2.45 * s2 < BAND - 2.45 * s2]:
        o = np.array([-u[1], u[0]]) * sh; inn = [(q, g, miss) for q, g, miss in G_ if (np.array(q[:2]) - o) @ iv @ (np.array(q[:2]) - o) < 5.99]; full = [x for x in inn if len(x[1]) >= 2]; res.append((sh, len(inn), len(full)))
        if sh == 0:
            print('IN THE ELLIPSE: candidates S/N >= 5: %d, of them seen in at least one more exposure at the same offset: %d' % (len(inn), len(full)))
            for q, g, miss in sorted(inn, key=lambda x: -len(x[1])): print('   offset E %.1f N %.1f arcsec (along %.1f, across %.1f): ' % (q[0], q[1], q[8], q[9]) + '; '.join('%s S/N %.1f other-night max %.1f of %d width %.2f RA %.6f Dec %.6f' % (b[4:], r[2], r[10], r[11], r[12], r[3], r[4]) for b, r in g.items()) + (' | not found in: ' + ','.join(m[4:] for m in miss) if miss else ''))
    print('groups (S/N >= 5 in one exposure and a partner in at least one other) in the whole band: %d ; with partners in all exposures: %d ; band area / ellipse area = %.1f' % (sum(len(g) >= 2 for q, g, m in G_), sum(len(g) == len(ims) for q, g, m in G_), (2 * (2.45 * np.sqrt(ww[1]) + 5) * 2 * BAND) / (np.pi * 5.99 * np.sqrt(ww[0] * ww[1]))))
    print('shifted ellipses (across the track): shift, singles, groups:', [(round(a), b, c) for a, b, c in res[1:]]); out['shifted'] = res; out['groups'] = [(q, {b: r for b, r in g.items()}, miss) for q, g, miss in G_]
    return out
if __name__ == '__main__':
    P = json.load(open(sys.argv[1])); o = run(P, sys.argv[3:]); json.dump(o, open(sys.argv[2], 'w'), default=float)
