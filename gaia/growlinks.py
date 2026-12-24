"""Fit and grow the couples found by link.py. usage: growlinks.py DIR SEEDDIR OUT TA TB [WORKERS] [PHASE] [RED]
Takes the seed files with window centre in [TA, TB]; writes OUT/tracks_*.npz (one row for each grown link that keeps
at least 4 visits) with members, orbit, chi2 and score = sum of ln(1/expected chance detections) of the added rows."""
import sys, os, numpy as np, numba as nb, glob, time, concurrent.futures as cf, multiprocessing as mp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geom as M, link as L
AMAX, GATE = 60.0, 16.0
@nb.njit(cache=True)
def run(R, r0, rd0, dt, dra, ddec, dg, key, b0, tb0, nbins, gt0, gdt, gG, NXC, OFC, NCt, sig, reach, amax, gate, cmax, nmax,
        O_n, O_v, O_chi, O_s, O_p, O_t0, O_m, O_c4, dayrate, cellarea):
    d2r = np.pi/180; mem = np.empty(400, np.int64); m2 = np.empty(400, np.int64); g0 = np.empty(3)
    U = np.empty((4, 3)); T = np.empty(4); GG = np.empty((4, 3)); k = 0
    for i in range(len(R)):
        rr = R[i].copy(); rr = np.unique(rr)
        n = len(rr)
        for a in range(n):
            x = rr[a]; T[a] = dt[x]; c = np.cos(ddec[x]*d2r); U[a, 0] = c*np.cos(dra[x]*d2r); U[a, 1] = c*np.sin(dra[x]*d2r); U[a, 2] = np.sin(ddec[x]*d2r); L.interpG(T[a], gt0, gdt, gG, g0); GG[a] = g0
        if n < 4: continue
        o = np.argsort(T[:n]); z = o[1]; A = M.frame(U[z]); t0 = T[z]; G0 = GG[z].copy()
        q = L.cross(U[z], G0, r0[i]); e = o[0]; f = o[3]; qe = L.cross(U[e], GG[e], r0[i]); qf = L.cross(U[f], GG[f], r0[i])
        p = np.zeros(6); p[2] = 1/q; V = (GG[f]+qf*U[f]-GG[e]-qe*U[e])/(T[f]-T[e])
        for a in range(3): p[3+a] = (A[a, 0]*V[0]+A[a, 1]*V[1]+A[a, 2]*V[2])/q
        chi, N = M.fit(U[:n], T[:n], GG[:n], p, A, t0, G0, sig, 8)
        if not (chi < cmax): continue
        v2 = (p[3]**2+p[4]**2+p[5]**2)/p[2]**2; X2 = 0.
        for a in range(3): X2 += (G0[a]+(p[0]*A[0, a]+p[1]*A[1, a]+A[2, a])/p[2])**2
        rh = np.sqrt(X2)
        if v2 > 2*M.GM/rh*1.1 or rh < 4.9 or rh > 34: continue
        mem[:n] = rr[:n]; dens = 1.0
        # local density of rows per square arcsec and passage, from the cells of the four seed rows
        s = 0.
        for a in range(n):
            x = rr[a]; b = int(np.floor((dt[x]-tb0)/0.25)); kk = key[x]; lo = np.searchsorted(key[b0[b]:b0[b+1]], kk); hi = np.searchsorted(key[b0[b]:b0[b+1]], kk, side='right'); s += hi-lo
        dens = max(s/n, 1.)/cellarea
        nd, chi2, tot = L.grow(mem, n, p, A, t0, G0, sig, dt, dra, ddec, dg, key, b0, tb0, nbins, gt0, gdt, gG, NXC, OFC, NCt, reach, amax, dens, gate, m2, 0.)
        ts = np.sort(dt[mem[:nd]]); v = 1
        for a in range(1, nd):
            if ts[a]-ts[a-1] > 0.6: v += 1
        if v < 3 or k >= nmax: continue
        O_n[k] = nd; O_v[k] = v; O_chi[k] = chi2; O_s[k] = tot; O_p[k] = p; O_t0[k] = t0; O_c4[k] = chi; O_m[k, :min(nd, 60)] = mem[:min(nd, 60)]; O_m[k, min(nd, 60):] = -1; k += 1
    return k
_D = {}
def job(a):
    f, D, OUT, phase, red, vmin = a; out = f"{OUT}/tracks_{f[-9:-4]}.npz"
    if os.path.exists(out): return None
    t = time.time(); tref = float(f[-9:-4]); d = L.Det(D, tref-L.HALF-L.REACH, tref+L.HALF+L.REACH, phase, red); z = np.load(f); o = np.argsort(d.tid); ts = d.tid[o]
    R = np.stack([o[np.minimum(np.searchsorted(ts, z[k]), len(ts)-1)] for k in ("a1", "b1", "a2", "b2")], 1); n = len(R); nm = min(n, 3_000_000)+1
    O = dict(n=np.zeros(nm, np.int32), v=np.zeros(nm, np.int32), chi=np.zeros(nm), s=np.zeros(nm), p=np.zeros((nm, 6)), t0=np.zeros(nm), m=np.zeros((nm, 60), np.int64), c4=np.zeros(nm)); t1 = time.time()
    k = run(R, z["r"], z["rd"], d.t, d.ra.astype(float), d.dec.astype(float), d.g.astype(float), d.key, d.b0, d.t0, d.nb, d.gt[0], d.gt[1]-d.gt[0], d.gG, L.NXC, L.OFC, L.NC,
        L.SIG, L.REACH, AMAX, GATE, 25.0, nm, O["n"], O["v"], O["chi"], O["s"], O["p"], O["t0"], O["m"], O["c4"], 0., (0.25*3600)**2)
    O = {q: x[:k] for q, x in O.items()}; e = (O["v"] >= vmin) & (O["chi"] < 3.5*(2*O["n"]-6)); O = {q: x[e] for q, x in O.items()}
    # best first, drop links that share most rows with a better one
    r = np.lexsort((O["chi"], -O["n"])); used = {}; keep = []
    for i in r:
        m = O["m"][i][:min(60, O["n"][i])]
        if sum(int(x) in used for x in m) >= 0.5*len(m): continue
        keep.append(i)
        for x in m: used[int(x)] = 1
    O = {q: x[keep] for q, x in O.items()}; O["tid"] = np.where(O["m"] >= 0, d.tid[O["m"]], 0)
    np.savez(out + ".tmp.npz", tref=tref, **{q: x for q, x in O.items() if q != "m"}); os.replace(out + ".tmp.npz", out)
    return dict(tref=tref, seeds=n, det=len(d.t), v3=k, kept=len(keep), v=np.bincount(O["v"]).tolist(), t_load=round(t1-t, 1), t=round(time.time()-t, 1))
def main():
    D, S, OUT = sys.argv[1:4]; ta, tb = float(sys.argv[4]), float(sys.argv[5]); w = int(sys.argv[6]) if len(sys.argv) > 6 else 3
    phase = float(sys.argv[7]) if len(sys.argv) > 7 else 0.0; red = sys.argv[8] if len(sys.argv) > 8 else "red"; os.makedirs(OUT, exist_ok=True)
    J = [(f, D, OUT, phase, red, 4) for f in sorted(glob.glob(S + "/seeds_?????.npz")) if ta <= float(f[-9:-4]) <= tb]
    with cf.ProcessPoolExecutor(w, mp_context=mp.get_context("spawn")) as e:
        for r in e.map(job, J): print(r, flush=True)
if __name__ == "__main__": main()
