"""python3 pairfit.py DATADIR ID OUT.json [NSTART] : extra check added after the verdicts were known (not in the first rules).
Fits the plain pair model of fakes.py itself (separation vector, its straight motion, brightness ratio: 5 numbers,
plus the 5 of a single star) to the real data and compares it with the orbit (12 numbers) by the same BIC score."""
import json, sys
import numpy as np
from scipy.optimize import least_squares
import orbit, dc, fakes


def fit_pair(d, n, rng, tmax=1e9):
    w, y, B = 1 / d["s"], d["y"], orbit.base(d); S, C, t = np.sin(d["psi"]), np.cos(d["psi"]), d["t"]
    Q, _ = np.linalg.qr(B * w[:, None]); yw = y * w

    def res(q):
        r = yw - w * fakes.shift((q[0] + q[2] * t) * S + (q[1] + q[3] * t) * C, np.exp(q[4]))
        return r - Q @ (Q.T @ r)

    st = []
    for _ in range(n * 40):
        rho, th = np.exp(rng.uniform(np.log(20), np.log(600))), rng.uniform(0, 2 * np.pi); v = rng.normal(0, 1, 2) * rng.choice([0, 3, 15])
        q = np.array([rho * np.sin(th), rho * np.cos(th), v[0], v[1], np.log(rng.uniform(.02, 1))]); st.append((np.sum(res(q) ** 2), tuple(q)))
    st.sort(); best = (np.inf, None)
    for c, q in st[:n]:
        r = least_squares(res, q, x_scale=[10, 10, 2, 2, .2], diff_step=1e-4, max_nfev=60,
                          bounds=([-1500, -1500, -200, -200, np.log(1e-3)], [1500, 1500, 200, 200, 0.0001]))
        if 2 * r.cost < best[0]: best = (2 * r.cost, r.x)
    return best


if __name__ == "__main__":
    D, sid, out = sys.argv[1:4]; n = int(sys.argv[4]) if len(sys.argv) > 4 else 40
    d = dc.load(D, sid); o = orbit.fit(d); N = len(d["t"]); c, q = fit_pair(d, n, np.random.default_rng(3)); k = max(1, o["chi2"] / (N - 12))
    # self-check: a fake pair with this star's errors must be fitted back to chi2 per degree of freedom near 1
    rng = np.random.default_rng(5); S, C, t = np.sin(d["psi"]), np.cos(d["psi"]), d["t"]
    f = dict(d, y=fakes.shift((120 + 4 * t) * S + (-60 + 6 * t) * C, .4) + rng.normal(0, d["s"])); cs, _ = fit_pair(f, n, rng)
    R = dict(id=sid, orbit_chi2=round(o["chi2"], 1), pair_chi2=round(c, 1), pair_red_chi2=round(c / (N - 10), 2), orbit_better_by_BIC=round((c - o["chi2"]) / k - 2 * np.log(N), 1),
             sep_mas=round(float(np.hypot(q[0], q[1])), 1), motion_mas_yr=round(float(np.hypot(q[2], q[3])), 1), ratio=round(float(np.exp(q[4])), 4), selfcheck_red_chi2=round(cs / (N - 10), 2))
    json.dump(R, open(out, "w"), indent=1); print(json.dumps(R))
