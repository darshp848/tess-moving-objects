"""Synthetic objects at 5.5 to 30 au put into Gaia's real scan pattern, for recovery tests.

usage: inject.py make  DIR OUT.npz [N] [SEED] [nostars]     draw orbits, find transits, keep detections
       inject.py merge DIR INJ.npz OUTDIR                    DIR/red/rev?????.npz plus the synthetic rows -> OUTDIR/red
       inject.py check DIR                                   transit times of known Centaurs (orbit fitted to their detections)
       inject.py show  DIR INJ.npz                           counts and visit pattern next to the known Centaurs
DIR (normally work) holds scanlaw.npy, planets.npy, sso/, stars/; Gaia's place and the clock come from geom.py (GAIA_WORK).
The field geometry (scan angle convention, 1752 arcsec along-scan offset, CCD row pitch) follows session C's crossing
finder (origin/gaia-c, gaia/c/cross.py, geo.py, match.py). The pixel scale was fitted here to 200,000 known detections.

What is in: Sun and four giant planets, light time, scan law, log gaps over 2 h, gaps between CCD rows, p(G) from
gaia/pdet.csv, stars within 0.5 arcsec, and reduce.py's rule against two detections at one place in one folder.
What is not in: phase function, reduce.py's demand for a "single" entry of all_source (a real loss, to be measured),
and gaps in the log shorter than 2 h."""
import sys, os, glob, math, time, numpy as np, numba as nb
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geom as M
import tiles as T
GMS = 2.9591220828559e-4
GMB = np.array([GMS*(1+5.977e-6), 2.825345909524226e-7, 8.459715185680659e-8, 1.292024916781969e-8, 1.524358900784276e-8])
GMT = GMB.sum(); EPS = math.radians(23.43927944)
JD1, JD2 = 2456863.0, 2458869.0; JDM = 2457865.5            # start, end and middle of the log
AL0 = 1752.0/M.AS; PIX = 4.905e-5                            # rad; degrees per across-scan pixel
ROW0 = np.array([[.18420, .08440, -.01640, -.11620, -.21350, -.31130, -.41040], [.31200, .21350, .11430, .01540, -.08360, -.18280, -.28180]])
PXMIN, PXMAX = 19, 1976                                      # pixels seen in the log
VGAP = 0.5                                                   # days: a longer pause starts a new visit
DTG = 0.5                                                    # days: grid of apparent places
FIELDS = ("tid", "ra", "dec", "g")

# ---------------------------------------------------------------- motion
class Planets:
    def __init__(s, D):
        P = np.load(D+"/planets.npy"); s.t = P[0, :, 0]; s.p = np.ascontiguousarray(P[:, :, 1:4]); s.im = int(np.argmin(abs(s.t-JDM)))
@nb.njit(cache=True, fastmath=True)
def _acc(x, P, k, GMB, a):
    a[:] = 0
    for b in range(5):
        d0 = P[b, k, 0]-x[0]; d1 = P[b, k, 1]-x[1]; d2 = P[b, k, 2]-x[2]; r2 = d0*d0+d1*d1+d2*d2; f = GMB[b]/(r2*math.sqrt(r2))
        a[0] += f*d0; a[1] += f*d1; a[2] += f*d2
