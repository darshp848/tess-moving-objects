"""Recovery of synthetic objects through all steps and rules. usage: completeness.py INJECTION.npz OBJECTS.npz NOBJ OUT.csv"""
import sys, os, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import judge as J
z = np.load(sys.argv[1]); N = int(sys.argv[3]); ob = dict(zip(z["tid"].tolist(), z["obj"].tolist())); R = np.load(sys.argv[2], allow_pickle=True)["obj"]; Q = np.load(sys.argv[2].replace(".npz", ".vs.npy")); hit = np.zeros(N, bool); foll = np.zeros(N, bool); free = np.zeros(N, bool); why = {}; imp = real = nodist = 0
for r, vs in zip(R, Q):
    i = np.array([ob.get(int(t), -1) for t in r["tid"]]); u, c = np.unique(i, return_counts=True); k = u[c.argmax()]
    if k < 0: real += 1; continue
    q = J.rules(r); q["vscore"] = not vs < 25; foll[k] = True; imp += c.max() < len(i)
    if all(v for a, v in q.items() if a != "r"): nodist += 1
    if all(v for a, v in q.items() if a != "loo"): free[k] = True
    if all(q.values()): hit[k] = True
    else:
        for a, v in q.items():
            if not v: why[a] = why.get(a, 0)+1
t = pd.DataFrame({k[6:]: z[k][:N] for k in z.files if k.startswith("truth_") and z[k].ndim == 1}); t["found"] = hit; t["followed"] = foll; t["found_without_rule3"] = free; t.to_csv(sys.argv[4], index=False)
print("followed", foll.sum(), "found", hit.sum(), "of", N, "| links with a foreign row", imp, "| real objects among them", real, "| failed rules", why)
G = [18.5, 19, 19.5, 20, 20.2, 20.4, 20.6, 20.8, 21]; D = [5.5, 7, 10, 15, 22, 30]; g = pd.cut(t.G_mean, G); ins = (t.r_mid >= 5.6) & (t.r_mid <= 29.5)
print(t[ins].groupby([g, pd.cut(t.r_mid, D)], observed=False).found.agg(["sum", "size"]).apply(lambda r: f"{r['sum']:.0f}/{r['size']:.0f}", axis=1).unstack().to_string())
for nm, k in (("all", ins), ("|b| over 15", ins & (t.gal_lat.abs() > 15)), ("|b| under 15, over 60 deg from centre", ins & (t.gal_lat.abs() <= 15) & (t.gal_cen > 60)), ("|b| under 15, within 60 deg of centre", ins & (t.gal_lat.abs() <= 15) & (t.gal_cen <= 60)), ("|ecl lat| over 30", ins & (t.ecl_lat.abs() > 30)), ("e over 0.7", ins & (t.e > 0.7))):
    q = t[k].groupby(g, observed=False).found.agg(["sum", "size"]); print(f"{nm:40s}", " ".join(f"{a:.0f}/{b:.0f}={a/max(b,1):.2f}" for a, b in q.values))
print("without rule 3 (left-out visits):"); q = t[ins].groupby(g, observed=False).found_without_rule3.agg(["sum", "size"]); print(f"{'all':40s}", " ".join(f"{a:.0f}/{b:.0f}={a/max(b,1):.2f}" for a, b in q.values))
m = t[ins & ~t.found_without_rule3 & (t.G_mean < 20.2)]; print(m[["r_mid", "e", "G_mean", "n_transit", "n_det", "n_visit", "n_visit2", "gal_lat", "followed"]].round(2).to_string())
