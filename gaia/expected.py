"""For each followed object: how many crossings of Gaia's fields fall inside its arc (scan law, log gaps out), and how many
have a detection in the link. A real object has most of them; a chance link has few. usage: expected.py DIR OBJECTS.npz TABLE.csv"""
import sys, os, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import inject as I, geom as M
def main(D, f, o):
    z = np.load(f, allow_pickle=True)["obj"]; w = pd.read_csv(o); pl = I.Planets(D); sc = I.Scan(D); gp = I.gaps(D); N = []; H = []
    for r in z:
        O = I.Orbits(r["s"][None], int(round((r["epoch"]+M.T0-pl.t[0])/2)), pl); t = I.transits(O, 0, sc); ob = (t >> 17)*2.048e-4; k = np.searchsorted(gp[:, 0], ob)-1; T = M.tid_time(t[ob >= gp[k, 1]])
        T = T[(T >= r["T"].min()-1e-3) & (T <= r["T"].max()+1e-3)]; N.append(len(T)); H.append(sum(len(T) > 0 and np.min(abs(T-x))*86400 < 3 for x in r["T"]))
    w["expected_in_arc"] = N; w["found_at_crossings"] = H; w.to_csv(o, index=False); w["share"] = w.found_at_crossings/np.maximum(1, w.expected_in_arc)
    known = w.jpl_name.notna(); un = w.jpl_name.isna() & w.gaia_tag.isna(); ok = w.fails.isna() | (w.fails == "r")
    for nm, k in (("pass all rules but distance", ok), ("  of these G > 20.3", ok & (w.G > 20.3)), ("unnamed links", un)): print(nm, k.sum(), "share found, percentiles 1 5 50 95 99:", np.percentile(w[k].share, [1, 5, 50, 95, 99]).round(2))
    print(w[un].sort_values("share", ascending=False)[["detections", "visits", "arc_d", "r_mid", "G", "chi2_dof", "score", "expected_in_arc", "found_at_crossings", "fails"]].head(12).to_string())
if __name__ == "__main__": main(*sys.argv[1:4])
