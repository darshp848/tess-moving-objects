"""python3 rates.py FAKEDIR results.json [key] : pass rates of the fakes with Wilson 95 percent ranges; written into results.json."""
import glob, json, os, sys
import numpy as np


def wil(k, n, z=1.96):
    if n == 0: return dict(k=0, n=0)
    p = k / n; c = (p + z*z/2/n) / (1 + z*z/n); h = z * np.sqrt(p*(1-p)/n + z*z/4/n/n) / (1 + z*z/n)
    return dict(k=int(k), n=int(n), pct=round(100*p, 2), lo=round(100*float(max(0, c-h)), 2), hi=round(100*float(min(1, c+h)), 2))


R = {}
for f in glob.glob(sys.argv[1] + "/*.jsonl"):
    R.setdefault(os.path.basename(f).split("_")[0], []).extend(json.loads(x) for x in open(f) if x.endswith("}\n"))
R["all"] = [x for v in list(R.values()) for x in v]
out = {}
for sid, v in R.items():
    out[sid] = {}
    for kind in ("single", "pair_still", "pair_slow", "pair_fast", "pair_all", "dark"):
        a = [x for x in v if x["kind"] == kind or (kind == "pair_all" and x["kind"].startswith("pair"))]
        r = {}
        for t in ("main", "E", "T"):
            ok = lambda s: wil(sum(x[t] >= 10 for x in s), len(s))
            I = [x for x in a if x["plain_jerk"] >= 10]; G = [x for x in I if x["red"] < 1.5]
            r[t] = dict(all=ok(a), interesting=ok(I), interesting_good_fit=ok(G),
                        pass_interesting_good_of_all=wil(sum(x[t] >= 10 for x in G), len(a)))
        # strength: do any fakes look like the six stars (>= 90 against scan models, good fit, beats plain models)?
        r["score_ge_90_good_fit_of_all"] = wil(sum(min(x["main"], x["plain"]) >= 90 and x["red"] < 1.5 for x in a), len(a))
        r["score_ge_90_any_fit_of_all"] = wil(sum(x["main"] >= 90 for x in a), len(a))
        r["max_main"] = round(max([x["main"] for x in a], default=0), 1)
        out[sid][kind] = r
# where in separation and ratio do pairs pass
P = [x for x in R["all"] if x["kind"].startswith("pair")]; grid = []
for a, b in ((20, 50), (50, 100), (100, 200), (200, 600)):
    for c, e in ((.02, .1), (.1, .4), (.4, 1.01)):
        z = [x for x in P if a <= x["rho"] < b and c <= x["f"] < e]
        grid.append(dict(sep=[a, b], ratio=[c, e], n=len(z), interesting=sum(x["plain_jerk"] >= 10 for x in z), interesting_pass=wil(sum(x["main"] >= 10 and x["plain_jerk"] >= 10 for x in z), len(z)),
                         interesting_good_fit_pass=wil(sum(x["main"] >= 10 and x["plain_jerk"] >= 10 and x["red"] < 1.5 for x in z), len(z)), max_main=round(max([x["main"] for x in z], default=0), 1)))
res = json.load(open(sys.argv[2])); reach = {}
for r in res["six_stars"]:      # fakes with this star's own times and errors that do as well as the star itself
    z = [x for x in R.get(r["id"], [])]; g = {}
    for kind in ("single", "pair", "dark"):
        a = [x for x in z if x["kind"].startswith(kind)]
        lim = max(1.5, r["P"]["red_chi2"])
        g[kind] = dict(reach_score_and_good_fit=wil(sum(x["main"] >= r["P_min"] and x["plain"] >= 10 and x["red"] <= lim for x in a), len(a)), reach_score=wil(sum(x["main"] >= r["P_min"] and x["plain"] >= 10 for x in a), len(a)))
    reach[r["id"]] = g
key = sys.argv[3] if len(sys.argv) > 3 else "fakes"
res[key] = dict(rates=out, pair_grid=grid, reach_own_score=reach); json.dump(res, open(sys.argv[2], "w"), indent=1)
for k in ("single", "pair_still", "pair_slow", "pair_fast", "pair_all", "dark"):
    a = out["all"][k]; print(k, {t: {n: tuple(m.values()) for n, m in a[t].items()} for t in ("main", "E", "T")}, a["score_ge_90_good_fit_of_all"], a["score_ge_90_any_fit_of_all"], a["max_main"])
for i, g in reach.items(): print(i, {k: {n: tuple(v.values()) for n, v in m.items()} for k, m in g.items()})
for g in grid: print(g["sep"], g["ratio"], g["n"], g["interesting"], tuple(g["interesting_pass"].values()), tuple(g["interesting_good_fit_pass"].values()), g["max_main"])
