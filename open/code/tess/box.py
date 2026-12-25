"""Test of an orbit cloud in a second TESS sector (rule F2).
  Paths(cloud, F).q        pixel paths (n, T, 2) of the cloud's orbits at the bins of the loaded chip
  score(F, Q, offs)        S/N sums along these paths, moved by each offset
S/N unit: median and spread of all sums of the moved clouds. chance = (1 + moved clouds at least as high) / (1 + moved clouds)."""
from strip import *
from scipy.interpolate import CubicSpline
import cloudfix as cloud
C_ = known.CLIGHT


class View:
    """Pixel paths of the orbits of a Cloud on one chip, cube times (barycentric), with the slow drift of the stars against the reference frame."""
    def __init__(s, Cl, meta, n=12, at=None):
        s.sec, s.cam, s.ccd = meta['sector'], meta['cam'], meta['ccd']; w = s.w = load.get_wcs(meta); O = known.tess(s.sec); tt = np.array([b['btjd'] for b in meta['bins']]); s.tn = np.linspace(tt[0] - .1, tt[-1] + .1, n)
        tm = tt.mean(); Cl.reach(abs(tm + 56999.5 - Cl.mjd0) + 25); P = np.array(known.unit2sky(Cl.O.seen(tm + 2457000, O(tm))[0])); u = known.sky2unit(*np.median(P, 1)); ts = s.tn - O(s.tn) @ u / C_
        X = np.array([np.array(known.sky2pix(w, *known.unit2sky(Cl.O.seen(t + 2457000, O(t))[0]))) for t in ts]).transpose(2, 0, 1); s.mid = np.nanmedian(X[:, n // 2], 0)
        d = orbit.drift(meta, *np.clip(s.mid, 0, 2047)); s.tr = tm; dr = np.c_[[np.polyval(np.polyfit(d[:, 0] - tm, d[:, i], 3), s.tn - tm) for i in (1, 2)]].T; s.X = X + dr; s.cs = CubicSpline(s.tn, np.nan_to_num(s.X, nan=-999.), axis=1)
    def q(s, t, k=slice(None)): return CubicSpline(s.tn, np.nan_to_num(s.X[k], nan=-999.), axis=-2)(t)


def fld(d, mode, tag='', cols=(0, 2048)): F = stack.Field(d, mode, tag); F.cols = cols; return F
def raw(F, Q, off=(0, 0)):
    a, b = stack.direct(F.N, F.D, Q[..., 0] + off[0], Q[..., 1] + off[1], np.zeros(len(F.t), 'i4'), 1, clean.UN, clean.UD); return a[:, 0], b[:, 0]
def zr(a, b, lim): return np.where(b > lim, a / np.sqrt(np.maximum(b, 1e-3)), np.nan)


def offsets(F, Q, n, seed=0, rmin=15, reach=(400, 150), avoid=()):
    """Offsets that keep the cloud on the loaded rows. A cloud wider than the window: at least 80% of the share that is inside at offset 0 must stay inside."""
    ya, yb = F.meta['rows']; ca, cb = getattr(F, 'cols', (0, 2048)); lo, hi = np.nanpercentile(Q, 1, (0, 1)), np.nanpercentile(Q, 99, (0, 1)); r = np.random.default_rng(seed); o = []; k = 0; M = Q[::max(1, len(Q) // 1500), ::max(1, Q.shape[1] // 6)]
    ins = lambda v: ((M + v > [ca + 6, ya + 6]) & (M + v < [cb - 6, yb - 6])).all(-1).mean(); wide = lo[0] < ca + 25 or hi[0] > cb - 25 or lo[1] < ya + 25 or hi[1] > yb - 25; i0 = ins(0) if wide else 0
    while len(o) < n and k < (20000 if wide else 200000):
        k += 1; v = np.array([r.uniform(-reach[0], reach[0]), r.uniform(-reach[1], reach[1])])
        if np.hypot(*v) < rmin or any(np.hypot(*(v - a)) < rmin for a in avoid): continue
        if wide:
            if ins(v) < .8 * i0: continue
        elif lo[0] + v[0] < ca + 6 or hi[0] + v[0] > cb - 6 or lo[1] + v[1] < ya + 6 or hi[1] + v[1] > yb - 6: continue
        o.append(v)
    return np.array(o)


def test(F, Q, n=300, seed=0):
    a, b = raw(F, Q); full = np.median(b[b > 0]) if (b > 0).any() else 0; O = offsets(F, Q, n, seed); L = [raw(F, Q, o) for o in O]; md = float(np.median(np.concatenate([x[1] for x in L]))); lim = .25 * md
    z = zr(a, b, lim); Z = [zr(*x, lim) for x in L]; al = np.concatenate([x[::5] for x in Z]); al = al[np.isfinite(al)]; m = float(np.median(al)); sd = float(1.4826 * np.median(abs(al - m)))
    ct = np.array([(np.nanmax(x) - m) / sd for x in Z if np.isfinite(x).mean() > .5 * min(1., np.isfinite(z).mean())]); z = (z - m) / sd; j = int(np.nanargmax(z)) if np.isfinite(z).any() else 0; best = float(z[j]) if np.isfinite(z[j]) else 0.
    return dict(best=round(best, 2), j=j, chance=round(float((1 + (ct >= best).sum()) / (1 + len(ct))), 4), moved=len(ct), moved_pct_5_50_95_max=[round(float(v), 2) for v in np.percentile(ct, [5, 50, 95, 100])], good=round(float(np.isfinite(z).mean()), 3), weight=round(float(np.median(b) / md), 2), m=m, sd=sd, lim=lim), z, ct


def plants(d, mode, V, Cl2, V2, fl, F, st, n=24, seed=5, procs=2, log=print):
    """Copies at the flux fl, orbits from a second cloud (other random numbers), whole cloud moved to n places; recovered = best of the moved cloud in the cleaned planted cube."""
    Q = V.q(F.t); O = offsets(F, Q, n * 8, seed, 25, (250, 120)); keep = []
    for o in O:                                    # places apart from each other
        if len(keep) < n and all(np.hypot(*(o - p)) > 14 for p in keep): keep.append(o)
    r = np.random.default_rng(seed); ks = r.integers(len(V2.X), size=len(keep)); L = [((lambda t, k=k, o=o: V2.q(t, k) + o), fl) for k, o in zip(ks, keep)]; return Q, keep, ks, L
