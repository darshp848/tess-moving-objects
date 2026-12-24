"""Measure a bright known object (Chiron, V 18.3) in TESSCut cutouts without using its ephemeris.

Per pixel: minus the time median. Per frame: minus the cutout median. Then 3 h means, a 3x3 matched
sum, the five highest peaks of each bin, and a random-sample search for the one straight, steady
track through them. Output: positions in 2.5 d segments, in the input form of link.py.
Usage: measure_known.py name sector cutout.zip > track.json
"""
import io, json, sys, warnings, zipfile
import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import gaussian_filter
warnings.filterwarnings("ignore")
FLOOR = 5.0          # arcsec, a quarter pixel: star residuals pull centroids by more than the scatter shows


def run(name, sector, path, seed=1):
    z = zipfile.ZipFile(path)
    hd = fits.open(io.BytesIO(z.read(z.namelist()[0])))
    d, h = hd[1].data, hd[2].header
    ok = (d["QUALITY"] == 0) & np.isfinite(d["FLUX"]).all((1, 2))
    t = d["TIME"][ok] - d["TIMECORR"][ok] + 2457000.0        # barycentre -> spacecraft
    F = d["FLUX"][ok].astype("f4")
    w = WCS(h)
    F -= np.median(F, (1, 2))[:, None, None]
    edge = np.floor((t - t[0]) * 8).astype(int)
    bins = [np.flatnonzero(edge == e) for e in np.unique(edge)]
    bins = [b for b in bins if len(b) >= 6]
    T = np.array([t[b].mean() for b in bins])
    B = np.stack([F[b].mean(0) for b in bins])
    B -= np.median(B, 0)
    med = np.median(abs(B), 0) * 1.48
    B -= np.median(B, (1, 2))[:, None, None]
    S = np.stack([gaussian_filter(b, .8) for b in B])
    noise = np.maximum(np.median(abs(S), 0) * 1.48, np.median(abs(S)) * 1.48)
    S = S / noise
    P = []
    for k, s in enumerate(S):
        q = s.copy()
        for _ in range(5):
            y, x = np.unravel_index(np.argmax(q), q.shape)
            if 1 < y < q.shape[0] - 2 and 1 < x < q.shape[1] - 2:
                c = np.clip(B[k, y - 1:y + 2, x - 1:x + 2], 0, None)
                g = np.mgrid[-1:2, -1:2]
                P.append((T[k], x + (g[1] * c).sum() / c.sum(), y + (g[0] * c).sum() / c.sum(), s[y, x], k))
            q[max(0, y - 2):y + 3, max(0, x - 2):x + 3] = -99
    P = np.array(P); rng = np.random.default_rng(seed); best = (0, None)
    for _ in range(60000):
        a, b = P[rng.integers(len(P), size=2)]
        if not .3 < abs(a[0] - b[0]) < 6:
            continue
        v = (b[1:3] - a[1:3]) / (b[0] - a[0])
        if not 1.5 < np.hypot(*v) < 20:
            continue
        r = np.hypot(*(P[:, 1:3] - a[1:3] - v * (P[:, :1] - a[0])).T)
        n = len(np.unique(P[r < 1.2, 4]))
        if n > best[0]:
            best = (n, r < 1.2)
    n, m = best
    for tol in (1.5, 1.2, 1.0, 1.0):                              # refine with a quadratic
        c = np.polyfit(P[m, 0] - T.mean(), P[m, 1:3], 2)
        dt = P[:, 0] - T.mean()
        r = np.hypot(*(P[:, 1:3] - (c[0] * dt[:, None] ** 2 + c[1] * dt[:, None] + c[2])).T)
        m = r < tol
    Q = P[m]; res = r[m]
    ra, dec = w.all_pix2world(Q[:, 1], Q[:, 2], 0)
    pts = []
    seg = np.floor((Q[:, 0] - t[0]) / 2.5)                          # segments of 2.5 d, at least 4 bins
    for s in [np.flatnonzero(seg == e) for e in np.unique(seg)]:
        if len(s) < 4:
            continue
        # straight line inside the segment, value at its mean time
        tt = Q[s, 0]; q = np.stack([ra[s], dec[s]], 1); k = np.polyfit(tt - tt.mean(), q, 1)
        e = (q - k[1] - k[0] * (tt - tt.mean())[:, None]) * 3600 * [np.cos(np.radians(dec.mean())), 1]
        sg = max(FLOOR, float(np.sqrt((e ** 2).sum() / (2 * len(s) - 4) / len(s))))
        pts.append([float(tt.mean()), float(k[1][0]), float(k[1][1]), round(sg, 2)])
    print(f"{name} S{sector}: {len(bins)} bins, {n} on the first track, {m.sum()} kept, rate "
          f"{np.hypot(*c[1]):.2f} px/d, scatter {np.sqrt((res**2).mean()):.2f} px, other peaks per bin about 4", file=sys.stderr)
    return dict(id=f"{name}-S{sector}", sector=int(sector), points=pts)


if __name__ == "__main__":
    print(json.dumps(run(*sys.argv[1:4])))
