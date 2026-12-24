"""Rule 2: DECam single images along the allowed orbits.  decs.py ORBIT [--inject 22 22.5 23] [--look]
Sources: Gaussian matched filter with the width of the stars, S/N from the local scatter. Other nights: S/N within 1" at the same sky place."""
import run, sys, json, pickle, time, numpy as np
from zs import D0, f
from scipy.ndimage import gaussian_filter, maximum_filter, median_filter, map_coordinates
import warnings; warnings.filterwarnings('ignore')
T0 = time.time(); J = json.load(open(D0 / 'dec.json')); J = {n: q for n, q in J.items() if '--nights' not in sys.argv or n in sys.argv[sys.argv.index('--nights') + 1].split(',')}; PASS = int(sys.argv[sys.argv.index('--pass') + 1]) if '--pass' in sys.argv else 3; h, S = pickle.load(open(D0 / sys.argv[1], 'rb')); W = 640; G0 = 20.; NC = 260
EXPT = {'c4d_181005_065524': 82, 'c4d_181005_065715': 40, 'c4d_181005_070501': 43, 'c4d_181005_070613': 71, 'c4d_181101_060803': 250, 'c4d_181101_084644': 86, 'c4d_190915_084933': 212, 'c4d_191008_090544': 41, 'c4d_191009_085824': 50}
raw = {}
def ccd(c):
    if c not in raw: raw[c] = f.ccd_image(c, 'ls-dr10', D0 / 'dec')
    return raw[c]


def width(d, bad):
    a = d - np.nanmedian(d[~bad]); G = gaussian_filter(np.where(bad, 0, a), 1.5); n = 1.48 * np.median(np.abs(G)); p = np.argwhere((G == maximum_filter(G, 15)) & (G > 40 * n) & (G < 400 * n)); w = []
    for y, x in p[:400]:
        if 15 < y < d.shape[0] - 15 and 15 < x < d.shape[1] - 15 and not bad[y - 10:y + 11, x - 10:x + 11].any():
            s = a[y - 10:y + 11, x - 10:x + 11]; r = np.hypot(*np.mgrid[-10:11, -10:11]); s = s - np.median(s[r > 8]); pk = np.sort(s[r < 2])[-3:].mean(); w.append(2 * np.sqrt((s > pk / 2)[r < 7].sum() / np.pi))
    return float(np.median(w)) if len(w) > 3 else 4.5


