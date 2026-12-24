"""Score by visits: only the first row of each added visit counts (session C's proposal). A link is built up again from two
visits with two or more rows each; the other visits are added nearest in time first; each gives ln(1/expected chance rows in
its error ellipse at that moment), not below zero. The best of three starts is taken.
usage: visitscore.py DIR OBJECTS.npz TABLE.csv [PHASE] [all]     default: only objects passing all rules but distance"""
import sys, os, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geom as M, link as L, extend as E, judge as J
from cells import NXC, OFC, NC, cellof
STOP = float(os.environ.get("STOP", 1e9))     # stop counting here, to save time
XX, VV = np.empty((7, E.NN, 3)), np.empty((7, E.NN, 3))
def dens(d, i):
    y, k = (d.X[0], i) if i < d.n0 else (d.X[1], i-d.n0); x = d.X[0]; b = np.searchsorted(y[4], k, side="right")-1; c = cellof(float(y[1][k]), float(y[2][k]), NXC, OFC)
    a = L.findcell(x, x[4][b], x[4][b+1], c, NXC, OFC); e = L.findcell(x, x[4][b], x[4][b+1], c+1, NXC, OFC); return max(e-a, 1)/(900.*900.)
def one(d, r):
    R = d.rows(r["tid"]); n = len(R); T = r["T"]; vis = r["vis"]; U = np.empty((n, 3)); GG = np.empty((n, 3)); u = np.empty(3)
    for i in range(n): L.row(d.X[0], d.X[1], d.n0, R[i], d.rt, u); U[i] = u; L.interpG(T[i], d.gt[0], 0.125, d.gG, u); GG[i] = u
    nv = vis[-1]+1; m = [np.flatnonzero(vis == v) for v in range(nv)]; rich = [v for v in range(nv) if len(m[v]) >= 2]; P = [(T[m[b][0]]-T[m[a][0]], a, b) for k, a in enumerate(rich) for b in rich[k+1:] if 0.5 < T[m[b][0]]-T[m[a][0]] < 195]
    if not P: return 0., 0
    P.sort(); best = (-1., 0)
    for gap, a, b in {P[0], P[len(P)//2], P[-1]}:
        used = [a, b]; w = np.zeros(n); w[m[a]] = 1; w[m[b]] = 1; s = r["s"].copy(); k0 = int(round((r["epoch"]-E.TN0)/E.H)); D = np.array([1e-5, 1e-5, 1e-3, 1e-7, 1e-7, 1e-6])*np.linalg.norm(s[:3]); A = M.frame(U[m[a][0]].copy()); S = 0.
        while len(used) < nv and S < STOP:
            t0 = min(T[m[v][0]] for v in used); t1 = max(T[m[v][0]] for v in used); v = min((v for v in range(nv) if v not in used), key=lambda v: max(t0-T[m[v][0]], T[m[v][0]]-t1, 0)); y = s.copy()
            c, N = E.nfit(y, A, D, k0, E.PG, U, T, GG, n, L.SIG, 2, XX, VV, w); s = y; C = np.linalg.pinv(N)
            for q in range(7):
                z = s.copy()
                if q: z[(0 if q < 4 else 3):(3 if q < 4 else 6)] += D[q-1]*A[(q-1) % 3]
                E.integrate(z, k0, E.PG, XX[q], VV[q], min(k0, max(0, int((T.min()-E.TN0)/E.H)-3)), max(k0, min(E.NN-1, int((T.max()-E.TN0)/E.H)+4)))
            i = m[v][0]; E.see(XX[0], VV[0], T[i], GG[i], u); F = M.frame(u.copy()); K = np.empty((2, 6)); x = np.empty(3)
            for q in range(6): E.see(XX[q+1], VV[q+1], T[i], GG[i], x); K[:, q] = F[:2] @ x
            ex = np.pi*16*np.sqrt(max(np.linalg.det(K @ C @ K.T+np.eye(2)*L.SIG**2), 0))*M.AS**2*dens(d, R[i]); S += max(0., -np.log(ex)); used.append(v); w[m[v]] = 1
        if S > best[0]: best = (S, gap)
        if S >= STOP: break
    return best
def main():
    D, f, o = sys.argv[1:4]; ph = float(sys.argv[4]) if len(sys.argv) > 4 else 0.; every = len(sys.argv) > 5; Z = np.load(f, allow_pickle=True)["obj"]; d = L.Det(D, ph, os.environ.get("IDX", "idx")); Q = np.full(len(Z), np.nan)
    for i, r in enumerate(Z):
        q = J.rules(r)
        if every or all(v for k, v in q.items() if k != "r"): Q[i] = one(d, r)[0]
    k = np.isfinite(Q)
    if o != "-": w = pd.read_csv(o); w["score_by_visit"] = Q.round(1); w.to_csv(o, index=False)
    np.save(f.replace(".npz", ".vs.npy"), Q)
    ch = np.array([r["chi"]/(2*len(r["tid"])-6) for r in Z]); v = np.array([r["vis"][-1]+1 for r in Z]); g = k & (v >= 5); print(f, k.sum(), "scored; percentiles 0 0.5 1 5 50 100:", np.percentile(Q[k], [0, .5, 1, 5, 50, 100]).round(1) if k.any() else "", "| 5+ visits best:", np.sort(Q[g])[::-1][:5].round(1), "| with chi2 in order:", np.sort(Q[g & (ch < 1.8)])[::-1][:5].round(1))
if __name__ == "__main__": main()
