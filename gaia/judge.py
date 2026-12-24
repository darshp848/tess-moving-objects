"""Apply the rules of PROTOCOL-GAIA.md (entries 2 and 5) to the objects of extend.py.
usage: judge.py OUT.npz TAGS.parquet [reveal]   counts only, tagged objects named; untagged are listed only with "reveal"."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geom as M
VMIN, NMIN, ARC, CHI, SCORE, LOO, RLO, RHI = 5, 8, 60., 1.8, 30., 4.5, 5.5, 30.
def rmid(r):
    """Barycentric distance at the middle of the arc."""
    s = r["s"]; g = np.array(M.grav(s[:3].copy(), s[3:].copy(), float(r["T"].mean()-r["epoch"]))); return np.linalg.norm(s[:3]+s[3:]*(r["T"].mean()-r["epoch"])+g)
def rules(r):
    n = len(r["tid"]); l = r["loo"]; return dict(visits=r["vis"][-1]+1 >= VMIN, rows=n >= NMIN, arc=np.ptp(r["T"]) >= ARC, chi=r["chi"]/(2*n-6) < CHI, score=r["score"] >= SCORE, loo=l[:, 1].max() < LOO, r=RLO <= rmid(r) <= RHI, bound=r["el"][0] > 0)
def tags(f):
    import pandas as pd
    S = pd.read_parquet(f, columns=["transit_id", "number_mp", "denomination"]); S = S[S.number_mp > 0]; return pd.Series((S.denomination.fillna("")+"/"+S.number_mp.astype(int).astype(str)).values, index=S.transit_id.values)
def main():
    z = np.load(sys.argv[1], allow_pickle=True)["obj"]; S = tags(sys.argv[2]); reveal = len(sys.argv) > 3; A = []; F = {}; near = 0
    for r in z:
        q = rules(r)
        for k, v in q.items(): F[k] = F.get(k, 0)+(not v)
        near += all(v for k, v in q.items() if k != "r"); x = S.reindex(r["tid"]).dropna(); r["names"] = x.value_counts().to_dict(); r["ok"] = all(q.values()); r["rm"] = rmid(r); r["fail"] = [k for k, v in q.items() if not v]; A.append(r)
    ok = [r for r in A if r["ok"]]; print(len(z), "objects; failing each rule:", F, "| pass all but distance:", near, "| accepted:", len(ok))
    al = [r for r in A if set(r["fail"]) <= {"r"}]; m = [r for r in al if len(r["names"]) > 1]; print("pass all but distance: with a tag", sum(bool(r["names"]) for r in al), "with tags of two objects", len(m), "without", sum(not r["names"] for r in al), "| accepted without a tag", sum(not r["names"] for r in ok))
    for r in sorted(ok, key=lambda r: r["rm"]):
        if not r["names"] and not reveal: continue
        nm = max(r["names"], key=r["names"].get) if r["names"] else "NO TAG"; n = len(r["tid"]); print(f"{nm:24s} tag {sum(r['names'].values()):3d}/{n:3d} visits {r['vis'][-1]+1:2d} arc {np.ptp(r['T']):5.0f} r {r['rm']:6.2f} a {r['el'][0]:7.2f} e {r['el'][1]:.3f} i {r['el'][2]:5.1f} G {r['g'].mean():.2f} chi {r['chi']/(2*n-6):.2f} score {r['score']:.0f} loo {r['loo'][:,1].max():.1f}")
if __name__ == "__main__": main()
