"""Could the wobble be a partly resolved pair? Such shifts depend on scan angle, not time.
Compares the best orbit with a single star, and with acceleration + jerk, each given six extra
scan-angle terms (sin and cos of 3, 5 and 7 psi). Usage: python3 scan_test.py in"""
import csv, json, sys
import numpy as np
import orbit

csv.field_size_limit(10**8)
d = orbit.reduce_epochs(list(csv.DictReader(open(sys.argv[1] + "/EPOCH_ASTROMETRY.csv"))))
w, N = 1 / d["s"], len(d["t"])
o = orbit.fit(d)
k = max(1.0, o["chi2"] / (N - 12))
H = np.array([g(m * d["psi"]) for m in (3, 5, 7) for g in (np.sin, np.cos)]).T
out = {"transits": N, "orbit_chi2": round(o["chi2"], 1)}
for name, order, npar in (("single_plus_scan", 1, 11), ("jerk_plus_scan", 3, 15)):
    c = orbit.lsq(np.hstack([orbit.base(d, order), H]), d["y"], w)[1]
    out[name] = {"chi2": round(c, 1), "orbit_better_by_BIC": round((c - o["chi2"]) / k - (12 - npar) * np.log(N), 1)}
json.dump(out, open("scan_test.json", "w"), indent=1)
print(out)
