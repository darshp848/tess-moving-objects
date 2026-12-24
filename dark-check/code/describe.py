"""python3 describe.py DATADIR results.json : how much of the noise-free shift of a still pair is left after each set of angle terms.
Median over 300 random pairs per star of rms(left over) / rms(left over by a plain single star), by separation."""
import json, sys
import numpy as np
import orbit, dc, fakes
rng = np.random.default_rng(1); T = {"3,5,7": (3, 5, 7), "2 to 7": range(2, 8), "3,5,7,9,11": (3, 5, 7, 9, 11)}; L = {}
for sid in dc.SIX:
    d = dc.load(sys.argv[1], sid); w = np.ones(len(d["t"]))
    for _ in range(300):
        rho, f, th = np.exp(rng.uniform(np.log(20), np.log(600))), np.exp(rng.uniform(np.log(.02), 0)), rng.uniform(0, 2 * np.pi)
        y = fakes.shift(rho * np.cos(d["psi"] - th), f); c0 = orbit.lsq(orbit.base(d), y, w)[1]
        b = next(k for k in (50, 100, 200, 600) if rho <= k)
        for n, m in T.items(): L.setdefault(f"up to {b} mas", {}).setdefault(n, []).append(np.sqrt(orbit.lsq(np.hstack([orbit.base(d), dc.harm(d, m)]), y, w)[1] / c0))
R = {b: {n: round(float(np.median(v)), 3) for n, v in x.items()} for b, x in L.items()}
r = json.load(open(sys.argv[2])); r["left_over_share_of_pair_shift"] = R; json.dump(r, open(sys.argv[2], "w"), indent=1); print(R)
