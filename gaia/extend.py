"""Follow each linked track over the whole mission with the Sun and four giant planets, on the full detection index.
usage: extend.py DIR TRACKDIR[,TRACKDIR2...] OUT.npz [PHASE] [IDX] [WORKERS]
Tracks that end on the same object are merged (most detections wins). For each object: rows, visits, chi2, elements,
and the leave-one-visit-out test: each visit is predicted by a fit without it."""
import sys, os, glob, math, time, numpy as np, numba as nb, concurrent.futures as cf, multiprocessing as mp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geom as M, link as L
from cells import NXC, OFC, N1, O1, cellof
_p = np.load(M.W+"/planets.npy"); PT0 = _p[0, 0, 0]-M.T0; GMS = 2.959122082855911e-4
PM = GMS*np.array([1.0, 1/1047.348644, 1/3497.9018, 1/22902.98, 1/19412.26]); PX = np.ascontiguousarray(_p[:, :, 1:4].transpose(1, 0, 2))
H = 4.0; NN = 551; K0 = int(round((-1100-PT0)/2)); TN0 = PT0+2*K0              # nodes every 4 days from day -1100 to 1100
PG = np.ascontiguousarray(PX[K0:K0+2*NN+2])
@nb.njit(cache=True, fastmath=True)
def acc(x, P, o):
    o[:] = 0
    for b in range(5):
        d0 = P[b, 0]-x[0]; d1 = P[b, 1]-x[1]; d2 = P[b, 2]-x[2]; r = d0*d0+d1*d1+d2*d2; f = PM[b]/(r*math.sqrt(r)); o[0] += f*d0; o[1] += f*d1; o[2] += f*d2
@nb.njit(cache=True, fastmath=True)
def integrate(s, k0, PG, X, V, lo, hi):
    """RKN4 from node k0 to nodes lo..hi."""
    X[k0] = s[:3]; V[k0] = s[3:]; a1 = np.empty(3); a2 = np.empty(3); a3 = np.empty(3); y = np.empty(3)
    for dr in (1, -1):
        h = H*dr; k = k0
        while (k < hi if dr == 1 else k > lo):
            x = X[k]; v = V[k]; acc(x, PG[2*k], a1)
            for i in range(3): y[i] = x[i]+0.5*h*v[i]+0.125*h*h*a1[i]
            acc(y, PG[2*k+dr], a2)
            for i in range(3): y[i] = x[i]+h*v[i]+0.5*h*h*a2[i]
            acc(y, PG[2*k+2*dr], a3)
            for i in range(3): X[k+dr, i] = x[i]+h*v[i]+h*h/6*(a1[i]+2*a2[i]); V[k+dr, i] = v[i]+h/6*(a1[i]+4*a2[i]+a3[i])
            k += dr
@nb.njit(cache=True, fastmath=True)
def at(X, V, t, o):
    q = (t-TN0)/H; k = min(max(0, int(q)), NN-2); s = q-k; s2 = s*s; s3 = s2*s
    a = 2*s3-3*s2+1; b = (s3-2*s2+s)*H; c = 3*s2-2*s3; d = (s3-s2)*H
    for i in range(3): o[i] = a*X[k, i]+b*V[k, i]+c*X[k+1, i]+d*V[k+1, i]
@nb.njit(cache=True, fastmath=True)
def see(X, V, t, G, u):
    at(X, V, t, u); r = math.sqrt((u[0]-G[0])**2+(u[1]-G[1])**2+(u[2]-G[2])**2)
    at(X, V, t-r/M.CL, u); r = 0.
    for i in range(3): u[i] -= G[i]; r += u[i]**2
    r = math.sqrt(r)
    for i in range(3): u[i] /= r