@nb.njit(cache=True, fastmath=True)
def integrate(S0, k0, ka, kb, P, GMB, h):
    """Runge-Kutta 4, step 2h between planet nodes. S0 (n,6) at node k0; returns states at nodes ka..kb (every second one)."""
    n = len(S0); m = (kb-ka)//2+1; O = np.empty((n, m, 6)); a1 = np.empty(3); a2 = np.empty(3); a3 = np.empty(3); a4 = np.empty(3)
    for i in range(n):
        for sg in (1, -1):
            x = S0[i, :3].copy(); v = S0[i, 3:].copy(); k = k0; H = 2*h*sg
            while True:
                if ka <= k <= kb: O[i, (k-ka)//2, :3] = x; O[i, (k-ka)//2, 3:] = v
                if (sg > 0 and k >= kb) or (sg < 0 and k <= ka): break
                _acc(x, P, k, GMB, a1); v2 = v+0.5*H*a1; _acc(x+0.5*H*v, P, k+sg, GMB, a2)
                v3 = v+0.5*H*a2; _acc(x+0.5*H*v2, P, k+sg, GMB, a3); v4 = v+H*a3; _acc(x+H*v3, P, k+2*sg, GMB, a4)
                x = x+H/6*(v+2*v2+2*v3+v4); v = v+H/6*(a1+2*a2+2*a3+a4); k += 2*sg
    return O
class Orbits:
    """States over the mission for S0 (n,6), barycentric equatorial au and au/day at planet node k0."""
    def __init__(s, S0, k0, pl):
        ka = int(np.searchsorted(pl.t, JD1-20)); kb = int(np.searchsorted(pl.t, JD2+20)); ka += (k0-ka) % 2; kb += (kb-ka) % 2
        s.t0 = pl.t[ka]-M.T0; s.h = 2*(pl.t[1]-pl.t[0]); s.S = integrate(np.ascontiguousarray(S0, float), k0, ka, kb, pl.p, GMB, pl.t[1]-pl.t[0])
    def at(s, i, t):
        """Place of objects i at times t (days TDB from geom.T0): Hermite between 4-day nodes."""
        x = (t-s.t0)/s.h; k = np.clip(np.floor(x).astype(int), 0, s.S.shape[1]-2); f = (x-k)[..., None]; a = s.S[i, k]; b = s.S[i, k+1]
        return (2*f**3-3*f**2+1)*a[..., :3]+(f**3-2*f**2+f)*s.h*a[..., 3:]+(3*f**2-2*f**3)*b[..., :3]+(f**3-f**2)*s.h*b[..., 3:]
    def seen(s, i, t, G=None):
        """Direction from Gaia (light time as in geom.model), barycentric distance and distance from Gaia."""
        if G is None: G = M.gaia_pos(t)
        X = s.at(i, t); d = np.linalg.norm(X-G, axis=-1)
        for _ in range(2): X = s.at(i, t-d/M.CL); d = np.linalg.norm(X-G, axis=-1)
        return (X-G)/d[..., None], np.linalg.norm(X, axis=-1), d
def ecl2eq(v):
    c, s = math.cos(EPS), math.sin(EPS); return np.stack([v[..., 0], c*v[..., 1]-s*v[..., 2], s*v[..., 1]+c*v[..., 2]], -1)
def state(q, e, inc, om, w, f):
    """Barycentric equatorial state from perihelion distance, eccentricity, angles (rad, ecliptic) and true anomaly."""
    p = q*(1+e); r = p/(1+e*np.cos(f)); k = np.sqrt(GMT/p)
    x = np.stack([r*np.cos(f), r*np.sin(f), 0*r], -1); v = np.stack([-k*np.sin(f), k*(e+np.cos(f)), 0*r], -1)
    cO, sO, ci, si, cw, sw = np.cos(om), np.sin(om), np.cos(inc), np.sin(inc), np.cos(w), np.sin(w)
    R = np.stack([np.stack([cO*cw-sO*sw*ci, -cO*sw-sO*cw*ci, sO*si], -1), np.stack([sO*cw+cO*sw*ci, -sO*sw+cO*cw*ci, -cO*si], -1), np.stack([sw*si, cw*si, ci], -1)], -2)
    return np.concatenate([ecl2eq((R @ x[..., None])[..., 0]), ecl2eq((R @ v[..., None])[..., 0])], -1)
def draw(n, rng, pl):
    """Orbits at the middle of the log. r is fixed first; the rest is drawn again until the object stays beyond 5.3 au."""
    r = np.exp(rng.uniform(math.log(5.5), math.log(30), n)); near = rng.random(n) < 0.05; iso = rng.random(n) < 0.3
    E = {k: np.zeros(n) for k in ("q", "e", "inc", "node", "peri", "f")}; S0 = np.zeros((n, 6)); todo = np.arange(n)
    while len(todo):
        m = len(todo); R = r[todo]; e = rng.uniform(0, 0.7, m); MA = rng.uniform(0, 2*np.pi, m); EA = MA.copy()
        for _ in range(60): EA -= (EA-e*np.sin(EA)-MA)/(1-e*np.cos(EA))
        q = R*(1-e)/(1-e*np.cos(EA)); f = 2*np.arctan2(np.sqrt(1+e)*np.sin(EA/2), np.sqrt(1-e)*np.cos(EA/2))
        b = near[todo]; e2 = rng.uniform(0.95, 0.9999, m); q2 = rng.uniform(np.minimum(5.3, R*0.95), R); sg = rng.choice([-1, 1], m)
        e = np.where(b, e2, e); q = np.where(b, q2, q); f = np.where(b, sg*np.arccos(np.clip((q2*(1+e2)/R-1)/e2, -1, 1)), f)
        z = np.radians(np.linspace(0, 180, 18001)); c = np.cumsum(np.sin(z)*np.exp(-0.5*(z/math.radians(20))**2)); c /= c[-1]
        inc = np.where(iso[todo], np.arccos(rng.uniform(-1, 1, m)), np.interp(rng.random(m), c, z)); om, w = rng.uniform(0, 2*np.pi, (2, m))
        s = state(q, e, inc, om, w, f); O = Orbits(s, pl.im, pl); ok = np.linalg.norm(O.S[..., :3], axis=-1).min(1) > 5.3
        for k, v in zip(E, (q, e, inc, om, w, f)): E[k][todo[ok]] = v[ok]
        S0[todo[ok]] = s[ok]; todo = todo[~ok]
    E["r_mid"] = r; E["near_parabolic"] = near; E["isotropic"] = iso
    for k in ("inc", "node", "peri", "f"): E[k] = np.degrees(E[k])
    return S0, E

# ---------------------------------------------------------------- transits
class Scan:
    """Commanded scan law, sorted, repeated rows removed; coarse across-scan axes every 10 minutes."""
    def __init__(s, D):
        s.S = np.load(D+"/scanlaw.npy", mmap_mode="r"); o = np.array(s.S[:, 0]); d = np.diff(o)
        if (d <= 0).any(): _, i = np.unique(o, return_index=True); s.S = np.array(s.S)[i]; o = o[i]
        s.ob = o; s.tdb = ob_time(o[::60]); i = np.arange(0, len(o), 60); s.C = np.empty((2, len(i), 3))
        for F in (0, 1): s.C[F] = basis(*(np.array(s.S[i, c]) for c in (1+2*F, 2+2*F, 5+F)))[2]
def ob_time(ob):
    """On-board seconds to TDB days from T0, continuous form of geom.tid_time."""
    tcb = np.interp(np.asarray(ob)*1e9, M._o[:, 0], M._o[:, 1])+M.J2010; return tcb-1.550519768e-8*(tcb-2443144.5003725)-M.T0
def basis(ra, dec, pa):
    """Pointing, along-scan and across-scan axes (session C's convention: position angle from north through east)."""
    p = M.unit(ra, dec); r, d, s = np.radians(ra), np.radians(dec), np.radians(pa)[..., None]
    e = np.stack([-np.sin(r), np.cos(r), 0*r], -1); n = np.stack([-np.sin(d)*np.cos(r), -np.sin(d)*np.sin(r), np.cos(d)], -1)
    a = np.sin(s)*e+np.cos(s)*n; return p, a, np.cross(p, a)
@nb.njit(cache=True, fastmath=True)
def _axes(row, F, B):
    d2 = math.pi/180; ra = row[1+2*F]*d2; de = row[2+2*F]*d2; pa = row[5+F]*d2; cr = math.cos(ra); sr = math.sin(ra); cd = math.cos(de); sd = math.sin(de); s = math.sin(pa); c = math.cos(pa)
    B[0, 0] = cd*cr; B[0, 1] = cd*sr; B[0, 2] = sd; B[1, 0] = -s*sr-c*sd*cr; B[1, 1] = s*cr-c*sd*sr; B[1, 2] = c*cd
    B[2, 0] = B[0, 1]*B[1, 2]-B[0, 2]*B[1, 1]; B[2, 1] = B[0, 2]*B[1, 0]-B[0, 0]*B[1, 2]; B[2, 2] = B[0, 0]*B[1, 1]-B[0, 1]*B[1, 0]
@nb.njit(cache=True, fastmath=True)
def _cross(S, C, tc, U, tu0, dtu, al0, out):
    """Crossings of one object through both fields. U: directions on a grid. out: step (with fraction), field, across-scan angle."""
    n = 0; nc = C.shape[1]; nu = len(U); lim = math.sin(math.radians(0.43)); u = np.empty(3); B = np.empty((3, 3))
    for F in range(2):
        for j in range(nc-1):
            x = (tc[j]-tu0)/dtu; k = min(max(1, int(x)), nu-3); f = x-k; zm = 9.; last = 0.
            for q in range(3): u[q] = U[k, q]+f*(U[k+1, q]-U[k, q])
            z0 = C[F, j, 0]*u[0]+C[F, j, 1]*u[1]+C[F, j, 2]*u[2]; z1 = C[F, j+1, 0]*u[0]+C[F, j+1, 1]*u[1]+C[F, j+1, 2]*u[2]
            if min(abs(z0), abs(z1)) > lim+0.004 and z0*z1 > 0: continue
            for q in range(3):                                                # cubic place, good to well under 1 arcsec
                a = U[k-1, q]; b = U[k, q]; c = U[k+1, q]; d = U[k+2, q]; u[q] = b+0.5*f*(c-a+f*(2*a-5*b+4*c-d+f*(3*(b-c)+d-a)))
            i0 = j*60; have = False
            for i in range(i0, min(i0+61, len(S))):
                _axes(S[i], F, B); p = B[0, 0]*u[0]+B[0, 1]*u[1]+B[0, 2]*u[2]
                if p < 0.9: have = False; continue
                al = math.atan2(B[1, 0]*u[0]+B[1, 1]*u[1]+B[1, 2]*u[2], p)-al0; ac = B[2, 0]*u[0]+B[2, 1]*u[1]+B[2, 2]*u[2]
                if have and last >= 0 and al < 0 and last-al < 0.02:
                    w = last/(last-al); ac = zm+w*(ac-zm)
                    if abs(ac) < lim and n < len(out): out[n, 0] = i-1+w; out[n, 1] = F; out[n, 2] = math.degrees(math.asin(ac)); n += 1
                last = al; zm = B[2, 0]*u[0]+B[2, 1]*u[1]+B[2, 2]*u[2]; have = True
    return n
def transits(O, i, sc):
    """All crossings of object i that fall on a CCD row: transit_id, sorted by time."""
    tg = np.arange(JD1-M.T0-3, JD2-M.T0+3, DTG); U, _, _ = O.seen(np.full(len(tg), i), tg); buf = np.empty((3000, 3))
    x = buf[:_cross(sc.S, sc.C, sc.tdb, U, tg[0], DTG, AL0, buf)]; ob = sc.ob[x[:, 0].astype(int)]+(x[:, 0] % 1)*(sc.ob[1]-sc.ob[0])
    F = x[:, 1].astype(int); px = np.rint((x[:, 2][:, None]-ROW0[F])/PIX).astype(int); ok = (px >= PXMIN) & (px <= PXMAX); k = ok.any(1); row = ok.argmax(1)+1
    tid = (np.rint(ob*1e9/204800).astype(np.int64) << 17) | (F.astype(np.int64) << 15) | (row.astype(np.int64) << 12) | px[np.arange(len(px)), row-1]
    return np.sort(tid[k])
def gaps(D):
    """Stretches of over 2 h without any detection of a known object in the log (on-board seconds), plus both ends."""
    fn = D+"/inject_gaps.npy"
    if not os.path.exists(fn):
        import pyarrow.parquet as pq
        f = pq.ParquetFile(D+"/sso/all.parquet"); t = np.sort(np.concatenate([f.read_row_group(k, columns=["transit_id"])[0].to_numpy() for k in range(f.num_row_groups)]) >> 17)*2.048e-4
        k = np.flatnonzero(np.diff(t) > 7200); np.save(fn, np.r_[[[0, t[0]]], np.c_[t[k], t[k+1]], [[t[-1], 1e12]]])
    return np.load(fn)

# ---------------------------------------------------------------- detections
def visits(tid):
    """Number of detections in each visit; tid sorted."""
    if not len(tid): return np.zeros(0, int)
    b = np.flatnonzero(np.diff((np.asarray(tid) >> 17)*2.048e-4) > VGAP*86400); return np.diff(np.r_[0, b+1, len(tid)])
def folder(tid): return ((np.asarray(tid) >> 17)*2.048e-4/21600).astype(np.int64)//4*4
def same_place(tid, ra, dec):
    """reduce.py drops detections with another one within 0.4 arcsec at another time (> 60 s) in the same folder."""
    t = (tid >> 17)*2.048e-4; f = folder(tid); bad = np.zeros(len(tid), bool)
    for i in range(len(tid)):
        for j in range(i+1, len(tid)):
            if f[j] != f[i]: break
            if t[j]-t[i] > 60 and np.hypot(((ra[i]-ra[j]+180) % 360-180)*math.cos(math.radians(dec[i])), dec[i]-dec[j])*3600 < 0.4: bad[i] = bad[j] = True
    return bad
def lat(u):
    """Ecliptic and Galactic latitude of equatorial unit vectors."""
    n = M.unit(192.85948, 27.12825); return np.degrees(np.arcsin(u @ np.array([0, -math.sin(EPS), math.cos(EPS)]))), np.degrees(np.arcsin(u @ n))
def pdet(c, G, tid):
    """Session C's curve, version 3: by period (OBMT rev 1284, 1454, 3760) and field of view."""
    rev = (tid >> 17)*2.048e-4/21600; j = 1+2*np.searchsorted([1284, 1454, 3760], rev, side="right")+((tid >> 15) & 3); o = np.empty(len(G))
    for q in np.unique(j): o[j == q] = np.interp(G[j == q], c[:, 0], c[:, q])
    return o
KEEP = np.array([[.99, .97, .97, .84], [.99, .97, .84, .70], [.98, .95, .84, .76], [.98, .79, .50, .53]])
def kept(G, u):
    """Share of known detections with a single entry and no star near (session C, 11:10 UTC), by G and Galactic place, times 0.98
    for the neighbour and fixed-place cuts (assumed)."""
    n = M.unit(192.85948, 27.12825); cen = M.unit(266.405, -28.936); b = np.abs(np.degrees(np.arcsin(u @ n))); near = (u @ cen) > 0.5
    return 0.98*KEEP[np.searchsorted([19, 20, 20.5], G), np.where(b > 20, 0, np.where(b > 10, 1, np.where(near, 3, 2)))]
def make(D, out, n=300, seed=20261224, stars=True):
    t0 = time.time(); rng = np.random.default_rng(seed); pl = Planets(D); S0, E = draw(n, rng, pl); O = Orbits(S0, pl.im, pl); sc = Scan(D); gp = gaps(D)
    c = np.array([[float(y) for y in l.split(",")] for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "pdet_c.csv")) if l[:1].isdigit()])
    tm = pl.t[pl.im]-M.T0; u, rm, dm = O.seen(np.arange(n), np.full(n, tm)); beta, b = lat(u); ra0, dec0 = M.radec(u)
    E |= dict(obj=np.arange(n), a=E["q"]/(1-E["e"]), delta_mid=dm, G_mid=rng.uniform(18.5, 20.9, n), ra_mid=ra0, dec_mid=dec0, ecl_lat=beta, gal_lat=b, gal_cen=np.degrees(np.arccos(u @ M.unit(266.405, -28.936))), amp=rng.uniform(0, 0.2, n), period_h=rng.uniform(4, 20, n), phase=rng.uniform(0, 1, n))
    for k in ("n_transit", "n_inlog", "n_camera", "n_star", "n_same", "n_det", "n_visit", "n_visit2"): E[k] = np.zeros(n, int)
    E["r_min"] = np.linalg.norm(O.S[..., :3], axis=-1).min(1); E["G_mean"] = np.full(n, np.nan); R = []
    st = [np.load(f"{D}/stars/{k}.npy", mmap_mode="r") for k in ("start", "stars")] if stars else None
    for i in range(n):
        r = np.random.default_rng([seed, i]); tid = transits(O, i, sc); E["n_transit"][i] = len(tid)
        ob = (tid >> 17)*2.048e-4; k = np.searchsorted(gp[:, 0], ob)-1; tid = tid[ob >= gp[k, 1]]; E["n_inlog"][i] = len(tid)
        if not len(tid): continue
        t = M.tid_time(tid); u, rb, d = O.seen(np.full(len(t), i), t)
        G = E["G_mid"][i]+5*np.log10(rb*d/(rm[i]*dm[i]))+E["amp"][i]*np.sin(2*np.pi*((t-tm)*24/E["period_h"][i]+E["phase"][i])); E["G_mean"][i] = G.mean()
        k = r.random(len(t)) < pdet(c, G, tid)*kept(G, u); g = np.rint((21-(G+r.normal(0, 0.12, len(t))))*64)
        s = np.where(r.random(len(t)) < 0.02, 0.2, 0.06)/3600; ra, de = M.radec(u); de = de+r.normal(0, 1, len(t))*s; ra = (ra+r.normal(0, 1, len(t))*s/np.cos(np.radians(de))) % 360
        k &= (g >= 0) & (g <= 576); tid, g, ra, de, u = tid[k], g[k].astype(np.int16), ra[k].astype(np.float32), de[k].astype(np.float32), u[k]; E["n_camera"][i] = len(tid)
        if stars:
            m = np.empty(len(tid), np.bool_); T.match(ra.astype(float), de.astype(float), T.NX, T.OFF, st[0], st[1], 0.5, m); E["n_star"][i] = m.sum(); tid, g, ra, de = tid[~m], g[~m], ra[~m], de[~m]
        m = same_place(tid, ra.astype(float), de.astype(float)); E["n_same"][i] = m.sum(); tid, g, ra, de = tid[~m], g[~m], ra[~m], de[~m]
        v = visits(tid); E["n_det"][i] = len(tid); E["n_visit"][i] = len(v); E["n_visit2"][i] = (v > 1).sum(); R.append((tid, ra, de, g, np.full(len(tid), i, np.int32)))
        if i % 100 == 99: print(i+1, "of", n, f"{time.time()-t0:.0f} s", flush=True)
    X = [np.concatenate(x) for x in zip(*R)]; o = np.argsort(X[0], kind="stable"); X = [x[o] for x in X]
    if not stars: print("NOTE: no star confusion applied")
    np.savez(out, **dict(zip(FIELDS+("obj",), X)), seed=seed, stars=stars, S0=S0, jd0=pl.t[pl.im], **{"truth_"+k: v for k, v in E.items()})
    print("done", out, n, "objects", len(X[0]), "detections", f"{time.time()-t0:.0f} s")
