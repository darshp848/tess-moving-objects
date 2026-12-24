"""python3 run_star.py DATADIR ID OUT.json : both orbit versions, main and secondary tests, verdict by RULES.md."""
import json, sys
import orbit, dc
D, sid, out = sys.argv[1:]
d = dc.load(D, sid); N = len(d["t"])
o = orbit.fit(d); W = dc.wide_fit(d, o, dc.EMAX.get(sid, .99))
H = {"scan357": dc.harm(d, (3, 5, 7)), "E_2to7": dc.harm(d, range(2, 8)), "T_357_time": dc.harm(d, (3, 5, 7), True), "no_scan": None}
R = dict(id=sid, transits=N)
for nm, f in (("P", o), ("W", W)):
    r = dict(chi2=round(f["chi2"], 2), red_chi2=round(f["chi2"] / (N - 12), 3), period_yr=round(float(f["P"]), 3), ecc=round(float(f["e"]), 4), Tp=round(float(f["Tp"]), 3))
    for h, X in H.items():
        a, b = dc.compare(d, f["chi2"], X)
        r[h] = dict(single_chi2=round(a[0], 1), single_dBIC=round(a[1], 1), jerk_chi2=round(b[0], 1), jerk_dBIC=round(b[1], 1))
    R[nm] = r
m = lambda q: min(R[q]["scan357"]["single_dBIC"], R[q]["scan357"]["jerk_dBIC"])
R["P_min"], R["W_min"] = m("P"), m("W")
if N < 30 or R["W"]["red_chi2"] > 2: v = "undecided"
elif R["P_min"] >= 10: v = "pass"
elif R["W_min"] <= 0: v = "fail"
else: v = "undecided"
R["verdict"] = v
json.dump(R, open(out, "w"), indent=1); print(json.dumps(R))