@nb.njit(cache=True, fastmath=True)
def nfit(s, A, D, k0, PG, U, T, GG, n, sig, nit, XX, VV, wt):
    """Gauss-Newton on the state. A: line-of-sight axes, D: steps of the six variations. XX, VV: 7 paths. Returns chi2, N."""
    lo = max(0, int((T[:n].min()-TN0)/H)-2); hi = min(NN-1, int((T[:n].max()-TN0)/H)+3); lo = min(lo, k0); hi = max(hi, k0); u = np.empty(3); w = np.empty(3); N = np.zeros((6, 6)); chi = 0.; J = np.empty((6, 2))
    for it in range(nit+1):
        for q in range(7):
            y = s.copy()
            if q:
                for i in range(3): y[(0 if q < 4 else 3)+i] += D[q-1]*A[(q-1) % 3, i]
            integrate(y, k0, PG, XX[q], VV[q], lo, hi)
        N[:] = 0; b = np.zeros(6); chi = 0.
        for m in range(n):
            if wt[m] == 0: continue
            see(XX[0], VV[0], T[m], GG[m], u); F = M.frame(u); r0 = U[m, 0]*F[0, 0]+U[m, 1]*F[0, 1]+U[m, 2]*F[0, 2]; r1 = U[m, 0]*F[1, 0]+U[m, 1]*F[1, 1]+U[m, 2]*F[1, 2]; chi += (r0*r0+r1*r1)/sig**2
            for q in range(6):
                see(XX[q+1], VV[q+1], T[m], GG[m], w); J[q, 0] = w[0]*F[0, 0]+w[1]*F[0, 1]+w[2]*F[0, 2]; J[q, 1] = w[0]*F[1, 0]+w[1]*F[1, 1]+w[2]*F[1, 2]
            for q in range(6):
                b[q] += (J[q, 0]*r0+J[q, 1]*r1)/sig**2
                for p in range(6): N[q, p] += (J[q, 0]*J[p, 0]+J[q, 1]*J[p, 1])/sig**2
        rr = math.sqrt(s[0]**2+s[1]**2+s[2]**2); v = s[3]*A[2, 0]+s[4]*A[2, 1]+s[5]*A[2, 2]; ve2 = 0.35**2*2*M.GM/rr; N[5, 5] += D[5]**2/ve2; b[5] -= v*D[5]/ve2
        if it == nit: break
        Q = np.empty(6); Z = np.empty((6, 6))
        for q in range(6): Q[q] = 1/math.sqrt(N[q, q]+1e-300)
        for q in range(6):
            for p in range(6): Z[q, p] = N[q, p]*Q[q]*Q[p]
            Z[q, q] += 1e-10
        d = M.solve6(Z, b*Q)*Q
        if not np.isfinite(d[0]): return 1e99, N
        big = 1.
        if abs(d[2]*D[2]) > 0.3*rr: big = 0.3*rr/abs(d[2]*D[2])
        for q in range(6):
            for i in range(3): s[(0 if q < 3 else 3)+i] += big*d[q]*D[q]*A[q % 3, i]
    return chi, N