def truth(inj):
    import pandas as pd
    z = np.load(inj); return pd.DataFrame({k[6:]: z[k] for k in z.files if k.startswith("truth_")})
def merge(D, injection, OUTDIR):
    """Copies of DIR/red with the synthetic rows. Rows of folders that are not in DIR/red are left out and counted."""
    F = sorted(glob.glob(f"{D}/red/rev?????.npz")); O = OUTDIR+"/red"
    if os.path.realpath(D) == os.path.realpath(OUTDIR): raise SystemExit("OUTDIR must differ from DIR")
    os.makedirs(O, exist_ok=True); z = np.load(injection); Y = {k: z[k] for k in FIELDS}; f = folder(Y["tid"]); used = 0; clash = 0
    for fn in F:
        x = np.load(fn); num = int(fn[-9:-4]); y = {k: Y[k][f == num] for k in FIELDS}
        if len(x["tid"]) and (abs(folder(x["tid"][[0, -1]])-num) > 4).any(): raise SystemExit(f"{fn}: its times do not fit its number")
        k = ~np.isin(y["tid"], x["tid"]); clash += (~k).sum(); used += k.sum(); q = {a: np.concatenate([x[a], y[a][k].astype(x[a].dtype)]) for a in FIELDS}
        o = np.argsort(q["tid"], kind="stable"); out = O+"/"+os.path.basename(fn); np.savez(out+".tmp.npz", **{a: q[a][o] for a in FIELDS}); os.replace(out+".tmp.npz", out)
    print(len(F), "files;", used, "synthetic rows added,", len(f)-used-clash, "outside these folders,", clash, "with a transit_id already taken"); return used

