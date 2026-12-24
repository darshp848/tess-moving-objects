"""Link pairs of different visits (gap 0.5 to 60 days) under a grid of distances and radial speeds, fit an orbit,
then grow each link with every detection (also single ones) that falls on the predicted path.
usage: link.py DIR T1 T2 OUT [WORKERS] [PHASE] [PAIRSUB]   window centres from T1 to T2 (days from T0), step 30"""
import sys, os, numpy as np, numba as nb, math, glob, time, pickle, concurrent.futures as cf, multiprocessing as mp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geom as M
HALF, STEP, GAP = 45.0, 30.0, 60.0
SIG = 0.07 / M.AS                 # position error per axis used in the fits
DS = 1.3e-3                       # step in 1/r (1/au)
CELL = 300.0                      # arcsec, position cell of the cluster search
REACH = 160.0                     # days of growth on each side
def hypotheses():
    H = []
    for s in np.arange(1/31.0, 1/5.3 + DS/2, DS):
        r = 1/s; m = 0.8*math.sqrt(2*M.GM/r); st = 2*6.5e-4*r*r/HALF; n = max(0, math.ceil(m/st - 0.5))
        for k in range(-n, n+1): H.append((r, k*st if n else 0.0))
    return np.array(H)
@nb.njit(cache=True, fastmath=True)
def cross(u, G, r):
    c = u[0]*G[0]+u[1]*G[1]+u[2]*G[2]
    return -c+math.sqrt(c*c-(G[0]**2+G[1]**2+G[2]**2)+r*r)
@nb.njit(cache=True, fastmath=True)
def states(u1, u2, G1, G2, t1, t2, r0, rd, tref, slo, shi, idx, S):
    """Direction and scaled velocity at tref for the pairs that are bound under this hypothesis; returns their number."""
    n = 0; X = np.empty(3); V = np.empty(3); s0 = 1/r0; acc = -0.3*M.GM/r0**2
    for i in range(len(t1)):
        if s0 < slo[i] or s0 > shi[i]: continue
        a = t1[i]-tref; b = t2[i]-tref
        ra = r0+rd*a+0.5*acc*a*a; rb = r0+rd*b+0.5*acc*b*b
        qa = cross(u1[i], G1[i], ra); qb = cross(u2[i], G2[i], rb); dt = b-a; v2 = 0.
        for k in range(3):
            pa = G1[i, k]+qa*u1[i, k]; pb = G2[i, k]+qb*u2[i, k]
            X[k] = 0.5*(pa+pb); V[k] = (pb-pa)/dt; v2 += V[k]**2
        r = 0.5*(ra+rb)
        if v2 > 2*M.GM/r*1.02 + (2e-5*r)**2: continue
        # f and g series, good to under 1 arcsec for 45 days beyond 5 au
        tau = -0.5*(a+b); r3 = 1/(r*r*r); m = M.GM*r3*tau; vr = X[0]*V[0]+X[1]*V[1]+X[2]*V[2]; q = 0.
        e = vr/(r*r); f = 1-0.5*m*tau+0.5*m*tau*tau*e; g = tau-m*tau*tau/6; fd = -m+1.5*m*tau*e; gd = 1-0.5*m*tau
        for k in range(3): S[n, k] = f*X[k]+g*V[k]; S[n, 3+k] = fd*X[k]+gd*V[k]; q += S[n, k]**2
        q = 1/math.sqrt(q)
        for k in range(6): S[n, k] *= q
        idx[n] = i; n += 1
    return n
