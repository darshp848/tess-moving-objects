"""Link pairs of different visits (gap 0.5 to 190 days) under a grid of distances and radial speeds, fit an orbit,
then grow each link with every detection (also single ones) that falls on the predicted path.
usage: link.py DIR T1 T2 OUT [WORKERS] [PHASE] [PAIRSUB]   window centres from T1 to T2 (days from T0), step 60"""
import sys, os, numpy as np, numba as nb, math, glob, time, pickle, concurrent.futures as cf, multiprocessing as mp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geom as M
HALF, STEP, GAP = (float(x) for x in os.environ.get("LINKWIN", "100 60 190").split())
SIG = 0.07 / M.AS                 # position error per axis used in the fits
DS = 1.3e-3                       # step in 1/r (1/au)
CELL = 300.0                      # arcsec, position cell of the cluster search
RIN = float(os.environ.get("RIN", 5.3))               # nearest distance searched, au
RDF = float(os.environ.get("RDF", 0.7))             # largest radial speed searched, in units of escape speed
REACH = float(os.environ.get("REACH", 400)); GAPMAX = float(os.environ.get("GAPMAX", 260))                     # days of growth on each side
GPAIR = float(os.environ.get('GPAIR', 20.7))                      # both members of a pair must be brighter than this (on-board G); growth uses all rows
def hypotheses():
    H = []
    for s in np.arange(1/31.0, 1/RIN + DS/2, DS):
        r = 1/s; m = RDF*math.sqrt(2*M.GM/r); st = 2*6.5e-4*r*r/HALF; n = max(0, math.ceil(m/st - 0.5))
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
from cells import NXC, OFC, NC, N1, O1, cellof, cells
class Det:
    """Main table and an optional second one (synthetic rows). Row numbers of the second start at len(first)."""
    def __init__(s, D, phase=0.0, idx="idx"):
        n = idx.split("+"); X = []
        for q in n:
            p = f"{D}/{q}/"; X.append([np.memmap(p+"tid.bin", np.int64, "r"), np.memmap(p+"ra.bin", np.float32, "r"), np.memmap(p+"dec.bin", np.float32, "r"), np.memmap(p+"g.bin", np.int16, "r"), np.load(p+"off.npy"), np.load(p+"mask.npy", mmap_mode="r")])
        if len(X) == 1: X.append([np.zeros(0, np.int64), np.zeros(0, np.float32), np.zeros(0, np.float32), np.zeros(0, np.int16), np.zeros_like(X[0][4]), np.zeros((1, 1), np.uint8)])
        s.X = [tuple(np.asarray(y) for y in x) for x in X]; s.n0 = len(s.X[0][0])
        r = np.arange(len(X[0][4])); a = M.tid_time(((r*21600000000000)//204800) << 17); s.rt = a       # time at the start of each revolution
        s.gt = np.arange(-1045., 985., 0.125); s.gG = M.gaia_pos(s.gt, phase)
        s.idx1 = [None, None]
    def rows(s, tid):
        """Row numbers of transit ids."""
        rev = ((tid >> 17)*204800)//21600000000000; out = np.full(len(tid), -1, np.int64)
        for r in np.unique(rev):
            k = np.flatnonzero(rev == r)
            for q, x in enumerate(s.X):
                a, b = x[4][r], x[4][r+1]
                if a == b: continue
                v = np.array(x[0][a:b]); o = np.argsort(v); p = np.minimum(np.searchsorted(v[o], tid[k]), b-a-1); hit = v[o[p]] == tid[k]
                out[k[hit]] = a+o[p[hit]]+(s.n0 if q else 0)
        return out
    def tid(s, r): return np.where(r < s.n0, s.X[0][0][np.minimum(r, s.n0-1)], s.X[1][0][np.maximum(0, r-s.n0)] if len(s.X[1][0]) else 0)
@nb.njit(cache=True, fastmath=True)
def row(X, Y, n0, r, rt, u):
    """Unit vector into u; returns time and G."""
    Z = X if r < n0 else Y; i = r if r < n0 else r-n0
    k = Z[0][i] >> 17; v = (k*204800)//21600000000000; f = (k*204800-v*21600000000000)/21600e9
    a = Z[1][i]*(math.pi/180); d = Z[2][i]*(math.pi/180); c = math.cos(d); u[0] = c*math.cos(a); u[1] = c*math.sin(a); u[2] = math.sin(d)
    return rt[v]+f*(rt[v+1]-rt[v]), 21-Z[3][i]/64.
@nb.njit(cache=True, fastmath=True)
def interpG(t, gt0, dt, gG, o):
    x = (t-gt0)/dt; i = min(max(1, int(x)), len(gG)-3); f = x-i
    for k in range(3):
        a = gG[i-1, k]; b = gG[i, k]; c = gG[i+1, k]; d = gG[i+2, k]
        o[k] = b+0.5*f*(c-a+f*(2*a-5*b+4*c-d+f*(3*(b-c)+d-a)))
@nb.njit(cache=True, fastmath=True)
def findcell(Z, lo, hi, ce, NXC, OFC):
    while lo < hi:
        m = (lo+hi)//2
        if cellof(Z[1][m], Z[2][m], NXC, OFC) < ce: lo = m+1
        else: hi = m
    return lo
@nb.njit(cache=True, fastmath=True)
def grow(det, nd, p, A, t0, G0, sig, X, Y, n0, rt, gt0, gdt, gG, NXC, OFC, N1, O1, reach, amax, gate, cellarea, emax):
    """det: member rows, nd their number. Adds rows on the predicted path, nearest in time first, with a new fit after
    each. A row counts only where the error ellipse is expected to hold less than emax chance rows. Returns nd, chi2 and
    the sum of ln(1/expected chance rows) of the added rows."""
    AS = 206264.80624709636; o = np.empty(2); o1 = np.empty(2); q = np.empty(6); Gt = np.empty(3); st = np.array([1e-6, 1e-6, 1e-5, 1e-7, 1e-7, 1e-6]); u = np.empty(3)
    dl = np.zeros((2*M.NK+1, 3)); t9 = T9 = 0.
    U = np.empty((200, 3)); T = np.empty(200); GG = np.empty((200, 3)); d2r = math.pi/180; tot = 0.; gs = 0.; JC = np.empty((2, 6)); J = np.empty((6, 2)); W = np.empty((2, 3)); wn = -99
    for i in range(nd):
        T[i], g = row(X, Y, n0, det[i], rt, u); U[i] = u; interpG(T[i], gt0, gdt, gG, Gt); M.shift(T[i], t0, dl, Gt); GG[i] = Gt; gs += g
    chi, N = M.fit(U[:nd], T[:nd], GG[:nd], p, A, t0, G0, sig, 8)
    if chi > 1e90: return nd, chi, tot
    ta = T[:nd].min(); tb = T[:nd].max(); tmin = ta; tmax = tb; C = np.linalg.inv(N); nr = len(rt)-1; two = Y[4][-1] > 0
    kl = np.searchsorted(rt, tmin, side='right')-1; kh = np.searchsorted(rt, tmax, side='right')-1; nin = kh-kl+1; Lb = kl-1; R = kh+1; cnt = 0; goL = True; goR = True
    while True:
        if cnt < nin: b = kl+cnt; cnt += 1
        else:
            if goL and (Lb < 0 or tmin-rt[Lb] > reach or ta-rt[Lb] > GAPMAX): goL = False
            if goR and (R >= nr or rt[R]-tmax > reach or rt[R]-tb > GAPMAX): goR = False
            if not goL and not goR: break
            if goL and (not goR or ta-rt[Lb] < rt[R]-tb): b = Lb; Lb -= 1
            else: b = R; R += 1
        if X[4][b+1]-X[4][b]+Y[4][b+1]-Y[4][b] == 0: continue
        tc = 0.5*(rt[b]+rt[b+1]); w0 = b//16
        if wn == -99 and (ta < t9-3 or tb > T9+3 or T9 == t9):  # orbit known better: neglected motion again, fit again
            t9 = ta; T9 = tb; M.perturb(p, A, t0, G0, max(ta-GAPMAX-5, tmin-reach-5), min(tb+GAPMAX+5, tmax+reach+5), dl)
            for i in range(nd): interpG(T[i], gt0, gdt, gG, Gt); M.shift(T[i], t0, dl, Gt); GG[i] = Gt
            q[:] = p; c2, N2 = M.fit(U[:nd], T[:nd], GG[:nd], q, A, t0, G0, sig, 4)
            if c2 < 1e90: p[:] = q; chi = c2; N = N2; C = np.linalg.inv(N)
        if w0 != wn:                                    # coarse path: straight between places 4 days apart, good to 30 arcsec
            for k in range(2):
                tw = rt[b]+(w0*16+k*16-b)*0.25
                interpG(tw, gt0, gdt, gG, Gt); M.shift(tw, t0, dl, Gt); M.model(p, A, t0, G0, tw, Gt, o)
                for m in range(3): W[k, m] = A[2, m]+o[0]*A[0, m]+o[1]*A[1, m]
            wn = w0
        f = (b+0.5)/16-w0; x = W[0, 0]*(1-f)+W[1, 0]*f; y = W[0, 1]*(1-f)+W[1, 1]*f; z = W[0, 2]*(1-f)+W[1, 2]*f; h = math.sqrt(x*x+y*y+z*z)
        dc = math.asin(z/h)/d2r; rc = (math.atan2(y, x)/d2r) % 360; j = min(179, int(dc+90)); c1 = O1[j]+min(N1[j]-1, int(rc*N1[j]/360))
        if not (X[5][b, c1 >> 3] >> (c1 & 7)) & 1: continue
        # exact place and error ellipse at the middle of this revolution
        interpG(tc, gt0, gdt, gG, Gt); M.shift(tc, t0, dl, Gt); M.model(p, A, t0, G0, tc, Gt, o)
        for k in range(6):
            q[:] = p; q[k] += st[k]; M.model(q, A, t0, G0, tc, Gt, o1); JC[0, k] = (o1[0]-o[0])/st[k]; JC[1, k] = (o1[1]-o[1])/st[k]
        s00 = sig*sig; s11 = sig*sig; s01 = 0.
        for k in range(6):
            for m in range(6): s00 += JC[0, k]*C[k, m]*JC[0, m]; s11 += JC[1, k]*C[k, m]*JC[1, m]; s01 += JC[0, k]*C[k, m]*JC[1, m]
        major = math.sqrt(0.5*(s00+s11)+math.sqrt(0.25*(s00-s11)**2+s01**2))*AS
        if major > amax: continue
        x = A[2, 0]+o[0]*A[0, 0]+o[1]*A[1, 0]; y = A[2, 1]+o[0]*A[0, 1]+o[1]*A[1, 1]; z = A[2, 2]+o[0]*A[0, 2]+o[1]*A[1, 2]
        h = math.sqrt(x*x+y*y+z*z); x /= h; y /= h; z /= h; dc = math.asin(z)/d2r; rc = (math.atan2(y, x)/d2r) % 360; pad = (150+4*major)/3600
        cosp = 1-0.5*(pad*1.42*d2r)**2
        while True:                                     # take the best row of this revolution, fit again, look again
            best = gate; br = -1; be = 1.; bt = 0.; bg = 0.
            for jd in range(max(0, int((dc-pad+90)*4)), min(719, int((dc+pad+90)*4))+1):
                cd = max(0.01, math.cos(min(89.5, abs(jd*0.25-89.875))*d2r)); dx = min(179.9, pad/cd); c0 = int(math.floor((rc-dx)*NXC[jd]/360)); c2_ = int(math.floor((rc+dx)*NXC[jd]/360)); last = -1
                if c2_-c0 >= NXC[jd]: c2_ = c0+NXC[jd]-1
                for cc in range(c0, c2_+1):
                    ce = OFC[jd]+cc % NXC[jd]
                    ntot = 0                            # rows of both tables count as background
                    for ds in range(2 if two else 1):
                        Z = X if ds == 0 else Y; hi = Z[4][b+1]
                        if Z[4][b] < hi: ntot += findcell(Z, Z[4][b], hi, ce+1, NXC, OFC)-findcell(Z, Z[4][b], hi, ce, NXC, OFC)
                    dens = max(ntot, 1)/cellarea
                    for ds in range(2 if two else 1):
                        Z = X if ds == 0 else Y; hi = Z[4][b+1]
                        if Z[4][b] == hi: continue
                        r = findcell(Z, Z[4][b], hi, ce, NXC, OFC); r1 = r
                        while r1 < hi and cellof(Z[1][r1], Z[2][r1], NXC, OFC) == ce: r1 += 1
                        for r0 in range(r, r1):
                            rr = r0 if ds == 0 else r0+n0; g = 21-Z[3][r0]/64.
                            if abs(g-gs/nd) > 0.9 or abs(Z[2][r0]-dc) > pad: continue
                            tt, g = row(X, Y, n0, rr, rt, u)
                            if u[0]*x+u[1]*y+u[2]*z < cosp: continue
                            dup = False
                            for i in range(nd):
                                if abs(T[i]-tt) < 0.02: dup = True
                            if dup: continue
                            interpG(tt, gt0, gdt, gG, Gt); M.shift(tt, t0, dl, Gt); M.model(p, A, t0, G0, tt, Gt, o)
                            zz = u[0]*A[2, 0]+u[1]*A[2, 1]+u[2]*A[2, 2]; e0 = (u[0]*A[0, 0]+u[1]*A[0, 1]+u[2]*A[0, 2])/zz-o[0]; e1 = (u[0]*A[1, 0]+u[1]*A[1, 1]+u[2]*A[1, 2])/zz-o[1]
                            D = s00*s11-s01*s01; mah = (s11*e0*e0-2*s01*e0*e1+s00*e1*e1)/D; ex = math.pi*gate*math.sqrt(max(D, 0.))*AS*AS*dens
                            if mah < best and ex < emax: best = mah; br = rr; be = ex; bt = tt; bg = g
            if br < 0 or nd >= 190: break
            det[nd] = br; tt, g = row(X, Y, n0, br, rt, u); T[nd] = tt; U[nd] = u; interpG(tt, gt0, gdt, gG, Gt); M.shift(tt, t0, dl, Gt); GG[nd] = Gt; q[:] = p
            c2, N2 = M.fit(U[:nd+1], T[:nd+1], GG[:nd+1], q, A, t0, G0, sig, 4)
            if c2 > 1e90 or c2-chi > gate+4: break
            p[:] = q; chi = c2; N = N2; C = np.linalg.inv(N); gs += g; nd += 1; wn = -99
            tot += -math.log(min(1., be)); ta = min(ta, tt); tb = max(tb, tt)
            s00 = sig*sig; s11 = sig*sig; s01 = 0.
            for k in range(6):
                for m in range(6): s00 += JC[0, k]*C[k, m]*JC[0, m]; s11 += JC[1, k]*C[k, m]*JC[1, m]; s01 += JC[0, k]*C[k, m]*JC[1, m]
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
        day = np.interp(int(f[-9:-4])*21600e9, M._o[:, 0], M._o[:, 1])+M.J2010-M.T0
        if abs(day-tref) > HALF+3: continue
        z = np.load(f)
        if len(z["a"]) == 0: continue
        e = M.tid_time(z["a"][[0, -1]])
        if max(e) < tref-HALF-2 or min(e) > tref+HALF+2: continue
        Z.append((z["a"], z["b"], z["ra"], z["dec"], z["g"]))
    if not Z: return None
    a, b, ra, dec, g = (np.concatenate(x) for x in zip(*Z)); t1 = M.tid_time(a); k = (abs(t1-tref) < HALF) & (g.min(1) >= (21-GPAIR)*64)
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