# ---------------------------------------------------------------- tests
def pattern(L):
    v = np.concatenate([visits(x) for x in L]) if len(L) else np.zeros(0); n = max(1, len(v))
    return f"{len(L)} objects, {sum(map(len, L))} detections, {len(v)} visits; share with 1, 2, 3+ detections: {(v==1).sum()/n:.2f} {(v==2).sum()/n:.2f} {(v>2).sum()/n:.2f}"
def centaurs(D):
    import pandas as pd
    d = pd.read_csv(D+"/sso/cent.csv").drop_duplicates("transit_id").sort_values("transit_id"); return {k: x for k, x in d.groupby("denomination")}
def show(D, inj):
    z = np.load(inj); t = truth(inj); C = centaurs(D); c = t[["n_transit", "n_inlog", "n_camera", "n_star", "n_same", "n_det", "n_visit", "n_visit2"]].sum(); print(c.to_dict(), "| no detection:", (t.n_det == 0).sum(), "| r", t.r_mid.min().round(2), t.r_mid.max().round(2), "| r_min", t.r_min.min().round(2))
    print("|b| < 15:", (abs(t.gal_lat) < 15).sum(), "| |beta| > 30:", (abs(t.ecl_lat) > 30).sum(), "| median detections per object", t.n_det.median(), "| objects with 3+ visits", (t.n_visit >= 3).sum(), "| with 3+ visits of 2+", (t.n_visit2 >= 3).sum())
    for lo, hi in ((18, 20), (20, 20.5), (20.5, 21.5)):
        k = np.flatnonzero((t.G_mean >= lo) & (t.G_mean < hi)); print(f"G {lo} to {hi}: synthetic", pattern([z["tid"][z["obj"] == i] for i in k])); print(f"G {lo} to {hi}: Centaurs ", pattern([x.transit_id.to_numpy() for x in C.values() if lo <= x.approx_g_mag.median() < hi]))
    for k in ("Chiron",): print(k, np.bincount(visits(C[k].transit_id.to_numpy())))