@nb.njit(cache=True, fastmath=True)
def cluster(S, idx, n, t1, t2, gm, tref, cellr, sg, tolp, tolv, gap, out, nout):
    """Pairs of pairs that agree in place and velocity. Appends index couples to out."""
    dvmax = (3.5*1.4143*sg/0.0739+tolv)**2            # loosest case: two 1.775 h pairs
    ky = np.empty(n, np.int64); NB = 1 << 20; nr = int(math.pi/cellr)+3; ct = np.empty(nr); al = np.empty(n)
    for i in range(nr): ct[i] = max(1e-3, math.cos((i+0.5)*cellr-1.5707963267948966))/cellr
    for i in range(n):
        iy = int((math.asin(min(1., max(-1., S[i, 2])))+1.5707963267948966)/cellr); al[i] = math.atan2(S[i, 1], S[i, 0])+math.pi
        ky[i] = iy*NB+int(al[i]*ct[iy])
    o = np.argsort(ky); ks = ky[o]; nx = 0
    for p in range(n):
        i = o[p]; iy = ks[p]//NB; k0 = ks[p]+1; k1 = (iy+1)*NB+int(al[i]*ct[iy+1])
        while nx < n and ks[nx] < k1-1: nx += 1
        for half in range(2):
            lo = p+1 if half == 0 else nx; top = k0 if half == 0 else k1+1
            while lo < n and ks[lo] <= top:
                j = o[lo]; lo += 1; dv = 0.
                for k in range(3): dv += (S[i, 3+k]-S[j, 3+k])**2
                if dv > dvmax: continue
                I = idx[i]; J = idx[j]
                if J < I: I, J = J, I
                ti = 0.5*(t1[I]+t2[I]); tj = 0.5*(t1[J]+t2[J]); dt = abs(ti-tj)
                if dt < 0.5 or dt > gap or abs(gm[I]-gm[J]) > 0.8: continue
                si = sg/(t2[I]-t1[I]); sj = sg/(t2[J]-t1[J])
                if dv > (3.5*math.sqrt(si*si+sj*sj)+tolv)**2: continue
                dp = 0.
                for k in range(3): dp += (S[i, k]-S[j, k])**2
                if dp > (3.5*math.sqrt((si*(ti-tref))**2+(sj*(tj-tref))**2)+tolp)**2: continue
                if nout >= len(out): return nout
                out[nout, 0] = I; out[nout, 1] = J; nout += 1
    return nout
# ---------------------------------------------------------------- growth
NR = 720; RCELL = 0.25
_c = np.maximum(np.cos(np.radians(np.arange(NR)*RCELL-90)), np.cos(np.radians(np.arange(1, NR+1)*RCELL-90)))
NXC = np.maximum(1, np.ceil(360*_c/RCELL)).astype(np.int64); OFC = np.r_[0, np.cumsum(NXC)].astype(np.int64); NC = OFC[-1]
TB = 0.25
@nb.njit(cache=True)
def cellof(ra, dec, NXC, OFC):
    j = min(719, max(0, int((dec+90)/0.25))); return OFC[j]+min(NXC[j]-1, int((ra % 360)*NXC[j]/360))
@nb.njit(cache=True)
def cells(ra, dec, NXC, OFC):
    o = np.empty(len(ra), np.int64)
    for i in range(len(ra)): o[i] = cellof(ra[i], dec[i], NXC, OFC)
    return o
class Det:
    """All detections of a stretch of time, ordered by time bin and sky cell."""
    def __init__(s, D, ta, tb, phase=0.0, red="red"):
        T = []; X = []
        for f in sorted(glob.glob(f"{D}/{red}/rev?????.npz")):
            z = np.load(f); tid = z["tid"]
            if len(tid) == 0: continue
            e = M.tid_time(tid[[0, -1]])
            if e[1] < ta or e[0] > tb: continue
            X.append((tid, z["ra"], z["dec"], z["g"]))
        s.tid, s.ra, s.dec, g = (np.concatenate(x) for x in zip(*X)); s.g = (g/64.).astype(np.float32); s.t = M.tid_time(s.tid)
        b = np.floor((s.t-ta)/TB).astype(np.int64); k = b*NC+cells(s.ra.astype(float), s.dec.astype(float), NXC, OFC); o = np.argsort(k, kind="stable")
        s.tid, s.ra, s.dec, s.g, s.t = s.tid[o], s.ra[o], s.dec[o], s.g[o], s.t[o]; s.key = k[o]
        s.b0 = np.searchsorted(s.key, np.arange(0, b.max()+2)*NC); s.t0 = ta; s.nb = int(b.max()+1)
        s.gt = np.arange(ta-1, tb+1.01, TB/2); s.gG = M.gaia_pos(s.gt, phase); s.phase = phase
