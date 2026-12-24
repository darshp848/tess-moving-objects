"""Write results as CSV: one line for each followed object with the rules it fails, its known name and its orbit.
usage: table.py DIR OBJECTS.npz OUT.csv"""
import sys, os, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geom as M, extend as E, judge as J, link as L, known as K
D, f, o = sys.argv[1:4]; Z = np.load(D+"/known.npz", allow_pickle=True); X, V, name, info = Z["X"], Z["V"], Z["name"], Z["info"]; S = J.tags(D+"/sso/all.parquet"); d = L.Det(D, 0, "idx"); W = []
for r in np.load(f, allow_pickle=True)["obj"]:
    q = J.rules(r); n = len(r["tid"]); i = np.unique(np.linspace(0, n-1, 4).astype(int)); R = d.rows(r["tid"][i]); U = np.empty((len(i), 3))
    for k, x in enumerate(R): L.row(d.X[0], d.X[1], d.n0, x, d.rt, U[k])
    a = K.off(X, V, r["T"][i], M.gaia_pos(r["T"][i]), U); b = int(np.argmin(a)); t = S.reindex(r["tid"]).dropna().value_counts(); u0 = M.radec(U[len(i)//2])
    W.append(dict(jpl_name=name[b].strip() if a[b] < 120 else "", jpl_offset_arcsec=round(float(a[b]), 1), gaia_tag=t.index[0] if len(t) else "", tagged=int(t.iloc[0]) if len(t) else 0, other_tags=int(t.iloc[1:].sum()) if len(t) else 0, detections=n, visits=int(r["vis"][-1]+1), arc_d=round(float(np.ptp(r["T"]))), r_mid=round(float(J.rmid(r)), 3), a=round(float(r["el"][0]), 3), e=round(float(r["el"][1]), 4), i=round(float(r["el"][2]), 2), G=round(float(r["g"].mean()), 2), chi2_dof=round(float(r["chi"]/(2*n-6)), 2), score=round(float(r["score"]), 1), loo_max=round(float(r["loo"][:, 1].max()), 2), fails=" ".join(k for k, v in q.items() if not v), day_first=round(float(r["T"].min()), 3), day_last=round(float(r["T"].max()), 3), ra_mid=round(float(u0[0]), 4), dec_mid=round(float(u0[1]), 4), first_obs=str(info[b][3]) if a[b] < 120 else ""))
w = pd.DataFrame(W); w.to_csv(o, index=False); k = (w.jpl_name == "") & (w.gaia_tag == ""); print(len(w), "followed;", (w.fails == "").sum(), "accepted; neither JPL match nor tag:", k.sum()); print("their failures:", w[k].fails.value_counts().head(12).to_dict()); print("unnamed by visits:", w[k].visits.value_counts().sort_index().to_dict())
q = k & (w.chi2_dof < 1.8) & (w.loo_max < 4.5) & (w.score >= 12); print("unnamed with chi2 and left-out visits in order and score 12 or more:", q.sum()); print(w[q][["detections", "visits", "arc_d", "r_mid", "a", "e", "i", "G", "chi2_dof", "score", "loo_max", "fails"]].to_string())
