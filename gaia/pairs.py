"""Pairs of detections of one visit (1.776 or 4.228 h apart) that fit a bound object at 5.5 to 30 au.
usage: pairs.py DIR [WORKERS] [PHASE] [SUBDIR] [RED]  -> DIR/pairs/revNNNNN.npz : a, b (transit ids), index of each in its folder file"""
import sys, os, numpy as np, numba as nb, math, concurrent.futures as cf, multiprocessing as mp, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geom as M
SPACING = np.array([[1.7754, 1.7770], [4.2264, 4.2289]]) / 24   # 6 h pairs: 5% of the real ones, most of the false ones
CAP = int(os.environ.get("CAP", 150))             # pairs kept in one 0.84 sq deg cell and folder: those with the brightest faint member
GPAIR = float(os.environ.get('GPAIR', 20.7))          # both members brighter than this on-board G; growth in growlinks.py uses all rows
RMIN, RMAX = float(os.environ.get("RIN", 5.3)), 31.0; DG = 0.6; TOL = 0.35 / M.AS       # allowance for the two position errors
RGRID = 1/np.linspace(1/RMIN, 1/RMAX, 25)
@nb.njit(cache=True, fastmath=True)
def allowed(u1, u2, G1, G2, dt, RG, tol):
    """Is there a barycentric distance at which the transverse speed is below escape speed?"""
    for r in RG:
        c = u1[0]*G1[0]+u1[1]*G1[1]+u1[2]*G1[2]; q = -c+math.sqrt(c*c-(G1[0]**2+G1[1]**2+G1[2]**2)+r*r)
        c = u2[0]*G2[0]+u2[1]*G2[1]+u2[2]*G2[2]; w = -c+math.sqrt(c*c-(G2[0]**2+G2[1]**2+G2[2]**2)+r*r)
        s = 0.
        for k in range(3): s += (G2[k]+w*u2[k]-G1[k]-q*u1[k])**2
        if math.sqrt(s) < math.sqrt(2*M.GM/r)*dt + tol*q: return True
    return False
@nb.njit(cache=True, fastmath=True)
def find(t, u, g, G, n1, SP, RG, dg, tol):
    """Rows sorted by time; the first of a pair is one of the first n1 rows."""
    ia = []; ib = []; n = len(t)
    for s in range(len(SP)):
        lo = 0; hi = 0; cm = math.cos(75*SP[s, 1]*24/M.AS)      # 75 arcsec/h is above every allowed rate
        for i in range(n1):
            while lo < n and t[lo] < t[i]+SP[s, 0]: lo += 1
            if hi < lo: hi = lo
            while hi < n and t[hi] < t[i]+SP[s, 1]: hi += 1
            for j in range(lo, hi):
                if u[i, 0]*u[j, 0]+u[i, 1]*u[j, 1]+u[i, 2]*u[j, 2] < cm: continue
                if abs(g[i]-g[j]) > dg: continue
                if allowed(u[i], u[j], G[i], G[j], t[j]-t[i], RG, tol): ia.append(i); ib.append(j)
    return np.array(ia, np.int64), np.array(ib, np.int64)
def cap(i, j, ra, dec, g):
    """Local magnitude limit: at most CAP pairs a cell. Returns the pairs kept, and cells with their limit in raw g."""
    import healpy as hp
    if len(i) == 0: return i, j, i, i
    px = hp.ang2pix(64, ra[i].astype(float), dec[i].astype(float), nest=True, lonlat=True); f = np.minimum(g[i], g[j])
    o = np.lexsort((-f.astype(int), px)); q = px[o]; st = np.r_[0, np.flatnonzero(np.diff(q)) + 1]; n = np.diff(np.r_[st, len(q)])
    rank = np.arange(len(q)) - np.repeat(st, n); k = rank < CAP; full = n > CAP
    return i[o[k]], j[o[k]], q[st[full]].astype(np.int32), f[o[st[full] + CAP]].astype(np.int16)
def load(f):
    z = np.load(f); g = z["g"]; k = g >= (21-GPAIR)*64; return z["tid"][k], z["ra"][k], z["dec"][k], g[k]
def one(a):
    f, nxt, out, phase = a
    if os.path.exists(out): return None
    tid, ra, dec, g = load(f); n1 = len(tid)
    if n1 == 0:
        np.savez(out, **{k: np.zeros(0, np.int64) for k in ("a", "b", "capcell", "caplim")}, ra=np.zeros((0, 2)), dec=np.zeros((0, 2)), g=np.zeros((0, 2))); return 0, 0
    if nxt:
        x = load(nxt); k = (x[0] >> 17)*2.048e-4 < (tid[-1] >> 17)*2.048e-4 + 6.1*3600
        tid, ra, dec, g = (np.concatenate([p, q[k]]) for p, q in zip((tid, ra, dec, g), x))
    t = M.tid_time(tid); i, j = find(t, M.unit(ra, dec), g/64., M.gaia_pos(t, phase), n1, SPACING, RGRID, DG, TOL)
    i, j, cell, lim = cap(i, j, ra, dec, g)
    np.savez(out + ".tmp.npz", capcell=cell, caplim=lim, a=tid[i], b=tid[j], ra=np.c_[ra[i], ra[j]], dec=np.c_[dec[i], dec[j]], g=np.c_[g[i], g[j]]); os.replace(out + ".tmp.npz", out)
    return n1, len(i)
def main(D, w=4, phase=0.0, sub="pairs", red="red"):
    F = sorted(glob.glob(f"{D}/{red}/rev?????.npz")); os.makedirs(f"{D}/{sub}", exist_ok=True); n = m = 0
    num = [int(f[-9:-4]) for f in F]
    J = [(f, F[k+1] if k+1 < len(F) and num[k+1]-num[k] <= 4 else None, f"{D}/{sub}/" + os.path.basename(f), phase) for k, f in enumerate(F)]
    with cf.ProcessPoolExecutor(w, mp_context=mp.get_context("spawn")) as e:
        for k, r in enumerate(e.map(one, J, chunksize=2)):
            if r: n += r[0]; m += r[1]
            if k % 100 == 0: print(k, len(J), n, "detections", m, "pairs", flush=True)
    print("done", n, m, flush=True)
if __name__ == "__main__":
    a = sys.argv + [None]*5
    main(a[1], int(a[2] or 4), float(a[3] or 0), a[4] or "pairs", a[5] or "red")