@nb.njit(cache=True, fastmath=True)
def interpG(t, gt0, dt, gG, o):
    x = (t-gt0)/dt; i = min(max(1, int(x)), len(gG)-3); f = x-i
    for k in range(3):
        a = gG[i-1, k]; b = gG[i, k]; c = gG[i+1, k]; d = gG[i+2, k]
        o[k] = b+0.5*f*(c-a+f*(2*a-5*b+4*c-d+f*(3*(b-c)+d-a)))
@nb.njit(cache=True, fastmath=True)
def grow(det, nd, p, A, t0, G0, sig, dt, dra, ddec, dg, key, b0, tb0, nbins, gt0, gdt, gG, NXC, OFC, NCt, reach, amax, dens, gate, mem, score):
    """det: member rows (sorted by time), nd their number. Adds rows on the path. Returns nd, chi2, sum of ln(1/expected)."""
    AS = 206264.80624709636; o = np.empty(2); o1 = np.empty(2); q = np.empty(6); Gt = np.empty(3); st = np.array([1e-6, 1e-6, 1e-5, 1e-7, 1e-7, 1e-6])
    U = np.empty((400, 3)); T = np.empty(400); GG = np.empty((400, 3)); d2r = math.pi/180; tot = 0.; chi = 0.
    def_g = 0.
    for i in range(nd):
        r = det[i]; T[i] = dt[r]; c = math.cos(ddec[r]*d2r); U[i, 0] = c*math.cos(dra[r]*d2r); U[i, 1] = c*math.sin(dra[r]*d2r); U[i, 2] = math.sin(ddec[r]*d2r)
        interpG(T[i], gt0, gdt, gG, Gt); GG[i] = Gt; def_g += dg[r]
    chi, N = M.fit(U[:nd], T[:nd], GG[:nd], p, A, t0, G0, sig, 8)
    if chi > 1e90: return nd, chi, tot
    tmin = T[0]; tmax = T[0]
    for i in range(nd): tmin = min(tmin, T[i]); tmax = max(tmax, T[i])
    ta = tmin; tb = tmax
    C = np.linalg.inv(N); J = np.empty((6, 2))
    # order of the time bins: first inside the arc, then outward, nearer side first
    kl = int(math.floor((tmin-tb0)/0.25)); kh = int(math.floor((tmax-tb0)/0.25)); nin = kh-kl+1; L = kl-1; R = kh+1; cnt = 0; goL = True; goR = True
    while True:
        if cnt < nin: b = kl+cnt; cnt += 1
        else:
            if tmin-(tb0+L*0.25) > reach or L < 0 or ta-(tb0+L*0.25) > 130: goL = False
            if (tb0+R*0.25)-tmax > reach or R >= nbins or (tb0+R*0.25)-tb > 130: goR = False
            if not goL and not goR: break
            if goL and (not goR or ta-(tb0+L*0.25) < (tb0+R*0.25)-tb): b = L; L -= 1; left = True
            else: b = R; R += 1; left = False
        if b < 0 or b >= nbins or b0[b+1] == b0[b]: continue
        tc = tb0+(b+0.5)*0.25; interpG(tc, gt0, gdt, gG, Gt); M.model(p, A, t0, G0, tc, Gt, o)
        x = A[2, 0]+o[0]*A[0, 0]+o[1]*A[1, 0]; y = A[2, 1]+o[0]*A[0, 1]+o[1]*A[1, 1]; z = A[2, 2]+o[0]*A[0, 2]+o[1]*A[1, 2]
        h = math.sqrt(x*x+y*y+z*z); x /= h; y /= h; z /= h
        dc = math.asin(z)/d2r; rc = math.atan2(y, x)/d2r; pad = (150+amax)/3600; cd = max(0.02, math.cos(min(89., abs(dc)+pad)*d2r)); have = False
        seen0 = -1; seen1 = -1; seen2 = -1; seen3 = -1
        for w in range(4):
            de = min(89.999, max(-89.999, dc+(pad if w & 1 else -pad))); ce = cellof(rc+(pad/cd if w & 2 else -pad/cd), de, NXC, OFC)
            if ce == seen0 or ce == seen1 or ce == seen2: continue
            if w == 0: seen0 = ce
            elif w == 1: seen1 = ce
            elif w == 2: seen2 = ce
            kk = b*NCt+ce; lo = b0[b]; hi = b0[b+1]
            while lo < hi:
                m = (lo+hi)//2
                if key[m] < kk: lo = m+1
                else: hi = m
            r = lo; e = b0[b+1]; gm = def_g/nd
            while r < e and key[r] == kk:
                r0 = r; r += 1
                if abs(dg[r0]-gm) > 0.9: continue
                c = math.cos(ddec[r0]*d2r); u0 = c*math.cos(dra[r0]*d2r); u1 = c*math.sin(dra[r0]*d2r); u2 = math.sin(ddec[r0]*d2r)
                if u0*x+u1*y+u2*z < 1-0.5*(pad*1.5*d2r)**2: continue
                # full test
                interpG(dt[r0], gt0, gdt, gG, Gt); M.model(p, A, t0, G0, dt[r0], Gt, o)
                zz = u0*A[2, 0]+u1*A[2, 1]+u2*A[2, 2]; e0 = (u0*A[0, 0]+u1*A[0, 1]+u2*A[0, 2])/zz-o[0]; e1 = (u0*A[1, 0]+u1*A[1, 1]+u2*A[1, 2])/zz-o[1]
                if e0*e0+e1*e1 > (amax*3/AS)**2: continue
                dup = False
                for i in range(nd):
                    if det[i] == r0 or abs(T[i]-dt[r0]) < 0.02: dup = True
                if dup: continue
                for k in range(6):
                    q[:] = p; q[k] += st[k]; M.model(q, A, t0, G0, dt[r0], Gt, o1); J[k, 0] = (o1[0]-o[0])/st[k]; J[k, 1] = (o1[1]-o[1])/st[k]
                s00 = sig*sig; s11 = sig*sig; s01 = 0.
                for k in range(6):
                    for m in range(6): s00 += J[k, 0]*C[k, m]*J[m, 0]; s11 += J[k, 1]*C[k, m]*J[m, 1]; s01 += J[k, 0]*C[k, m]*J[m, 1]
                D = s00*s11-s01*s01; mah = (s11*e0*e0-2*s01*e0*e1+s00*e1*e1)/D
                area = math.pi*gate*math.sqrt(max(D, 0.))*AS*AS; major = math.sqrt(0.5*(s00+s11)+math.sqrt(0.25*(s00-s11)**2+s01**2))*AS
                if major > amax or mah > gate or nd >= 390: continue
                det[nd] = r0; T[nd] = dt[r0]; U[nd, 0] = u0; U[nd, 1] = u1; U[nd, 2] = u2; GG[nd] = Gt
                q[:] = p; c2, N2 = M.fit(U[:nd+1], T[:nd+1], GG[:nd+1], q, A, t0, G0, sig, 5)
                if c2 > 1e90 or c2-chi > gate+4: continue
                p[:] = q; chi = c2; N = N2; C = np.linalg.inv(N); def_g += dg[r0]; nd += 1; gm = def_g/nd
                tot += -math.log(min(1., area*dens)); ta = min(ta, dt[r0]); tb = max(tb, dt[r0]); have = True
                M.model(p, A, t0, G0, tc, Gt, o)
    return nd, chi, tot
