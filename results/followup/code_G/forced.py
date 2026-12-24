"""Session G: sum a TESS strip (strip.py) along the track that a ground orbit predicts, with no freedom, and compare with shifted tracks.
forced.py STRIP.npz FIT.json [NAME]   FIT.json: {"state": barycentric ICRF au and au/day, "epoch_mjd_tdb"}.
Cleaning: by default the survey's own block cleaning (clean2, CLEAN=2); CLEAN=1 is my first simple version: per-bin background along the columns; per pixel the median of the bins 1.5 to 3 days earlier and later is subtracted (the "donut" of Han et al. 2026 /
Alexandersen et al. 2026: a moving source is not in it); noise per pixel from the scatter in time, per bin from the scatter over the strip; noisy pixels and bins get low or no weight.
Sum: Gaussian profile (sigma 0.8 px) at the predicted sub-pixel place in every bin. Output: S/N and flux on the track; the same at shifted tracks (the null); the best place within 2 px."""
import os, sys, json, numpy as np
os.environ.setdefault('TESS_KNOWN_CACHE', '/root/work/g_b/cache')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../code_F')); sys.path.insert(0, '/home/user/tess-moving-objects')
import nb
from search import known
from scipy.ndimage import median_filter
def track(F, sec, cam, ccd, t):
    y = np.array(F['state']); ep = F['epoch_mjd_tdb']; g = np.linspace(t.min() - .5, t.max() + .5, 40); mj = g + 56999.5; O = known.tess(sec); ob = np.array([O(x) for x in g]).reshape(-1, 3)
    f = nb.integrate(y[:3], y[3:], ep, np.r_[mj, ep], rtol=1e-10); ra, de, D = nb.observe(f, mj, ob); w = known.wcs_of(known.field(sec, cam, ccd)); X, Y = known.sky2pix(w, ra, de)
    return np.interp(t, g, X), np.interp(t, g, Y), float(D.mean())
def clean(Z, xlo, xhi):
    """Z (bins, rows, cols) -> residual R and sigma S of the same shape, for columns xlo..xhi only."""
    C = Z[:, :, xlo:xhi].astype('f4'); nb_, nr, nc = C.shape
    bg = np.median(C, axis=1); bg = median_filter(bg, size=(1, 31), mode='nearest'); C = C - bg[:, None, :]
    R = np.empty_like(C); lo, hi = 36, 72
    for b in range(nb_):
        idx = [i for i in list(range(b - hi, b - lo + 1)) + list(range(b + lo, b + hi + 1)) if 0 <= i < nb_]; R[b] = C[b] - np.median(C[idx], axis=0)
    sp = 1.4826 * np.median(np.abs(R - np.median(R, axis=0)), axis=0); sb = 1.4826 * np.median(np.abs(R - np.median(R, axis=(1, 2), keepdims=True)), axis=(1, 2)); msp, msb = np.median(sp), np.median(sb)
    S = np.maximum(sp[None], 1e-6) * (sb[:, None, None] / msb); S = np.where((sp[None] > 3 * msp) | (sb[:, None, None] > 2.5 * msb), np.inf, S); return R, S, dict(pix_noise=float(msp), bins_dropped=int((sb > 2.5 * msb).sum()), pix_dropped=float((sp > 3 * msp).mean()))