@nb.njit(cache=True)
def follow(mem, nd, s, A, D, k0, PG, sig, X, Y, n0, rt, gt0, gdt, gG, NXC, OFC, N1, O1, gate, emax, amax, cellarea, XX, VV):
    """Fit, drop outliers, then add rows over the whole mission, nearest in time first."""
    AS = 206264.80624709636; d2r = math.pi/180; U = np.empty((400, 3)); T = np.empty(400); GG = np.empty((400, 3)); u = np.empty(3); w = np.empty(3); Gt = np.empty(3); gs = 0.; wt = np.ones(400); tot = 0.; J = np.empty((2, 6))
    for i in range(nd): T[i], g = L.row(X, Y, n0, mem[i], rt, u); U[i] = u; L.interpG(T[i], gt0, gdt, gG, Gt); GG[i] = Gt; gs += g
    chi, N = nfit(s, A, D, k0, PG, U, T, GG, nd, sig, 6, XX, VV, wt)
    if chi > 1e6: return nd, chi, tot, N
    C = np.linalg.inv(N); ta = T[:nd].min(); tb = T[:nd].max(); nr = len(rt)-1; two = Y[4][-1] > 0
    kl = np.searchsorted(rt, ta, side='right')-1; kh = np.searchsorted(rt, tb, side='right')-1; nin = kh-kl+1; Lb = kl-1; R = kh+1; cnt = 0; full = False
    first = 1078; path = 0
    while True:
        if cnt < nin: b = kl+cnt; cnt += 1
        else:
            goL = Lb >= first; goR = R < nr
            if not goL and not goR: break
            if goL and (not goR or ta-rt[Lb] < rt[R]-tb): b = Lb; Lb -= 1
            else: b = R; R += 1
        if X[4][b+1]-X[4][b]+Y[4][b+1]-Y[4][b] == 0: continue
        tc = 0.5*(rt[b]+rt[b+1])
        if not full:                                    # all seven paths over the whole mission for the present fit
            for q in range(7):
                y = s.copy()
                if q:
                    for i in range(3): y[(0 if q < 4 else 3)+i] += D[q-1]*A[(q-1) % 3, i]
                integrate(y, k0, PG, XX[q], VV[q], 0, NN-1)
            full = True
        L.interpG(tc, gt0, gdt, gG, Gt); see(XX[0], VV[0], tc, Gt, u); dc = math.asin(u[2])/d2r; rc = (math.atan2(u[1], u[0])/d2r) % 360
        j = min(179, int(dc+90)); c1 = O1[j]+min(N1[j]-1, int(rc*N1[j]/360))
        if not (X[5][b, c1 >> 3] >> (c1 & 7)) & 1: continue
        F = M.frame(u); s00 = sig*sig; s11 = sig*sig; s01 = 0.
        for q in range(6): see(XX[q+1], VV[q+1], tc, Gt, w); J[0, q] = w[0]*F[0, 0]+w[1]*F[0, 1]+w[2]*F[0, 2]; J[1, q] = w[0]*F[1, 0]+w[1]*F[1, 1]+w[2]*F[1, 2]
        for q in range(6):
            for p in range(6): s00 += J[0, q]*C[q, p]*J[0, p]; s11 += J[1, q]*C[q, p]*J[1, p]; s01 += J[0, q]*C[q, p]*J[1, p]
        major = math.sqrt(0.5*(s00+s11)+math.sqrt(0.25*(s00-s11)**2+s01**2))*AS
        if major > amax: continue
        D2 = s00*s11-s01*s01; pad = (150+4*major)/3600; cosp = 1-0.5*(pad*1.42*d2r)**2; best = gate; br = -1; be = 1.; adds = 0
        while adds < 4:
            best = gate; br = -1
            for jd in range(max(0, int((dc-pad+90)*4)), min(719, int((dc+pad+90)*4))+1):
                cd = max(0.01, math.cos(min(89.5, abs(jd*0.25-89.875))*d2r)); dx = min(179.9, pad/cd); c0 = int(math.floor((rc-dx)*NXC[jd]/360)); c2 = int(math.floor((rc+dx)*NXC[jd]/360))
                if c2-c0 >= NXC[jd]: c2 = c0+NXC[jd]-1
                for cc in range(c0, c2+1):
                    ce = OFC[jd]+cc % NXC[jd]
                    ntot = 0                            # rows of both tables count as background
                    for ds in range(2 if two else 1):
                        Z = X if ds == 0 else Y; hi = Z[4][b+1]
                        if Z[4][b] < hi: ntot += L.findcell(Z, Z[4][b], hi, ce+1, NXC, OFC)-L.findcell(Z, Z[4][b], hi, ce, NXC, OFC)
                    dens = max(ntot, 1)/cellarea
                    for ds in range(2 if two else 1):
                        Z = X if ds == 0 else Y; hi = Z[4][b+1]
                        if Z[4][b] == hi: continue
                        r = L.findcell(Z, Z[4][b], hi, ce, NXC, OFC); r1 = r
                        while r1 < hi and cellof(Z[1][r1], Z[2][r1], NXC, OFC) == ce: r1 += 1
                        for r0 in range(r, r1):
                            rr = r0 if ds == 0 else r0+n0; g = 21-Z[3][r0]/64.
                            if abs(g-gs/nd) > 1.5 or abs(Z[2][r0]-dc) > pad: continue
                            tt, g = L.row(X, Y, n0, rr, rt, w)
                            if u[0]*w[0]+u[1]*w[1]+u[2]*w[2] < cosp: continue
                            dup = False
                            for i in range(nd):
                                if abs(T[i]-tt) < 0.02: dup = True
                            if dup: continue
                            uu = np.empty(3); L.interpG(tt, gt0, gdt, gG, Gt); see(XX[0], VV[0], tt, Gt, uu); F2 = M.frame(uu)
                            e0 = w[0]*F2[0, 0]+w[1]*F2[0, 1]+w[2]*F2[0, 2]; e1 = w[0]*F2[1, 0]+w[1]*F2[1, 1]+w[2]*F2[1, 2]
                            mah = (s11*e0*e0-2*s01*e0*e1+s00*e1*e1)/D2; ex = math.pi*gate*math.sqrt(max(D2, 0.))*AS*AS*dens
                            if mah < best and ex < emax: best = mah; br = rr; be = ex
            if br < 0 or nd >= 380: break
            mem[nd] = br; T[nd], g = L.row(X, Y, n0, br, rt, w); U[nd] = w; L.interpG(T[nd], gt0, gdt, gG, Gt); GG[nd] = Gt; s2 = s.copy()
            cc2, NB = nfit(s2, A, D, k0, PG, U, T, GG, nd+1, sig, 2, XX, VV, wt)
            full = False
            if cc2-chi > gate+4 or cc2 > 1e6: break
            s[:] = s2; chi = cc2; N = NB; C = np.linalg.inv(N); gs += g; ta = min(ta, T[nd]); tb = max(tb, T[nd]); nd += 1; tot += -math.log(min(1., be)); adds += 1
            for i in range(3): w[i] = Gt[i]
            break_ = False
            # refresh the full path before looking again in this revolution
            for q in range(7):
                y = s.copy()
                if q:
                    for i in range(3): y[(0 if q < 4 else 3)+i] += D[q-1]*A[(q-1) % 3, i]
                integrate(y, k0, PG, XX[q], VV[q], 0, NN-1)
            full = True; s00 = sig*sig; s11 = sig*sig; s01 = 0.
            for q in range(6):
                for p in range(6): s00 += J[0, q]*C[q, p]*J[0, p]; s11 += J[1, q]*C[q, p]*J[1, p]; s01 += J[0, q]*C[q, p]*J[1, p]
            D2 = s00*s11-s01*s01
    return nd, chi, tot, N
