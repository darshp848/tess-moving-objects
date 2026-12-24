"""Shared pieces for the blended-star test. orbit.py is reused unchanged from
github.com/macrogrants/skydex, findings/code/gaia-dr4-*-dark-companion/ (MIT licence)."""
import csv, os
import numpy as np
from scipy.optimize import least_squares
import orbit

csv.field_size_limit(10**8)
SIX = ["1627721240008525184", "2063403654534294784", "2769988000201399168",
       "3613605854438077568", "4557113343632888704", "6101159755902291968"]
EMAX = {"3613605854438077568": 0.998}


def load(D, sid):
    with open(os.path.join(D, sid, "EPOCH_ASTROMETRY.csv")) as f:
        return orbit.reduce_epochs(list(csv.DictReader(f)))


def harm(d, ms, timed=False):
    H = np.array([g(m * d["psi"]) for m in ms for g in (np.sin, np.cos)]).T
    return np.hstack([H, H * d["t"][:, None]]) if timed else H


def compare(d, chi2, H):
    """BIC differences (single + H, jerk + H) minus orbit; same formula as scan_test.py."""
    w, N, nh = 1 / d["s"], len(d["t"]), (0 if H is None else H.shape[1])
    k = max(1.0, chi2 / (N - 12)); out = []
    for order in (1, 3):
        A = orbit.base(d, order)
        A = A if H is None else np.hstack([A, H])
        c = orbit.lsq(A, d["y"], w)[1]
        out.append((c, (c - chi2) / k - (12 - (3 + 2 * order + nh)) * np.log(N)))
    return out


def wide_fit(d, o, emax=0.99, pmax=300., nstart=14):
    """Orbit with period to pmax and eccentricity to emax. The capped solution o is always a start."""
    w, y, B0 = 1 / d["s"], d["y"], orbit.base(d)

    def res(q):
        A = np.hstack([B0, orbit.orbit_cols(d, np.exp(q[0]), q[1], q[2])])
        return (y - A @ orbit.lsq(A, y, w)[0]) * w

    tr = [(float(np.sum(res((np.log(P), e, T)) ** 2)), P, e, T) for P in (8, 15, 30, 80, 200)
          for e in (.5, .75, .9, .97) for T in np.arange(-3.6, 3.6, .1)]
    tr.sort()
    starts, seen = [(o["P"], o["e"], o["Tp"])], {}
    for c, P, e, T in tr:                      # at most two starts per (P, e) cell
        if seen.get((P, e), 0) < 2:
            seen[(P, e)] = seen.get((P, e), 0) + 1; starts.append((P, e, T))
        if len(starts) > nstart: break
    best = (o["chi2"], o["P"], o["e"], o["Tp"])
    for P, e, T in starts:
        r = least_squares(res, [np.log(P), min(e, emax - 1e-4), T], x_scale=[.05, .03, .05], max_nfev=200,
                          bounds=([np.log(.02), 0, -np.inf], [np.log(pmax), emax, np.inf]))
        if 2 * r.cost < best[0]:
            best = (2 * r.cost, float(np.exp(r.x[0])), float(r.x[1]), float(r.x[2]))
    c, P, e, T = best
    p, c2 = orbit.lsq(np.hstack([B0, orbit.orbit_cols(d, P, e, T)]), y, w)
    return dict(chi2=c2, P=P, e=e, Tp=T, lin=p)