@nb.njit(cache=True, fastmath=True)
def srange(u1, u2, G1, G2, dt, sg, S, lo, hi):
    for i in range(len(dt)):
        lo[i] = 9.; hi[i] = -9.
        for s in S:
            r = 1/s; a = cross(u1[i], G1[i], r); b = cross(u2[i], G2[i], r); v = 0.
            for k in range(3): v += (G2[i, k]+b*u2[i, k]-G1[i, k]-a*u1[i, k])**2
            if math.sqrt(v)/dt[i] < math.sqrt(2*M.GM/r)*1.03+4*sg*r/dt[i]+8e-4:       # 8e-4: room for a changing distance
                lo[i] = min(lo[i], s-3e-3); hi[i] = max(hi[i], s+3e-3)
def window(a):
    tref, D, phase, sub, out, red = a
    if os.path.exists(out): return None
    tm = time.time(); Z = []
    for f in sorted(glob.glob(f"{D}/{sub}/rev?????.npz")):
        z = np.load(f)
        if len(z["a"]) == 0: continue
        e = M.tid_time(z["a"][[0, -1]])
        if max(e) < tref-HALF-2 or min(e) > tref+HALF+2: continue
        Z.append((z["a"], z["b"], z["ra"], z["dec"], z["g"]))
    if not Z: return None
    a, b, ra, dec, g = (np.concatenate(x) for x in zip(*Z)); t1 = M.tid_time(a); k = abs(t1-tref) < HALF
    a, b, ra, dec, g, t1 = a[k], b[k], ra[k], dec[k], g[k], t1[k]; t2 = M.tid_time(b); gm = g.mean(1)/64
    u1, u2 = M.unit(ra[:, 0], dec[:, 0]), M.unit(ra[:, 1], dec[:, 1]); G1, G2 = M.gaia_pos(t1, phase), M.gaia_pos(t2, phase); n = len(a)
    lo = np.empty(n); hi = np.empty(n); srange(u1, u2, G1, G2, t2-t1, SIG*1.4142, np.arange(1/31., 1/5.2, 2.6e-3), lo, hi)
    S = np.empty((n, 6)); idx = np.empty(n, np.int64); buf = np.empty((5_000_000, 2), np.int64); K = np.zeros(0, np.int64); HH = np.zeros(0, np.int32); H = hypotheses(); surv = 0
    for h, (r, rd) in enumerate(H):
        m = states(u1, u2, G1, G2, t1, t2, r, rd, tref, lo, hi, idx, S); surv += m
        c = cluster(S, idx, m, t1, t2, gm, tref, CELL/M.AS, SIG*1.4142, 60/M.AS, 2.5/M.AS, GAP, buf, 0)
        if c == len(buf): print("BUFFER FULL", tref, r, rd, flush=True)
        kk = buf[:c, 0]*n+buf[:c, 1]; K = np.concatenate([K, kk]); HH = np.concatenate([HH, np.full(c, h, np.int32)])
        if len(K) > 20_000_000 or h == len(H)-1: K, i = np.unique(K, return_index=True); HH = HH[i]
    tc = time.time()-tm
    info = dict(tref=tref, pairs=n, surv=surv, hyp=len(H), couples=len(K), t_link=round(tc, 1))
    I, J = K//n, K % n
    seeds = dict(a1=a[I], b1=b[I], a2=a[J], b2=b[J], r=H[HH, 0], rd=H[HH, 1])
    np.savez(out + ".tmp.npz", **seeds); os.replace(out + ".tmp.npz", out); return info
def main():
    D = sys.argv[1]; T1, T2 = float(sys.argv[2]), float(sys.argv[3]); O = sys.argv[4]; w = int(sys.argv[5]) if len(sys.argv) > 5 else 4
    phase = float(sys.argv[6]) if len(sys.argv) > 6 else 0.0; sub = sys.argv[7] if len(sys.argv) > 7 else "pairs"; red = sys.argv[8] if len(sys.argv) > 8 else "red"
    os.makedirs(O, exist_ok=True); J = [(t, D, phase, sub, f"{O}/seeds_{int(t):+05d}.npz", red) for t in np.arange(T1, T2+0.1, STEP)]
    with cf.ProcessPoolExecutor(w, mp_context=mp.get_context("spawn")) as e:
        for r in e.map(window, J): print(r, flush=True)
if __name__ == "__main__": main()