class Im:
    """Part of a CCD within W pixels of (ra, de)."""
    def __init__(s, c, ra, de, st=None):
        s.dx = s.dy = 0.; s.nast = 0
        a, w = ccd(c); x, y = [int(round(float(v))) for v in w.all_world2pix(ra, de, 0)]; s.x0, s.y0 = max(0, x - W), max(0, y - W); d = np.array(a[s.y0:max(0, y + W + 1), s.x0:max(0, x + W + 1)], float); s.w = w; s.name = c; s.ok = min(d.shape) > 100
        if not s.ok: return
        s.bad = ~np.isfinite(d) | (d == 0); s.d = d; full = np.array(a, float); s.s = width(full, ~np.isfinite(full) | (full == 0)) / 2.355; s.zp = None; s.filt()
        if st is not None: s.astrom(full, st)

    def filt(s, d=None):
        d = s.d if d is None else d; k = 32; b = np.where(s.bad, np.nan, d); H, L = b.shape; h2, l2 = H // k, L // k; g = np.nanmedian(b[:h2 * k, :l2 * k].reshape(h2, k, l2, k), axis=(1, 3)); g = median_filter(np.where(np.isfinite(g), g, np.nanmedian(g)), 5); yy, xx = np.indices(d.shape); bg = map_coordinates(g, [(yy + .5) / k - .5, (xx + .5) / k - .5], order=1, mode='nearest'); cov = gaussian_filter((~s.bad).astype(float), s.s); s.G = np.where(cov > .7, gaussian_filter(np.where(s.bad, 0, d - bg), s.s), np.nan); s.sd = 1.4826 * np.nanmedian(np.abs(s.G - np.nanmedian(s.G))); s.sn = s.G / s.sd; return s

    def astrom(s, full, st):
        """Offset of the image from the Pan-STARRS1 places of stars (pixels), from the whole CCD."""
        d = full; bad = ~np.isfinite(d) | (d == 0); G = gaussian_filter(np.where(bad, 0, d - np.nanmedian(d[~bad])), s.s); x, y = s.w.all_world2pix(st[:, 0], st[:, 1], 0); g = (x > 20) & (x < d.shape[1] - 21) & (y > 20) & (y < d.shape[0] - 21); o = []
        for u, v in zip(x[g], y[g]):
            X, Y = int(round(float(u))), int(round(float(v))); q = G[Y - 9:Y + 10, X - 9:X + 10]; j, i = np.unravel_index(q.argmax(), q.shape)
            if 0 < i < 18 and 0 < j < 18 and not bad[Y - 9:Y + 10, X - 9:X + 10].any(): m = lambda a, b, c: .5 * (c - a) / max(2 * b - a - c, 1e-6); o.append((X + i - 9 + m(q[j, i - 1], q[j, i], q[j, i + 1]) - u, Y + j - 9 + m(q[j - 1, i], q[j, i], q[j + 1, i]) - v))
        o = np.array(o)
        if len(o) > 8: s.dx, s.dy = np.median(o, 0); k = np.hypot(*(o - (s.dx, s.dy)).T) < 1.5; s.dx, s.dy = np.median(o[k], 0); s.nast = int(k.sum()); s.sast = float(1.48 * np.median(np.abs(o[k] - (s.dx, s.dy))) * .262)

    def pix(s, ra, de): x, y = s.w.all_world2pix(ra, de, 0); return x + s.dx - s.x0, y + s.dy - s.y0

    def flux(s): return s.G * 4 * np.pi * s.s**2          # total flux of a star whose peak in the filtered image is G

    def sources(s, lim):
        q = np.nan_to_num(s.sn, nan=-9); y, x = np.where((q == maximum_filter(q, 5)) & (q >= lim)); g = (y > 3) & (x > 3) & (y < q.shape[0] - 4) & (x < q.shape[1] - 4); y, x = y[g], x[g]; m = lambda a, b, c: np.clip(.5 * (c - a) / np.maximum(2 * b - a - c, 1e-6), -.5, .5); X, Y = x + m(q[y, x - 1], q[y, x], q[y, x + 1]), y + m(q[y - 1, x], q[y, x], q[y + 1, x]); ra, de = s.w.all_pix2world(X + s.x0 - s.dx, Y + s.y0 - s.dy, 0); return dict(ra=ra, de=de, sn=q[y, x], fl=s.flux()[y, x])

    def near(s, ra, de, rad=1.):
        x, y = s.pix(ra, de); out = np.full(len(x), np.nan); r_ = int(rad / .262) + 1; gy, gx = np.mgrid[-r_:r_ + 1, -r_:r_ + 1]
        for i, (u, v) in enumerate(zip(x, y)):
            X, Y = int(round(float(u))), int(round(float(v)))
            if r_ < X < s.sn.shape[1] - r_ - 1 and r_ < Y < s.sn.shape[0] - r_ - 1:
                q = s.sn[Y - r_:Y + r_ + 1, X - r_:X + r_ + 1]; k = np.hypot(gx, gy) <= rad / .262
                if np.isfinite(q[k]).mean() > .8: out[i] = np.nanmax(q[k])
        return out


# magnitude zero points from the DR10 star catalogue are not needed: the viewer images are in counts, so they are set by common stars with a Gaia list
def zero(im, stars, band):
    """Whole CCD: the same filter on the full image, Pan-STARRS1 stars of 17 to 20.5 mag."""
    a, w = ccd(im.name); d = np.array(a, float); bad = ~np.isfinite(d) | (d == 0); G = gaussian_filter(np.where(bad, 0, d - np.nanmedian(d[~bad])), im.s); x, y = w.all_world2pix(stars[:, 0], stars[:, 1], 0); m = []
    for u, v, q in zip(x, y, stars[:, 2]):
        X, Y = int(round(float(u + im.dx))), int(round(float(v + im.dy)))
        if not (20 < X < d.shape[1] - 21 and 20 < Y < d.shape[0] - 21) or bad[Y - 8:Y + 9, X - 8:X + 9].any(): continue
        g = G[Y - 4:Y + 5, X - 4:X + 5].max() - np.median(G[Y - 20:Y + 21, X - 20:X + 21])
        if g > 0: m.append(q + 2.5 * np.log10(g * 4 * np.pi * im.s**2))
    m = np.array(m); k = np.abs(m - np.median(m)) < .3 if len(m) else m; return (float(np.median(m[k])), int(k.sum()), float(1.48 * np.median(np.abs(m[k] - np.median(m[k]))))) if len(m) > 4 else (np.nan, len(m), 0)