def elements(s, gm=GMS*1.00134):
    x, v = s[:3], s[3:]; e = np.radians(23.4392911); R = np.array([[1, 0, 0], [0, np.cos(e), np.sin(e)], [0, -np.sin(e), np.cos(e)]]); x, v = R @ x, R @ v
    r = np.linalg.norm(x); a = 1/(2/r-v @ v/gm); h = np.cross(x, v); ev = np.cross(v, h)/gm-x/r; return a, np.linalg.norm(ev), np.degrees(np.arccos(h[2]/np.linalg.norm(h))), r
_S = {}
def init(D, phase, idx): _S["d"] = L.Det(D, phase, idx); _S["b"] = (np.empty((7, NN, 3)), np.empty((7, NN, 3)))
def one(a):
    tid, p, t0, v0 = a; d = _S["d"]; XX, VV = _S["b"]; r = d.rows(tid); r = r[r >= 0]; nd = len(r); G0 = M.gaia_pos(np.array([t0]), 0)[0]
    if nd < 4: return None
    n = d.X[0]; tt = np.array([L.row(d.X[0], d.X[1], d.n0, x, d.rt, np.empty(3))[0] for x in r]); i = int(np.argmin(abs(tt-t0))); u = np.empty(3); L.row(d.X[0], d.X[1], d.n0, r[i], d.rt, u)
    A = M.frame(u); L.interpG(t0, d.gt[0], 0.125, d.gG, G0); dist = 1/p[2]; x = G0+dist*(p[0]*A[0]+p[1]*A[1]+A[2]); v = dist*(p[3]*A[0]+p[4]*A[1]+p[5]*A[2])
    k0 = int(round((t0-TN0)/H)); tau = TN0+k0*H-(t0-dist/M.CL); g = np.array(M.grav(x, v, tau)); g2 = np.array(M.grav(x, v, tau+.01)); s = np.r_[x+v*tau+g, v+(g2-g)/.01]
    D = np.array([1e-5*dist, 1e-5*dist, 1e-3*dist, 1e-7*dist, 1e-7*dist, 1e-6*dist]); mem = np.full(400, -1, np.int64); mem[:nd] = r
    nd, chi, tot, N = follow(mem, nd, s, A, D, k0, PG, L.SIG, d.X[0], d.X[1], d.n0, d.rt, d.gt[0], 0.125, d.gG, NXC, OFC, N1, O1, 16.0, 0.3, 1500.0, 900.*900., XX, VV)
    if chi > 1e6: return None
    m = mem[:nd]; U = np.empty((nd, 3)); T = np.empty(nd); g = np.empty(nd)
    for i in range(nd): T[i], g[i] = L.row(d.X[0], d.X[1], d.n0, m[i], d.rt, u); U[i] = u
    o = np.argsort(T); m, U, T, g = m[o], U[o], T[o], g[o]; GG = np.empty((nd, 3))
    for i in range(nd): L.interpG(T[i], d.gt[0], 0.125, d.gG, u); GG[i] = u
    vis = np.r_[0, np.cumsum(np.diff(T) > 0.6)]; miss = []
    for q in range(vis[-1]+1):                          # predict each visit without it
        w = np.where(vis == q, 0., 1.)
        if w.sum() < 4: miss.append((9e9, 0.)); continue
        y = s.copy(); c, N3 = nfit(y, A, D, k0, PG, U, T, GG, nd, L.SIG, 3, XX, VV, w); e = 0.; k = np.flatnonzero(vis == q); C3 = np.linalg.pinv(N3)
        for z in range(7):
            yy = y.copy()
            if z: yy[(0 if z < 4 else 3):(3 if z < 4 else 6)] += D[z-1]*A[(z-1) % 3]
            integrate(yy, k0, PG, XX[z], VV[z], min(k0, max(0, int((T.min()-TN0)/H)-2)), max(k0, min(NN-1, int((T.max()-TN0)/H)+3)))
        worst = 0.; far = 0.
        for i in k:
            see(XX[0], VV[0], T[i], GG[i], u); F = M.frame(u); r2 = F[:2] @ U[i]; J = np.empty((2, 6))
            for z in range(6): w3 = np.empty(3); see(XX[z+1], VV[z+1], T[i], GG[i], w3); J[:, z] = F[:2] @ w3
            S2 = J @ C3 @ J.T+np.eye(2)*L.SIG**2; worst = max(worst, float(r2 @ np.linalg.solve(S2, r2))); far = max(far, np.hypot(*r2)*M.AS)
        miss.append((far, np.sqrt(worst)))            # largest miss in arcsec, and in standard errors (2-D)
    return dict(tid=d.tid(m), T=T, g=g, vis=vis, chi=chi, score=tot+v0, s=s, epoch=TN0+k0*H, el=elements(s), loo=np.array(miss), n0=len(r))
