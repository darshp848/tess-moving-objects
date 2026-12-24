"""Independent rerun. usage: rerun.py STAR  -> out/STAR/W.json ;  rerun.py merge -> rerun.json"""
import sys, os, json, csv, time
import numpy as np
from scipy.optimize import least_squares, differential_evolution
import orbit
csv.field_size_limit(10**8)
HERE = os.path.dirname(os.path.abspath(__file__))
SIX = "1627721240008525184 2063403654534294784 2769988000201399168 3613605854438077568 4557113343632888704 6101159755902291968".split()

def kep(M, e):
    """own Kepler solver: Newton safeguarded by bisection on [0, pi]"""
    M = (M + np.pi) % (2*np.pi) - np.pi; sg = np.sign(M); M = np.abs(M)
    lo, hi = np.zeros_like(M), np.full_like(M, np.pi); E = np.minimum(M + 0.85*e, np.pi)
    for _ in range(40):
        f = E - e*np.sin(E) - M
        lo = np.where(f < 0, E, lo); hi = np.where(f >= 0, E, hi)
        n = E - f/(1 - e*np.cos(E)); bad = (n < lo) | (n > hi)
        n = np.where(bad, (lo+hi)/2, n)
        if np.max(np.abs(n-E)) < 1e-12: E = n; break
        E = n
    return sg*E