C = f.Cloud(S, 3000, -830, 10, h=4.); D = {}; EN = {}
from zero import catalog                   # Pan-STARRS1 stars: ra, dec, g, r, z
for n, q in J.items():
    L = list(q['mine']); st = catalog(n, q['ra'], q['de']); L = [(r, c) for r in L for c in q['mine'][r]]; D[n] = [Im(c, q['ra'], q['de'], st['r']) for r, c in L]; EN[n] = []
    for (r, _), im in zip(L, D[n]):
        im.ref = r
        im.t = q['t'][r] ; b = q['filt'][r][0]; im.b = b; im.zp = zero(im, st[b], b); im.depth = im.zp[0] - 2.5 * np.log10(5 * im.sd * 4 * np.pi * im.s**2); U = C.at(im.t, 'decam'); EN[n].append(f.offsets(U, q['ra'], q['de'])); print(n, r, im.name, b, 'star width "', round(im.s * 2.355 * .262, 2), 'zero point, stars, scatter', np.round(im.zp, 2), '5-sigma depth', round(im.depth, 2), 'moved by "', round(float(im.dx * .262), 2), round(float(im.dy * .262), 2), 'stars', im.nast, 'scatter', round(getattr(im, 'sast', 9.), 3), flush=True)
    im0 = max(D[n], key=lambda i: np.isfinite(i.sn).sum()); oth = []
    for c, (ref, m) in q['other'].items():
        if m == 0: continue
        o = Im(c, q['ra'], q['de'], st['r']); raw.pop(c, None)
        if not o.ok: continue
        o.night = ref[4:10]; b = {'g': 'g', 'r': 'r', 'i': 'r', 'z': 'z', 'Y': 'z'}
        # depth compared with stars seen in both: S/N ratio of common sources
        A, B = im0.sources(30), None; v = o.near(A['ra'], A['de']); g = np.isfinite(v); o.rel = float(np.median(v[g] / A['sn'][g])) if g.sum() > 5 else 0.; oth.append(o)
    q['oth'] = [o for o in oth if o.rel > .6 and o.nast > 8]; print('   other nights that are deep enough (S/N of common stars over 0.6 of ours):', [(o.night, round(o.rel, 2), round(float(np.hypot(o.dx, o.dy) * .262), 2), o.nast) for o in q['oth']], 'left out', [(o.night, round(o.rel, 2)) for o in oth if o.rel <= .6], round(time.time() - T0), 's', flush=True)
    raw.clear(); [delattr(o, k) for o in q['oth'] for k in ('d', 'G', 'bad')]; [setattr(o, 'sn', o.sn.astype('f4')) for o in q['oth']]
raw.clear()