def main():
    D, TR, OUT = sys.argv[1:4]; phase = float(sys.argv[4]) if len(sys.argv) > 4 else 0.; idx = sys.argv[5] if len(sys.argv) > 5 else "idx"; w = int(sys.argv[6]) if len(sys.argv) > 6 else 3; J = []; seen = {}
    for f in [f for q in TR.split(",") for f in sorted(glob.glob(q+"/tracks_*.npz"))]:
        z = np.load(f); tid = z["tid"]; n = z["n"]; p = z["p"]; t0 = z["t0"]; v = z["s"]
        for i in range(len(n)):
            if v[i] < 10 and z["v"][i] < 5: continue    # 4 visits and a low score: nearly all are chance links
            t = tid[i]; J.append((t[t > 0], p[i], t0[i], float(v[i])))
    J.sort(key=lambda x: -len(x[0])); print(len(J), "tracks", flush=True); R = []; t = time.time(); used = {}
    for q in [q for q in os.environ.get("PRIOR", "").split(",") if q]:      # objects followed in an earlier run
        for r in np.load(q, allow_pickle=True)["obj"]:
            for x in r["tid"]: used[int(x)] = 1
    with cf.ProcessPoolExecutor(w, mp_context=mp.get_context("spawn"), initializer=init, initargs=(D, phase, idx)) as e:
        for k in range(0, len(J), 200):                 # tracks already inside a followed object are skipped
            B = [j for j in J[k:k+200] if sum(int(x) in used for x in j[0]) < 0.6*len(j[0])]
            for r in e.map(one, B, chunksize=4):
                if r is None: continue
                R.append(r)
                for x in r["tid"]: used[int(x)] = 1
    R.sort(key=lambda r: (-len(r["tid"]), r["chi"])); keep = []; own = {}
    for r in R:
        if sum(int(x) in own for x in r["tid"]) >= 0.5*len(r["tid"]): continue
        keep.append(r)
        for x in r["tid"]: own[int(x)] = 1
    np.savez(OUT, obj=np.array(keep, dtype=object)); print(len(R), "followed,", len(keep), "objects", round(time.time()-t), "s")
if __name__ == "__main__": main()