def fit_orbit(x, pl):
    """Orbit with planets through all detections of one object: short arc first, then longer and longer."""
    from scipy.optimize import least_squares
    tid = x.transit_id.to_numpy(); t = M.tid_time(tid); U = M.unit(x.ra, x.dec); G = M.gaia_pos(t); W = [(abs(t-c) < 60).sum() for c in t]; c = t[int(np.argmax(W))]; k = abs(t-c) < 60
    kn = pl.im+2*int(round((c-(pl.t[pl.im]-M.T0))/4)); tr = pl.t[kn]-M.T0; A = M.frame(U[k][0]); G0 = M.gaia_pos(np.array([tr]))[0]; best = (1e99, None)
    for r in (5.5, 7, 10, 14, 18, 25):
        p = np.array([0, 0, 1/r, 0, 0, 0.]); chi, _ = M.fit(U[k], t[k], G[k], p, A, tr, G0, 0.07/M.AS, 12)
        if chi < best[0]: best = (chi, p)
    p = best[1]; d = 1/p[2]; s = np.r_[G0+d*(p[0]*A[0]+p[1]*A[1]+A[2]), d*(p[3]*A[0]+p[4]*A[1]+p[5]*A[2])]; h = np.r_[[1e-5]*3, [1e-8]*3]
    def res(q, k):
        O = Orbits((s+q*h)[None], kn, pl); u, _, _ = O.seen(np.zeros(k.sum(), int), t[k], G[k]); return (np.cross(u, U[k])*M.AS/0.07).ravel()
    for half in (60, 120, 250, 500, 1000, 3000):
        k = abs(t-c) < half
        if k.sum() < 4: continue
        f = least_squares(res, np.zeros(6), args=(k,), x_scale="jac", loss="soft_l1", method="trf"); s = s+f.x*h
    e = np.linalg.norm(res(np.zeros(6), k).reshape(-1, 3), axis=1)*0.07; return s, kn, e
