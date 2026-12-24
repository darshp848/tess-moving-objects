"""Known objects found and missed, against session C's list. usage: knownrec.py TABLE.csv COUNTS.csv OUT.csv"""
import sys, re, pandas as pd, numpy as np
w = pd.read_csv(sys.argv[1]); c = pd.read_csv(sys.argv[2]); key = lambda s: re.sub(r"\s+", " ", str(s)).strip()
ok = w[w.fails.isna() | (w.fails == "r")]; num = lambda s: re.match(r"\s*(\d+) ", str(s)+" ")
F = {key(x) for x in ok.jpl_name.dropna()}; T = {int(t.split("/")[-1]) for t in ok.gaia_tag.dropna() if not t.startswith(("C/", "P/"))}; al = {key(x) for x in w.jpl_name.dropna()}
def hit(n):
    m = num(n); return key(n) in F or (m is not None and int(m[1]) in T and not str(n).strip().startswith(("C/", "P/")))
c["found"] = [hit(n) for n in c.full_name]; c["followed"] = [key(n) in al for n in c.full_name]; c["G_est"] = c.V_med-0.09; c = c[(c.orbit_ok_frac > .9) & (c.r_max >= 5.5) & (c.r_min <= 30)]; c.to_csv(sys.argv[3], index=False)
B = [0, 19, 19.5, 20, 20.25, 20.5, 20.75, 21, 21.5]; c["Gbin"] = pd.cut(c.G_est, B)
for nm, k in (("distant (not Trojan, not comet)", c.kind == "distant"), ("Trojans reaching 5.5 au", c.kind == "trojan"), ("comets", c.kind == "comet")):
    q = c[k].groupby("Gbin", observed=False).found.agg(["size", "sum"]); print(nm, "| ".join(f"{b.left}-{b.right}: {r['sum']}/{r['size']}" for b, r in q.iterrows()))
m = c[(c.kind == "distant") & ~c.found & (c.G_est < 20.5)]; print("distant, G < 20.5, missed:"); print(m[["full_name", "G_est", "r_min", "r_max", "transits_expected", "detected", "visits", "visits_ge2", "followed"]].sort_values("G_est").to_string())