def run(sid):
    t0 = time.time()
    rows = list(csv.DictReader(open(f"{HERE}/data/{sid}/EPOCH_ASTROMETRY.csv")))
    d = orbit.reduce_epochs(rows)
    t, y, s, psi, f = (d[k] for k in ("t", "y", "s", "psi", "f")); w = 1/s; N = len(t)
    S, C = np.sin(psi), np.cos(psi)
    B = np.column_stack([S, C, S*t, C*t, f]) * w[:, None]
    Q, _ = np.linalg.qr(B); r0 = y*w - Q@(Q.T@(y*w)); PS, PC = S*w, C*w
    emax = 0.998 if sid == "3613605854438077568" else 0.99
    def chis(P, e, Tp):   # batched chi2, arrays of shape (K,)
        P, e, Tp = (np.asarray(v, float)[:, None] for v in (P, e, Tp))
        E = kep(2*np.pi*(t-Tp)/P, e)
        X, Y = np.cos(E)-e, np.sqrt(1-e*e)*np.sin(E)
        M = np.stack([PS*X, PS*Y, PC*X, PC*Y], 2)
        M = M - Q @ (Q.T @ M)
        nm = np.sqrt((M**2).sum(1))+1e-30; M = M/nm[:, None, :]
        g = np.einsum("kil,i->kl", M, r0); H = M.transpose(0,2,1)@M + 1e-10*np.eye(4)
        return r0@r0 - (g*np.linalg.solve(H, g[..., None])[..., 0]).sum(1)
    def res(q):
        P = np.exp(q[0]); e = q[1]; E = kep(2*np.pi*(t-q[2])/P, e)
        X, Y = np.cos(E)-e, np.sqrt(1-e*e)*np.sin(E)
        M = np.column_stack([PS*X, PS*Y, PC*X, PC*Y]); M -= Q@(Q.T@M)
        M /= np.sqrt((M**2).sum(0))+1e-30
        return r0 - M@np.linalg.lstsq(M, r0, rcond=1e-12)[0]
    T = np.ptp(t)
    Ps = np.concatenate([1/np.arange(1/4., 1/0.03, 1/(5*T)), np.geomspace(4, 300, 50)])
    es = [0, .2, .4, .6, .75, .87, .95, .98, emax-.001]
    G = []
    for e in es:
        nph = 1 if e == 0 else (12 if e < .7 else 24 if e < .9 else 40)
        for P in Ps:
            Tp = t.min()+P*np.arange(nph)/nph if P <= 4 else np.concatenate([np.arange(t.min()-1, t.max()+1, .06 if e > .7 else .15), t.min()+P*np.arange(nph)/nph])
            G.append(np.column_stack([np.full(len(Tp), P), np.full(len(Tp), e), Tp]))
    G = np.concatenate(G)
    c = np.concatenate([chis(*G[k:k+4000].T) for k in range(0, len(G), 4000)])
    # distinct starts: best per (log P, e) cell
    seen, st = {}, []
    for i in np.argsort(c):
        key = (round(np.log(G[i, 0])/.04), G[i, 1] > .7)
        if seen.get(key, 0) < 2: seen[key] = seen.get(key, 0)+1; st.append(G[i])
        if len(st) == 50: break
    p = orbit.fit(d); st.append(np.array([p["P"], p["e"], p["Tp"]]))
    # wide DE runs as another global search
    des = []
    for seed, (a, b) in enumerate([(.03, 1), (1, 300), (3, 300)]):
        o = differential_evolution(lambda q: chis(np.exp(q[0]), q[1], t.min()+q[2]*np.exp(q[0])), 
            [(np.log(a), np.log(b)), (0, emax), (0, 1)], popsize=40, maxiter=150, seed=seed, polish=False, vectorized=True, updating="deferred", tol=1e-8)
        st.append(np.array([np.exp(o.x[0]), o.x[1], t.min()+o.x[2]*np.exp(o.x[0])])); des.append([float(o.fun), float(st[-1][0]), float(o.x[1])])
    sol = []
    for P, e, Tp in st:
        r = least_squares(res, [np.log(P), np.clip(e, 1e-4, emax-1e-4), Tp], x_scale=[.05, .05, .05*min(P, 5)],
            bounds=([np.log(.02), 0, -np.inf], [np.log(300), emax, np.inf]), max_nfev=150)
        sol.append((2*r.cost, float(np.exp(r.x[0])), float(r.x[1]), float(r.x[2])))
    sol.sort(); W = sol[0]
    # independent scan-angle models
    har = [g(m*psi) for m in (3, 5, 7) for g in (np.sin, np.cos)]
    def lin(cols):
        A = np.column_stack(cols)*w[:, None]; A = A/np.linalg.norm(A, axis=0)
        q, _ = np.linalg.qr(A); r = y*w; r = r-q@(q.T@r); r = r-q@(q.T@r); return float(r@r), float(np.linalg.cond(A))
    s5 = [S, C, f, S*t, C*t]; acc = s5+[S*t**2, C*t**2]; jer = acc+[S*t**3, C*t**3]
    cs, conds = lin(s5+har); cj, condj = lin(jer+har)
    k = max(1, W[0]/(N-12)); bic = lambda c, n: (c-W[0])/k-(12-n)*np.log(N)
    A = np.hstack([orbit.base(d), orbit.orbit_cols(d, *W[1:])]); lp, chk = orbit.lsq(A, y, w); a0, inc = orbit.campbell(*lp[5:9])
    z = (y-A@lp)*w; M = 2*np.pi*(t-W[3])/W[1]
    ker = float(np.max(np.abs(np.exp(1j*orbit.kepler(M % (2*np.pi), W[2]))-np.exp(1j*kep(M, W[2])))))
    dph = np.min(np.abs(t-W[3]))
    P_k = max(1, p["chi2"]/(N-12))
    out = dict(star=sid, N=N, rows=len(rows), span=float(T), W=dict(chi2=W[0], P=W[1], e=W[2], Tp=W[3], chi2dof=W[0]/(N-12), a0=float(a0), inc=float(inc), plx=float(lp[2]), chi2_check_orbitpy=chk, kepler_diff=ker),
      P=dict(chi2=p["chi2"], P=p["P"], e=p["e"], chi2dof=p["chi2"]/(N-12), a0=float(p["a0"]), plx=float(p["plx"])),
      S_chi2=cs, J_chi2=cj, S_npar=11, J_npar=15, cond=[conds, condj],
      single=lin(s5)[0], accel=lin(acc)[0], jerk=lin(jer)[0],
      W_bic_S=bic(cs, 11), W_bic_J=bic(cj, 15), W_bic_S_k1=cs-W[0]-np.log(N), W_bic_J_k1=cj-W[0]+3*np.log(N),
      maxabs_resid_sigma=float(abs(z).max()), top3_chi2_share=float(np.sort(z**2)[-3:].sum()/W[0]), lag1=float(np.corrcoef(z[1:], z[:-1])[0, 1]),
      n_within_0p1P_of_Tp=int(np.sum(np.abs((t-W[3]+W[1]/2) % W[1]-W[1]/2) < .1*W[1])), dt_nearest_periastron=float(np.min(np.abs((t-W[3]+W[1]/2) % W[1]-W[1]/2))),
      median_sigma=float(np.median(s)), multipeak=sum(r["multipeak"].strip().lower() == "true" for r in rows), blended=sum(r["blended"].strip().lower() == "true" for r in rows),
      excess_noise=float(rows[0]["agis_source_excess_noise"] or "nan"), de=des, alternatives=[sol[i] for i in range(0, 12, 2)], secs=time.time()-t0)
    json.dump(out, open(f"{HERE}/out/{sid}/W.json", "w"), indent=1); print(sid, "done", out["secs"], flush=True)

def merge():
    R = {}
    for sid in SIX:
        o = json.load(open(f"{HERE}/out/{sid}/W.json")); pr = json.load(open(f"{HERE}/out/{sid}/scan_test.json")); o["program"] = pr
        pm = min(pr[a]["orbit_better_by_BIC"] for a in ("single_plus_scan", "jerk_plus_scan")); wm = min(o["W_bic_S"], o["W_bic_J"])
        o["P_min"], o["W_min"] = pm, wm
        low = pr["transits"] < 30; bad = o["W"]["chi2dof"] > 2
        o["W_chi2dof_above_2"] = bad
        o["verdict"] = "undecided" if low or bad else "pass" if pm >= 10 else "fail" if wm <= 0 else "undecided"
        o["verdict_without_chi2dof_clause"] = "pass" if pm >= 10 else "fail" if wm <= 0 else "undecided"
        R[sid] = o
    json.dump(R, open(f"{HERE}/rerun.json", "w"), indent=1)
if __name__ == "__main__":
    merge() if sys.argv[1] == "merge" else run(sys.argv[1])