def check(D):
    pl = Planets(D); sc = Scan(D); gp = gaps(D); Z = []; print("name  G  detections  fit error (median, arcsec)  found  time error s (median, 95%, max)  row right  pixel error (median)  crossings in the log")
    for name, x in centaurs(D).items():
        if len(x) < 10: continue
        s, kn, e = fit_orbit(x, pl); O = Orbits(s[None], kn, pl); a = transits(O, 0, sc); ob = (a >> 17)*2.048e-4; a = a[ob >= gp[np.searchsorted(gp[:, 0], ob)-1, 1]]; b = x.transit_id.to_numpy()
        ta, tb = (a >> 17)*2.048e-4, (b >> 17)*2.048e-4; j = np.abs(tb[:, None]-ta).argmin(1); dt = tb-ta[j]; ok = (abs(dt) < 5) & (((a[j]^b) >> 15) & 3 == 0); q = abs(dt[ok]); same = ((a[j]^b) >> 12)[ok] & 7 == 0
        print(name, x.approx_g_mag.median(), len(b), round(float(np.median(e)), 3), int(ok.sum()), np.round([np.median(q), np.percentile(q, 95), q.max()], 2), int(same.sum()), np.median(abs((a[j] & 4095)-(b & 4095))[ok][same]), len(a), flush=True); Z.append(dt[ok])
    Z = np.concatenate(Z); print("all: mean time error", Z.mean().round(3), "s, rms", Z.std().round(3), "s,", len(Z), "detections")
if __name__ == "__main__":
    a = sys.argv
    if len(a) < 3 or a[1] not in ("make", "merge", "check", "show"): raise SystemExit(__doc__)
    if a[1] == "make": make(a[2], a[3], int(a[4]) if len(a) > 4 else 300, int(a[5]) if len(a) > 5 else 20261224, "nostars" not in a)
    elif a[1] == "merge": merge(a[2], a[3], a[4])
    elif a[1] == "check": check(a[2])
    else: show(a[2], a[3])