def lists(D_):
    """Per night: places of sources that count (offsets in arcsec from the centre at the time of image 1), S/N, magnitude by band."""
    R = {}
    for n, q in J.items():
        c = np.cos(np.radians(q['de'])); e0, n0 = np.median(EN[n][0][0]), np.median(EN[n][0][1]); P = {}; ref = list(dict.fromkeys(i.ref for i in D_[n])); bd = {i.ref: i.b for i in D_[n]}
        for im, (e, nn) in zip(D_[n], EN[n]): s = im.sources(4. if len(ref) > 1 else 5.); P.setdefault(im.ref, []).append(np.c_[(s['ra'] - q['ra']) * c * 3600 - (np.median(e) - e0), (s['de'] - q['de']) * 3600 - (np.median(nn) - n0), s['sn'], im.zp[0] - 2.5 * np.log10(np.maximum(s['fl'], 1e-9))])
        P = [np.concatenate(P[r]) for r in ref]; need = {4: 3, 2: 2, 1: 1}[len(P)]; seen = []; out = []
        for i, p in enumerate(P):
            for x in p:
                if x[2] < 5 or any(np.hypot(x[0] - y[0], x[1] - y[1]) < 1 for y in seen): continue
                seen.append(x); hit = [(k, r_[np.hypot(r_[:, 0] - x[0], r_[:, 1] - x[1]).argmin()]) for k, r_ in enumerate(P) if len(r_) and np.hypot(r_[:, 0] - x[0], r_[:, 1] - x[1]).min() < .6]
                if len(hit) < need: continue
                m = np.mean([v[:2] for _, v in hit], 0); mg = {}
                for k, v in hit: mg.setdefault(bd[ref[k]], []).append(v[3])
                out.append((m[0], m[1], [round(float(v[2]), 1) for _, v in hit], {k: float(np.mean(v)) for k, v in mg.items()}))
        if out:
            ra, de = q['ra'] + np.array([o[0] for o in out]) / 3600 / c, q['de'] + np.array([o[1] for o in out]) / 3600; V = np.array([o.near(ra, de) for o in q['oth']]); nt = np.array([o.night for o in q['oth']]); keep = [i for i in range(len(out)) if len(set(nt[np.isfinite(V[:, i])])) >= 2 and np.nanmax(V[:, i]) < 3.5]
        else: keep = []
        R[n] = [out[i] for i in keep]; R[n + '_all'] = len(out)
    return R


O0 = {n: (EN[n][0][0], EN[n][0][1]) for n in J}; mv_ = float(sys.argv[sys.argv.index('--move') + 1]) if '--move' in sys.argv else 3.; MV = [(x, y) for x in np.array((-1, -.5, 0, .5, 1)) * mv_ for y in np.array((-1, -.5, 0, .5, 1)) * mv_ if np.hypot(x, y) <= mv_]
def rmag(m):                                # r from each night, colours of rule 2: g-r 0.4 to 1.0, r-z 0.1 to 0.7
    return np.mean([v - {'g': .7, 'r': 0, 'z': -.4}[b] for b, v in m.items()])
def match(R, off, tol=1.):
    """Best set of nights on one orbit around the shift `off`: (nights, orbit, move, rows)."""
    P = {n: np.array([[o[0] - off[n][0], o[1] - off[n][1], rmag(o[3])] for o in R[n]]).reshape(-1, 3) for n in J}; bx = {n: P[n][(P[n][:, 0] > O0[n][0].min() - 5) & (P[n][:, 0] < O0[n][0].max() + 5) & (P[n][:, 1] > O0[n][1].min() - 5) & (P[n][:, 1] < O0[n][1].max() + 5)] for n in J}; best = (0,)
    if sum(len(b) > 0 for b in bx.values()) < 2: return best, bx
    for mv in MV:
        H = {}
        for n in J:
            if len(bx[n]) == 0: continue
            d = np.hypot(bx[n][:, 0][:, None] - O0[n][0] - mv[0], bx[n][:, 1][:, None] - O0[n][1] - mv[1]); k = d.argmin(0); g = d.min(0) < tol; H[n] = np.where(g, bx[n][k, 2], np.nan)
        M = np.array(list(H.values())); cnt = np.isfinite(M).sum(0)
        for j in np.where(cnt > best[0])[0]:
            m = M[:, j][np.isfinite(M[:, j])]; c = max((np.abs(m - x) <= .6).sum() for x in m)
            if c > best[0]: best = (int(c), int(j), mv, dict(zip(H, M[:, j].round(2).tolist())))
    return best, bx


R = lists(D); print('sources that count, by night (all with S/N, after the other nights):', {n: (R[n + '_all'], len(R[n])) for n in J}, 'of a field of', round(2 * W * .262), '"', flush=True)
rng = np.random.default_rng(4); SH = []                 # one shift for all nights (rigid), away from the target
NEED = {4: 3, 2: 2, 1: 1}
def cov(n, o):
    """Is the shifted middle of the orbits on a CCD in as many exposures as the rule needs?"""
    q = J[n]; hit = {}
    for im, (e, nn) in zip(D[n], EN[n]):
        x, y = im.pix(q['ra'] + (np.median(e) + o[0]) / 3600 / np.cos(np.radians(q['de'])), q['de'] + (np.median(nn) + o[1]) / 3600); X, Y = int(x), int(y); hit[im.ref] = hit.get(im.ref, False) or (8 < X < im.sn.shape[1] - 9 and 8 < Y < im.sn.shape[0] - 9 and np.isfinite(im.sn[Y - 6:Y + 7, X - 6:X + 7]).all())
    return sum(hit.values()) >= NEED[len(hit)]
