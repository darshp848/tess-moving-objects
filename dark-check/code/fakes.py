"""python3 fakes.py DATADIR OUTDIR ID NSINGLE NPAIR NDARK SEED : fake data at the star's real times, angles and errors.
Pair model: along-scan star image = Gaussian of width SIG; the position is the highest point of
g(x) + f g(x - u), g of width sqrt(2) SIG (match of a star shape with the image of both stars),
u = separation along the scan. Position errors are measured from the brighter star."""
import json, os, sys
import numpy as np
import orbit, dc

SIG = float(os.environ.get("SIG", 45.0))  # mas
X = np.linspace(-0.3, 1.02, 1200)


def shift(u, f):
    """Shift (mas) of the measured position from the bright star, for along-scan separations u."""
    a = np.abs(u)[:, None]; x = X * a; s2 = 4 * SIG**2
    y = np.exp(-x**2 / s2) + f * np.exp(-(x - a)**2 / s2)
    i = np.argmax(y, axis=1); r = np.arange(len(u)); j = np.clip(i, 1, len(X) - 2)
    a0, b, c = y[r, j - 1], y[r, j], y[r, j + 1]; den = a0 - 2 * b + c     # parabola through the peak
    off = np.where(np.abs(den) > 0, .5 * (a0 - c) / np.where(den == 0, 1, den), 0)
    return np.sign(u) * (X[j] + np.clip(off, -1, 1) * (X[1] - X[0])) * np.abs(u)


def evaluate(d):
    o = orbit.fit(d); N = len(d["t"]); r = dict(red=o["chi2"] / (N - 12))
    for nm, H in (("main", dc.harm(d, (3, 5, 7))), ("E", dc.harm(d, range(2, 8))), ("T", dc.harm(d, (3, 5, 7), True)), ("plain", None)):
        a, b = dc.compare(d, o["chi2"], H); r[nm] = min(a[1], b[1]); r[nm + "_jerk"] = b[1]
    r["single_red"] = orbit.lsq(orbit.base(d), d["y"], 1 / d["s"])[1] / (N - 5)
    return r


def main(D, out, sid, ns, np_, nd, seed):
    ns, np_, nd = int(ns), int(np_), int(nd)
    d0 = dc.load(D, sid); o = orbit.fit(d0); W = dc.wide_fit(d0, o, dc.EMAX.get(sid, .99)); N = len(d0["t"])
    s = d0["s"] * np.sqrt(max(1, W["chi2"] / (N - 12))); plx = W["lin"][2]
    rng = np.random.default_rng([int(seed), int(sid) % 2**31]); S, C, t = np.sin(d0["psi"]), np.cos(d0["psi"]), d0["t"]
    track = orbit.base(d0) @ W["lin"][:5]; orb = orbit.orbit_cols(d0, W["P"], W["e"], W["Tp"]) @ W["lin"][5:9]
    jobs = ["single"] * ns + ["pair_still", "pair_slow", "pair_fast"] * np_ + ["dark"] * nd
    with open(f"{out}/{sid}_{seed}.jsonl", "w") as fh:
        for n, kind in enumerate(jobs):
            y, p = track.copy(), {}
            if kind == "dark": y = y + orb
            if kind.startswith("pair"):
                rho, f, th = np.exp(rng.uniform(np.log(20), np.log(600))), np.exp(rng.uniform(np.log(.02), 0)), rng.uniform(0, 2 * np.pi)
                v = 0.0
                if kind == "pair_fast": v = rng.uniform(5, 30)
                if kind == "pair_slow":   # up to circular speed for 1.2 Msun at the projected separation
                    a = rho / max(plx, .2); v = 2 * np.pi * np.sqrt(1.2 / a) * max(plx, .2) * rng.uniform(.2, 1)
                va = rng.uniform(0, 2 * np.pi)
                u = (rho * np.sin(th) + v * np.sin(va) * t) * S + (rho * np.cos(th) + v * np.cos(va) * t) * C
                y = y + shift(u, f); p = dict(rho=rho, f=f, v=v)
            d = dict(d0, y=y + rng.normal(0, s), s=s)
            fh.write(json.dumps(dict(kind=kind, **p, **evaluate(d)), default=float) + "\n")
            if n % 25 == 0: fh.flush(); print(sid, n, len(jobs), flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