def clean2(Z, t, xlo, xhi, hours=3, NZ=None):
    """The survey's own star subtraction (search/clean.py block(): splines in time plus 16 principal components of the block), on blocks of 128 columns of the strip, in 3 h bins."""
    from search import clean as SC
    k = max(1, int(round(hours / (np.median(np.diff(t)) * 24)))); nbn = len(t) // k; C = Z[:nbn * k, :, xlo:xhi].reshape(nbn, k, Z.shape[1], xhi - xlo).mean(1).astype('f4'); tb = t[:nbn * k].reshape(nbn, k).mean(1)
    tn = (np.sqrt((NZ[:nbn * k].reshape(nbn, k)**2).sum(1)) / k) if NZ is not None else np.r_[0, 1.4826 * np.median(np.abs(np.diff(C, axis=0)), axis=(1, 2))] + 1e-3; R = np.empty_like(C); S = np.empty_like(C); cfg = SC.CFG['slow']
    for x0 in range(0, C.shape[2], 128):
        X = C[:, :, x0:x0 + 128]; r, sg, s = SC.block(X.reshape(nbn, -1).copy(), tb, cfg, tn); sg = np.maximum(sg, .6 * np.percentile(sg, 20)).reshape(X.shape[1:]); r = r.reshape(X.shape); sig = sg[None] * s[:, None, None]
        R[:, :, x0:x0 + 128] = np.clip(r, -5 * sig, 5 * sig); S[:, :, x0:x0 + 128] = np.where(s[:, None, None] > 100, np.inf, sig)
    return R, S, tb, dict(bins_3h=int(nbn), pix_noise=float(np.median(S[np.isfinite(S)])))
def summ(R, S, x, y, sig=.8, h=3):
    """Matched-filter sum along x(b), y(b) (array coordinates). Returns S/N, flux, number of bins used."""
    num = den = 0.; n = 0; nr, nc = R.shape[1:]
    for b in range(len(x)):
        xi, yi = int(round(x[b])), int(round(y[b]))
        if not (h <= xi < nc - h and h <= yi < nr - h): continue
        yy, xx = np.mgrid[yi - h:yi + h + 1, xi - h:xi + h + 1]; w = np.exp(-((xx - x[b])**2 + (yy - y[b])**2) / 2 / sig**2); w /= w.sum(); r = R[b, yi - h:yi + h + 1, xi - h:xi + h + 1]; s = S[b, yi - h:yi + h + 1, xi - h:xi + h + 1]; iv = np.where(np.isfinite(s), 1 / s**2, 0.)
        num += (w * r * iv).sum(); den += (w * w * iv).sum(); n += iv.any()
    return (num / np.sqrt(den) if den > 0 else 0.), (num / den if den > 0 else 0.), n
def run(strip, F, name=''):
    d = np.load(strip); Z = d['cube']; t = d['btjd']; y0 = int(d['y0']); sec, cam, ccd = int(d['sector']), int(d['cam']), int(d['ccd']); X, Y, D = track(F, sec, cam, ccd, t)
    xlo = max(0, int(X.min()) - 190); xhi = min(2048, int(X.max()) + 190)
    if os.environ.get('CLEAN', '2') == '2': R, S, tb, info = clean2(Z, t, xlo, xhi, NZ=(d['noise'] if 'noise' in d.files else None)); X, Y, D = track(F, sec, cam, ccd, tb)
    else: R, S, info = clean(Z, xlo, xhi)
    x, y = X - xlo, Y - y0; sn, fl, n = summ(R, S, x, y)
    nul = []; 
    for dx in range(-160, 161, 4):
        for dy in range(-14, 15, 4):
            if abs(dx) < 8 and abs(dy) < 6: continue
            if (y + dy).min() < 4 or (y + dy).max() > R.shape[1] - 5: continue
            nul.append(summ(R, S, x + dx, y + dy)[0])
    nul = np.array(nul); med, sd = np.median(nul), 1.4826 * np.median(np.abs(nul - np.median(nul))); best = max(((summ(R, S, x + a, y + b)[0], a, b) for a in np.arange(-2, 2.01, .5) for b in np.arange(-2, 2.01, .5)))
    out = dict(name=name, sector=sec, cam=cam, ccd=ccd, x_mid=float(np.median(X)), y_mid=float(np.median(Y)), dist_from_tess=D, bins=int(n), sn_raw=float(sn), flux_e_s=float(fl), null_n=len(nul), null_median=float(med), null_sd=float(sd), null_max=float(nul.max()), sn_local=float((sn - med) / sd), null_as_high=int((nul >= sn).sum()), best_within_2px=dict(sn=float(best[0]), dx=float(best[1]), dy=float(best[2])), **info)
    return out
if __name__ == '__main__':
    o = run(sys.argv[1], json.load(open(sys.argv[2])), sys.argv[3] if len(sys.argv) > 3 else ''); print(json.dumps(o))
