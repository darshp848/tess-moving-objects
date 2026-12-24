"""Fit and grow the couples found by link.py. usage: growlinks.py DIR SEEDDIR OUT TA TB [WORKERS] [PHASE] [IDX or IDX+IDX2]
Takes the seed files with window centre in [TA, TB]; writes OUT/tracks_*.npz (one row for each grown link that keeps
at least 4 visits) with members, orbit, chi2 and score = sum of ln(1/expected chance detections) of the added rows."""
import sys, os, numpy as np, numba as nb, glob, time, concurrent.futures as cf, multiprocessing as mp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geom as M, link as L
AMAX, GATE, EMAX = float(os.environ.get('AMAX', 1500)), 16.0, float(os.environ.get('EMAX', 5.0))
@nb.njit(cache=True)
def run(R, r0, X, Y, n0, rt, gt0, gdt, gG, NXC, OFC, N1, O1, sig, reach, amax, gate, emax, cmax, vmin, O_n, O_v, O_chi, O_s, O_p, O_t0, O_m, O_c4, stat):
    mem = np.empty(200, np.int64); dl = np.zeros((2*M.NK+1, 3)); g0 = np.empty(3); u = np.empty(3); U = np.empty((4, 3)); T = np.empty(4); GG = np.empty((4, 3)); k = 0
    for i in range(len(R)):
        rr = np.unique(R[i])
        if len(rr) < 4 or rr[0] < 0: continue
        for a in range(4): T[a], g = L.row(X, Y, n0, rr[a], rt, u); U[a] = u; L.interpG(T[a], gt0, gdt, gG, g0); GG[a] = g0
        o = np.argsort(T); z = o[1]; A = M.frame(U[z]); t0 = T[z]; G0 = GG[z].copy(); stat[0] += 1
        e = o[0]; f = o[3]; q = L.cross(U[z], G0, r0[i]); qe = L.cross(U[e], GG[e], r0[i]); qf = L.cross(U[f], GG[f], r0[i])
        p = np.zeros(6); p[2] = 1/q; V = (GG[f]+qf*U[f]-GG[e]-qe*U[e])/(T[f]-T[e])
        for a in range(3): p[3+a] = (A[a, 0]*V[0]+A[a, 1]*V[1]+A[a, 2]*V[2])/q
        chi, N = M.fit(U, T, GG, p, A, t0, G0, sig, 8)
        if chi < 1e90 and T[f]-T[e] > 20:               # planets over long seeds
            for w in range(2):
                M.perturb(p, A, t0, G0, T[e]-5, T[f]+5, dl)
                for a in range(4): L.interpG(T[a], gt0, gdt, gG, g0); M.shift(T[a], t0, dl, g0); GG[a] = g0
                chi, N = M.fit(U, T, GG, p, A, t0, G0, sig, 6)
                if chi > 1e90: break
        if not (chi < cmax): continue
        v2 = (p[3]**2+p[4]**2+p[5]**2)/p[2]**2; X2 = 0.
        for a in range(3): X2 += (G0[a]+(p[0]*A[0, a]+p[1]*A[1, a]+A[2, a])/p[2])**2
        rh = np.sqrt(X2)
        if v2 > 2*M.GM/rh*1.1 or rh < 4.9 or rh > 34: continue
        mem[:4] = rr; stat[1] += 1
        nd, chi2, tot = L.grow(mem, 4, p, A, t0, G0, sig, X, Y, n0, rt, gt0, gdt, gG, NXC, OFC, N1, O1, reach, amax, gate, 900.*900., emax)
        ts = np.empty(nd)
        for a in range(nd): ts[a], g = L.row(X, Y, n0, mem[a], rt, u)
        ts = np.sort(ts); v = 1
        for a in range(1, nd):
            if ts[a]-ts[a-1] > 0.6: v += 1
        if v > 2: stat[min(v, 9)] += 1
        if v < vmin or chi2 > 3.5*(2*nd-6) or k >= len(O_n): continue
        O_n[k] = nd; O_v[k] = v; O_chi[k] = chi2; O_s[k] = tot; O_p[k] = p; O_t0[k] = t0; O_c4[k] = chi; O_m[k, :min(nd, 60)] = mem[:min(nd, 60)]; O_m[k, min(nd, 60):] = -1; k += 1
    return k
def job(a):
    f, D, OUT, phase, idx, vmin = a; out = f"{OUT}/tracks_{f[-9:-4]}.npz"
    if os.path.exists(out): return None
    t = time.time(); d = L.Det(D, phase, idx); z = np.load(f); n = len(z["a1"]); nm = 400_000; stat = np.zeros(10, np.int64)
    if n == 0: return None
    uq, inv = np.unique(np.concatenate([z[k] for k in ("a1", "b1", "a2", "b2")]), return_inverse=True); R = d.rows(uq)[inv].reshape(4, n).T.copy()
    O = dict(n=np.zeros(nm, np.int32), v=np.zeros(nm, np.int32), chi=np.zeros(nm), s=np.zeros(nm), p=np.zeros((nm, 6)), t0=np.zeros(nm), m=np.full((nm, 60), -1, np.int64), c4=np.zeros(nm)); t1 = time.time()
    k = run(R, z["r"], d.X[0], d.X[1], d.n0, d.rt, d.gt[0], d.gt[1]-d.gt[0], d.gG, L.NXC, L.OFC, L.N1, L.O1, L.SIG, L.REACH, AMAX, GATE, EMAX, float(os.environ.get("CMAX", 25)), vmin, O["n"], O["v"], O["chi"], O["s"], O["p"], O["t0"], O["m"], O["c4"], stat)
    O = {q: x[:k] for q, x in O.items()}; r = np.lexsort((O["chi"], -O["n"])); used = {}; keep = []       # best first; drop links that share half their rows with a better one
    for i in r:
        m = O["m"][i][:min(60, O["n"][i])]
        if sum(int(x) in used for x in m) >= 0.5*len(m): continue
        keep.append(i)
        for x in m: used[int(x)] = 1
    keep = np.array(keep, np.int64); O = {q: x[keep] for q, x in O.items()}; O["tid"] = np.where(O["m"] >= 0, d.tid(np.maximum(O["m"], 0)), 0); tref = float(f[-9:-4])
    np.savez(out + ".tmp.npz", tref=tref, stat=stat, **{q: x for q, x in O.items() if q != "m"}); os.replace(out + ".tmp.npz", out)
    return dict(tref=tref, seeds=n, fitted=int(stat[0]), good4=int(stat[1]), v3to9=stat[3:].tolist(), grown=k, kept=len(keep), v=np.bincount(O["v"]).tolist() if len(keep) else [], t_load=round(t1-t, 1), t=round(time.time()-t, 1))
def main():
    D, S, OUT = sys.argv[1:4]; ta, tb = float(sys.argv[4]), float(sys.argv[5]); w = int(sys.argv[6]) if len(sys.argv) > 6 else 3
    phase = float(sys.argv[7]) if len(sys.argv) > 7 else 0.0; red = sys.argv[8] if len(sys.argv) > 8 else "idx"; os.makedirs(OUT, exist_ok=True)
    J = [(f, D, OUT, phase, red, 4) for f in sorted(glob.glob(S + "/seeds_?????.npz")) if ta <= float(f[-9:-4]) <= tb]
    with cf.ProcessPoolExecutor(w, mp_context=mp.get_context("spawn")) as e:
        for r in e.map(job, J): print(r, flush=True)
if __name__ == "__main__": main()