print('target place on a CCD in as many exposures as needed:', {n: cov(n, (0., 0.)) for n in J})
lim = {n: W * .262 - np.abs(np.r_[EN[n][0][0], EN[n][0][1]]).max() - 4 for n in J}; print('shifts up to', {k: round(float(v)) for k, v in lim.items()})
while len(SH) < NC:                          # a different random shift for each night gives independent chance pairs
    o = {n: rng.uniform(-lim[n], lim[n], 2) for n in J}
    if all(abs(v[1]) > 12 and np.hypot(*v) > 15 for v in o.values()) and all(cov(n, o[n]) for n in J): SH.append(o)
c = [match(R, o)[0][0] for o in SH]; print('shifted places:', len(c), 'with matches on 0, 1, 2, 3 or more nights:', [int(np.sum(np.array(c) == k)) for k in (0, 1, 2)], int((np.array(c) >= 3).sum()), round(time.time() - T0), 's', flush=True)
if '--inject' in sys.argv:
    k = sys.argv.index('--inject') + 1; mags = [float(x) for x in sys.argv[k:k + 3]]; keep = {id(im): (im.d, im.G, im.sn, im.sd) for n in J for im in D[n]}
    for mag in mags:
        got = []; per = {n: [] for n in J}
        for b in range(6):                   # 10 sources at a time
            use = SH[b * 10:b * 10 + 10]; js = rng.integers(3000, size=10)
            for n, q in J.items():
                for im, (e, nn) in zip(D[n], EN[n]):
                    d = keep[id(im)][0].copy(); yy, xx = np.indices(d.shape)
                    for o, j in zip(use, js):
                        x, y = im.pix(q['ra'] + (e[j] + o[n][0]) / 3600 / np.cos(np.radians(q['de'])), q['de'] + (nn[j] + o[n][1]) / 3600); X, Y = int(x), int(y); s = np.s_[max(0, Y - 15):Y + 16, max(0, X - 15):X + 16]; F = 10**(.4 * (im.zp[0] - mag - {'g': .7, 'r': 0, 'z': -.4}[im.b])); d[s] += F / (2 * np.pi * im.s**2) * np.exp(-((xx[s] - x)**2 + (yy[s] - y)**2) / 2 / im.s**2)
                    im.filt(np.where(im.bad, im.d, d))
            Q = lists(D)
            for o, j in zip(use, js):
                got.append(match(Q, o)[0][0])
                for n in J: per[n].append(any(np.hypot(p[0] - o[n][0] - O0[n][0][j], p[1] - o[n][1] - O0[n][1][j]) < .7 for p in Q[n]))
        for n in J:
            for im in D[n]: im.d, im.G, im.sn, im.sd = keep[id(im)]
        print('injected r', mag, 'on one orbit on', PASS, 'or more nights', np.mean(np.array(got) >= PASS).round(2), 'by night', {n: round(float(np.mean(v)), 2) for n, v in per.items()}, round(time.time() - T0), 's', flush=True)
if '--look' in sys.argv:
    b, bx = match(R, {n: (0., 0.) for n in J}); print('TARGET: nights on one orbit', b); print('TARGET: sources that count in the box of the orbits', {n: len(v) for n, v in bx.items()})
    for n, q in J.items():
        for o in R[n]:
            d = np.hypot(O0[n][0] - o[0], O0[n][1] - o[1]).min()
            if d < 6: print('  ', n, 'to nearest orbit "', round(float(d), 2), 'RA %.6f Dec %.6f' % (q['ra'] + o[0] / 3600 / np.cos(np.radians(q['de'])), q['de'] + o[1] / 3600), 'MJD', round(D[n][0].t, 6), 'S/N', o[2], {k: round(v, 2) for k, v in o[3].items()})
