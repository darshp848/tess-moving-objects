"""Pixel tracks of ALL catalogued asteroids on a CCD down to vmax (known.py gives curved tracks only to V 19), and how much
their light adds to a searched track."""
import search, json, sys, numpy as np
from pathlib import Path
from search import known, geom
from search.known import GMS, CLIGHT


def tracks(s, c, k, t, vmax=21.5):
    """t: BTJD bin times. Returns V (n), X (n, T), Y (n, T), px/day. Two-body motion from the sector's reference epoch."""
    T0 = known.mids()[s]; o = known.load_orbits(); S = np.asarray(known.states(s)); O = known.tess(s); w = known.wcs_of(known.field(s, c, k)); sp, sv = [z[0] for z in known.sun_state(T0)]
    P = S[:3].astype(float) - sp[:, None]; ob = O(T0 - 2457000) - sp; D = P - ob[:, None]; d = np.sqrt((D**2).sum(0)); r = np.sqrt((P**2).sum(0)); V = known.vmag(o['H'], o['G'], o['kind'], r, d, np.linalg.norm(ob)); ra0, de0 = w.all_pix2world(1023.5, 1023.5, 0); n0 = known.sky2unit(float(ra0), float(de0))
    q = np.where((V < vmax) & ((D * n0[:, None]).sum(0) / d > np.cos(np.deg2rad(22))))[0]; P, v, V = P[:, q], S[3:, q].astype(float) - sv[:, None], V[q]; r0 = np.sqrt((P**2).sum(0)); u = GMS / r0**3; a = (P * v).sum(0) / r0**2; b = (v * v).sum(0) / r0**2 - u; te = np.unique(np.r_[np.arange(t[0] - .3, t[-1] + .3, .5), t[-1] + .3]); X = np.empty((len(q), len(te))); Y = X.copy(); lt = d[q] / CLIGHT
    for i, x in enumerate(te):
        so = known.sun_state(x + 2457000)[0][0]; obs = O(x) - so; tau = x - (T0 - 2457000) - lt
        for _ in range(2):
            f = 1 - u * tau**2 / 2 + u * a * tau**3 / 2 + (u * u + 3 * u * (b - 5 * a * a)) * tau**4 / 24; g = tau - u * tau**3 / 6 + u * a * tau**4 / 4; E = f * P + g * v - obs[:, None]; tau = x - (T0 - 2457000) - np.sqrt((E**2).sum(0)) / CLIGHT
        ra, de = known.unit2sky(E / np.sqrt((E**2).sum(0))); X[:, i], Y[:, i] = known.sky2pix(w, ra, de)
    ok = ((X > -20) & (X < 2068) & (Y > -20) & (Y < 2068)).any(1); X, Y, V, q = X[ok], Y[ok], V[ok], q[ok]; I = lambda A: np.stack([np.interp(t, te, z) for z in A]) if len(A) else np.empty((0, len(t))); sp = np.nanmedian(np.hypot(np.diff(X, axis=1), np.diff(Y, axis=1)), 1) / .5
    return V, I(X), I(Y), sp, q


def load(Q, V, X, Y, speed, W, hours=1., sig=1.35):
    """z added by asteroids to the paths Q (m, T, 2): sum over bins of weight x flux x overlap. W: weight per bin of the paths (m, T),
    in 1/(e/s)^2. sig: width of the matched-filter response, widened by the motion inside a bin. Keep-out handled by the caller."""
    F = 10 ** (-.4 * (V - .65 - 20.44)); out = np.zeros(len(Q))
    for i in range(len(Q)):
        dx, dy = X - Q[i, :, 0], Y - Q[i, :, 1]; k = np.where((np.hypot(dx, dy) < 7).any(1))[0]
        if not len(k): continue
        sm = np.sqrt(sig**2 + (speed[k] * hours / 24)**2 / 24)[:, None]; a = np.nan_to_num(sig / sm * np.exp(-(dx[k]**2 + dy[k]**2) / 2 / sm**2)); out[i] = (F[k] * (a * W[i]).sum(1)).sum() / np.sqrt(max(W[i].sum(), 1e-9))
    return out


if __name__ == '__main__':       # check against the JPL-based tracks of known.py
    s, c, k = map(int, sys.argv[1:4]); K = known.load_known(s, c, k); f = known.field(s, c, k); t = np.linspace(f['t0'], f['t1'], 60); V, X, Y, sp, q = tracks(s, c, k, t); import collections
    print('asteroids on the chip to V 21.5:', len(V), 'by V', {v: int(((V >= v - 1) & (V < v)).sum()) for v in (17, 18, 19, 20, 21, 22)}, 'median speed', np.median(sp).round(1)); e = []
    for o in K:
        if o['V'] < 19 and o['rate_px_day'] > 20 and len(o.get('track', [])) > 5:
            tr = np.array(o['track'], float); x, y = np.interp(t, tr[:, 0], tr[:, 1], np.nan, np.nan), np.interp(t, tr[:, 0], tr[:, 2], np.nan, np.nan); e.append(np.nanmin(np.nanmax(np.hypot(X - x, Y - y), axis=1)))
    print('largest distance from the JPL track, px: median %.2f, 90%% %.2f, n %d' % (np.median(e), np.percentile(e, 90), len(e)))
