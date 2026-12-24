#!/usr/bin/env python3
"""Look-up tool for the TESS search: which Gaia DR4 on-board detections lie along the path of a moving object?

Input: time, place and motion as seen from TESS (or Earth). The distance is not known from these, and Gaia sits
0.01 au away at L2, so the tool searches along the line of all distances for which the motion is that of a bound object.
Stars are removed with other Gaia transits of the same place (--refs). The same search is run on control paths
shifted by 4 and 7 arcmin. See LOOKUP.md.

Credits: page reader of the detection log and field-of-view limits by session C (gaia/c/pqpage.py, cross.py, match.py on
branch gaia-c); orbit model and time scale in geom.py by session A.
"""
import os, sys, argparse, math, re, subprocess
for _k in ("NUMBA_NUM_THREADS", "OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"): os.environ.setdefault(_k, "1")
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
W = os.path.abspath(os.environ.get("GAIA_WORK", os.path.join(HERE, "..", "work"))); CACHE = W + "/lookup_cache"
LOG = "https://cdn.gea.esac.esa.int/Gaia/gdr4/Auxiliary/OnboardDetectionAfXp/"
CSL = "https://cdn.gea.esac.esa.int/Gaia/gdr4/Auxiliary/CommandedScanLaw/"
AS = 206264.80624709636; REV = 21600 * 10**9; TICK = 204800
AL = 1752 / AS                                        # rad ahead of the field centre where transit_id is set (session C)
ACLIM = ((-.420, .284), (-.291, .414))                # across-scan limits of the two fields, deg (session C)
NTHREAD = 3
say = lambda *a: print(*a, file=sys.stderr, flush=True)

# ---------------------------------------------------------------- files that are built when missing
def setup():
    os.makedirs(CACHE + "/idx", exist_ok=True)
    if not all(os.path.exists(f"{W}/{f}") for f in ("gaia_eph.npy", "obmt_tcb.npy", "planets.npy")):
        say("building ephemeris and time tables in", W); import ephem; ephem.main(W)
    if not os.path.exists(W + "/scanlaw.npy"): build_scanlaw()
    f = W + "/log_sizes.txt"
    if not os.path.exists(f):
        import rangefile; b = rangefile.get(LOG + "_data_file_sizes.txt"); open(f + ".tmp", "wb").write(b); os.replace(f + ".tmp", f)
    F = {}
    for l in open(f):
        m = re.search(r"rev(\d+)-(\d+)_", l)
        if m: F.setdefault(int(m[1]), []).append(l.split()[0][2:])
    return F
def build_scanlaw():
    """Commanded scan law to one array: obmt_s, ra1, dec1, ra2, dec2, scanangle1, scanangle2 (about 1 GB on disk, little memory)."""
    import rangefile, pyarrow.parquet as pq
    say("building the scan law table (0.7 GB download)")
    fs = sorted(l.split() for l in rangefile.get(CSL + "_data_file_sizes.txt").decode().split("\n") if ".parquet" in l)
    P = [pq.ParquetFile(rangefile.RangeFile(CSL + p[2:], int(s))) for p, s in fs]
    o = np.lib.format.open_memmap(W + "/scanlaw.tmp.npy", "w+", np.float64, (sum(p.metadata.num_rows for p in P), 7)); k = 0
    C = ["obmt_time", "ra_fov1", "dec_fov1", "ra_fov2", "dec_fov2", "scan_angle_fov1", "scan_angle_fov2"]
    for p in P:
        for g in range(p.metadata.num_row_groups):
            d = p.read_row_group(g, columns=C); a = np.stack([d[c].to_numpy().astype(float) for c in C], 1); a[:, 0] /= 1e9
            o[k:k+len(a)] = a[np.argsort(a[:, 0])]; k += len(a)
        say("  rows", k)
    o.flush(); del o; os.replace(W + "/scanlaw.tmp.npy", W + "/scanlaw.npy")
def page_reader():
    """Session C's reader: from gaia/c if that branch is merged, else from git."""
    f = HERE + "/c/pqpage.py"
    if not os.path.exists(f):
        f = CACHE + "/pqpage.py"
        if not os.path.exists(f):
            g = ["git", "-C", HERE]; sh = lambda: subprocess.run(g + ["show", "origin/gaia-c:gaia/c/pqpage.py"], capture_output=True)
            r = sh()
            if r.returncode: subprocess.run(g + ["fetch", "-q", "origin", "gaia-c:refs/remotes/origin/gaia-c"]); r = sh()
            if r.returncode: sys.exit("cannot read gaia/c/pqpage.py from branch gaia-c: " + r.stderr.decode())
            open(f, "wb").write(r.stdout)
    sys.path.insert(0, os.path.dirname(f)); import pqpage; return pqpage

FOLD = setup(); PQ = page_reader()
import numba as nb
from concurrent.futures import ThreadPoolExecutor
from scipy.optimize import least_squares
import geom as G
STARTS = np.array(sorted(FOLD)); SL = np.load(W + "/scanlaw.npy", mmap_mode="r")
_tab = G.tid_time((G._o[:, 0] / TICK).astype(np.int64) << 17)
obmt_of = lambda t: np.interp(t, _tab, G._o[:, 0])    # days from T0 (TDB) to on-board time in ns
time_of = lambda ob: G.tid_time((np.asarray(ob) / TICK).astype(np.int64) << 17)
LOGSPAN = (float(time_of(STARTS[0] * REV)), float(_tab[-1]))

# ---------------------------------------------------------------- reading the log
_ix = {}; _pg = {}
def file_index(p):
    if p not in _ix:
        f = f"{CACHE}/idx/{os.path.basename(p)}.npy"
        if os.path.exists(f): _ix[p] = np.load(f)
        else:
            _ix[p] = PQ.index(p); np.save(f + ".tmp.npy", _ix[p]); os.replace(f + ".tmp.npy", f)
    return _ix[p]
def folder(ob): return int(STARTS[max(0, np.searchsorted(STARTS, ob // REV, side="right") - 1)])
def read_windows(wins, ex):
    """wins: (obmt from, obmt to, unit vector, radius in rad). One array (tid, ra, dec, G) per window; virtual objects dropped."""
    fs = [sorted({p for d in {folder(a - 60e9), folder(b + 60e9)} for p in FOLD[d]}) for a, b, _, _ in wins]
    list(ex.map(file_index, sorted({p for f in fs for p in f})))
    use = []; users = {}
    for i, ((a, b, _, _), f) in enumerate(zip(wins, fs)):
        lo, hi = int(a / TICK) << 17, int(b / TICK + 1) << 17
        for p in f:
            x = _ix[p]
            for j in np.flatnonzero((x[0] <= hi) & (x[1] >= lo)): users.setdefault((p, int(j)), []).append(i)
    out = [[] for _ in wins]
    def one(k):
        p, j = k; r = PQ.fetch(p, _ix[p][:, j], ("tid", "ra", "dec", "g", "vo")); u = G.unit(r["ra"], r["dec"]); res = []
        for i in users[k]:
            a, b, c, rad = wins[i]; ob = (r["tid"] >> 17) * TICK
            m = (u @ c > math.cos(rad)) & (ob >= a) & (ob <= b) & (r["vo"] <= 0)
            res.append((i, np.c_[r["ra"][m], r["dec"][m], 21 - r["g"][m] / 64.], r["tid"][m]))
        return res
    for res in ex.map(one, sorted(users)):
        for i, a, t in res: out[i].append((a, t))
    R = []
    for o in out:
        a = np.concatenate([x[0] for x in o]) if o else np.zeros((0, 3)); t = np.concatenate([x[1] for x in o]) if o else np.zeros(0, np.int64)
        _, k = np.unique(t, return_index=True); R.append((t[k], a[k]))
    return R, len(users)

# ---------------------------------------------------------------- when Gaia's fields crossed a place
@nb.njit(cache=True)
def _cross(S, i0, i1, v, vs, moving, al, cosmax):
    """Rows of the scan law i0..i1; v fixed, or vs[row-i0] when moving. Returns obmt_s, field, across-scan angle (deg)."""
    out = []; d2r = math.pi / 180
    for f in range(2):
        pa = 1e9; po = -1e9; pc = 0.
        for i in range(i0, i1):
            w = vs[i - i0] if moving else v
            de = S[i, 2 + 2 * f] * d2r
            if abs(math.sin(de) - w[2]) > 0.05: pa = 1e9; continue
            ra = S[i, 1 + 2 * f] * d2r; cd = math.cos(de); sd = math.sin(de); cr = math.cos(ra); sr = math.sin(ra)
            c = w[0]*cd*cr + w[1]*cd*sr + w[2]*sd
            if c < cosmax: pa = 1e9; continue
            e = -w[0]*sr + w[1]*cr; n = -w[0]*sd*cr - w[1]*sd*sr + w[2]*cd; s = S[i, 5 + f] * d2r
            a = math.atan2(e*math.sin(s) + n*math.cos(s), c) - al; x = math.asin(e*math.cos(s) - n*math.sin(s)) / d2r
            ob = S[i, 0]
            if pa < 1e8 and pa >= 0 and a < 0 and 0 < ob - po < 15:
                q = pa / (pa - a); out.append((po + q*(ob - po), float(f), -(pc + q*(x - pc))))
            pa = a; po = ob; pc = x
    return out
COSMAX = math.cos(math.radians(1.3))
def crossings(S, i0, i1, v=None, vs=None, margin=0.):
    e = _cross(S, i0, i1, np.zeros(3) if v is None else v, np.zeros((1, 3)) if vs is None else vs, vs is not None, AL, COSMAX)
    e = sorted(x for x in e if ACLIM[int(x[1])][0] + margin < x[2] < ACLIM[int(x[1])][1] - margin); out = []
    for x in e:
        if not out or x[0] - out[-1][0] > 1: out.append(x)
    return np.array(out).reshape(-1, 3)

# ---------------------------------------------------------------- the path
@nb.njit(cache=True)
def tracks(P, A, G0, T, GP):
    """Tangent-plane places (rad) of every parameter set P at times T with Gaia at GP."""
    R = np.empty((len(P), len(T), 2))
    for i in range(len(P)):
        for j in range(len(T)): G.model(P[i], A, 0., G0, T[j], GP[j], R[i, j])
    return R
def horizons_tess(t0):
    """TESS minus Earth's centre, barycentric axes, mean over one TESS orbit (13.7 d): a place from a stack over a sector has this parallax."""
    f = f"{CACHE}/tess_{t0 + G.T0:.2f}.npy"
    if not os.path.exists(f):
        import requests
        a, b = t0 + G.T0 - 6.85, t0 + G.T0 + 6.85
        r = requests.get("https://ssd.jpl.nasa.gov/api/horizons.api", timeout=120, params=dict(format="text", COMMAND="'-95'", OBJ_DATA="NO", MAKE_EPHEM="YES",
            EPHEM_TYPE="VECTORS", CENTER="'500@399'", START_TIME=f"'JD{a:.4f}'", STOP_TIME=f"'JD{b:.4f}'", STEP_SIZE="'2h'", VEC_TABLE="1", REF_PLANE="FRAME", OUT_UNITS="AU-D", CSV_FORMAT="YES")).text
        if "$$SOE" not in r: raise IOError("Horizons has no TESS place: " + r[-300:])
        np.save(f, np.mean([[float(x) for x in l.split(",")[2:5]] for l in r.split("$$SOE")[1].split("$$EOE")[0].strip().split("\n")], 0))
    return np.load(f)
class Path:
    def __init__(s, t0, ra, dec, pe, pn, a):
        from astropy.time import Time
        from astropy.coordinates import get_body_barycentric_posvel
        p, v = get_body_barycentric_posvel("earth", Time(t0 + G.T0, format="jd", scale="tdb"), ephemeris="builtin")
        s.X0 = p.xyz.to_value("au"); s.V0 = v.xyz.to_value("au/d"); s.note = ""
        if a.observer == "tess":
            try: s.X0 = s.X0 + horizons_tess(t0)
            except Exception as e: s.note = f"no TESS place ({str(e)[:80]}); Earth's centre used, error up to 0.0025 au"
        s.t0 = t0; s.A = G.frame(G.unit(ra, dec)); s.pm = np.array([pe, pn]) * 24 / AS; s.a = a   # rad/day
        s.vobs = s.A[:2] @ s.V0; s.vr = 0.35                              # one-sigma radial speed, in escape speeds
        if a.dist: dl, dh = a.dist * (1 - a.dist_err), a.dist * (1 + a.dist_err)
        else: dl, dh = a.dmin, a.dmax
        g = np.linspace(1 / dh, 1 / dl, 500); X = s.X0 + s.A[2] / g[:, None]; ve = np.sqrt(2 * G.GM / np.linalg.norm(X, axis=1))
        vt = np.linalg.norm(s.pm + s.vobs * g[:, None], axis=1) / g; slack = a.nsig * a.rate_err * 24 / AS / g
        s.ok = vt - slack < ve; s.bound = bool(s.ok.any()); s.g = g[s.ok] if s.bound else g; s.ve = np.interp(s.g, g, ve)
    def par(s, vr=0.):
        g = s.g; P = np.zeros((len(g), 6)); P[:, 2] = g; P[:, 3:5] = s.pm + s.vobs * g[:, None]; P[:, 5] = vr * s.ve * g; return P
    def at(s, t, P): t = np.atleast_1d(np.asarray(t, float)); return tracks(P, s.A, s.X0, t - s.t0, G.gaia_pos(t))
    def radius(s, t):
        """Search radius (rad) at times t: nsig times place, rate and radial-speed errors together."""
        t = np.atleast_1d(t); k = [0, len(s.g) // 2, -1]; q = s.at(t, s.par(s.vr)[k]) - s.at(t, s.par(0.)[k])
        v = np.linalg.norm(q, axis=2).max(0); return s.a.nsig * np.sqrt((s.a.pos_err / AS)**2 + (s.a.rate_err * 24 / AS * (t - s.t0))**2 + v**2)
    def plane(s, u): q = u @ s.A.T; return q[..., :2] / q[..., 2:]
    def sky(s, x): x = np.asarray(x); v = x[..., :1] * s.A[0] + x[..., 1:2] * s.A[1] + s.A[2]; return v / np.linalg.norm(v, axis=-1, keepdims=True)

def link(P, T, X, off, TR, vrs, nmin=3):
    """Largest set of detections that fits one orbit inside the errors. TR: tracks [vr*g, detection, 2]. Returns (indices, solution)."""
    n = len(T); best = ((), None); s = P
    if n < 2: return best
    dt = T - s.t0; D = X - off - TR; ij = [(i, j) for i in range(n) for j in range(i + 1, n) if T[j] - T[i] > 0.03]
    if len(ij) > 400: ij = [ij[k] for k in np.random.default_rng(1).choice(len(ij), 400, replace=False)]
    pm = s.a.nsig * s.a.rate_err * 24 / AS * 1.3; r0 = s.a.nsig * s.a.pos_err / AS * 1.3; cand = {}
    for i, j in ij:
        h = dt[j] - dt[i]; e = (D[:, j] - D[:, i]) / h; d0 = D[:, i] - e * dt[i]; noise = 0.3 / AS / h
        ok = (np.hypot(*e.T) < pm + noise) & (np.hypot(*d0.T) < r0 + noise * abs(dt[i]))
        if not ok.any(): continue
        res = D[ok] - d0[ok][:, None] - e[ok][:, None] * dt[None, :, None]
        tol = np.minimum(3 + 0.3 * np.maximum(np.abs(dt - dt[i]), np.abs(dt - dt[j])) / h, 15) / AS
        m = np.hypot(res[..., 0], res[..., 1]) < tol; c = m.sum(1)
        for k in np.argsort(-c)[:3]:
            key = tuple(np.flatnonzero(m[k])); cand.setdefault(key, (np.flatnonzero(ok)[k], d0[ok][k], e[ok][k]))
    def once(k, rr):
        """one detection per transit: the one nearest to the orbit"""
        o = []
        for i in sorted(k, key=lambda i: rr[i]):
            if all(abs(T[i] - T[j]) > 1e-3 for j in o): o.append(i)
        return np.array(sorted(o), int)
    GP = G.gaia_pos(T); ng = len(s.g); Q = np.concatenate([s.par(v) for v in vrs]); sig = 0.15 / AS; lo, hi = s.g[0] * .97, s.g[-1] * 1.03
    def model(q, k): return tracks(q[None], s.A, s.X0, dt[k], GP[k])[0]
    for key in sorted(cand, key=lambda k: -len(k))[:25]:
        if len(key) < max(nmin, len(best[0])): break
        k = np.array(key); r, d0, e = cand[key]; q0 = Q[r].copy(); q0[:2] += d0; q0[3:5] += e
        for _ in range(6):
            def f(z, k=k):
                q = z * SC; ve = np.interp(q[2], s.g, s.ve)
                return np.r_[((model(q, k) - (X[k] - off)) / sig).ravel(), q[:2] * AS / s.a.pos_err, (q[3:5] - s.pm - s.vobs * q[2]) * AS / 24 / s.a.rate_err, q[5] / (s.vr * ve * q[2])]
            b = np.full(6, np.inf); l = -b; l[2], b[2] = lo / SC[2], hi / SC[2]; z0 = q0 / SC; z0[2] = np.clip(z0[2], l[2] * 1.0001, b[2] * .9999)
            so = least_squares(f, z0, bounds=(l, b), x_scale="jac", max_nfev=60); q0 = so.x * SC
            rr = np.hypot(*(model(q0, np.arange(n)) - (X - off)).T) * AS; new = once(np.flatnonzero(rr < 0.6), rr)
            if len(new) >= len(k) and set(new) == set(k): break
            k = new if len(new) >= nmin else k[rr[k] < max(rr[k])] if len(k) > nmin else k[:0]
            if len(k) < nmin: break
        if len(k) >= nmin and (rr[k] < 0.6).all() and len(once(k, rr)) == len(k):
            rms = float(np.sqrt(np.mean(rr[k]**2) / 2))
            if len(k) > len(best[0]) or (len(k) == len(best[0]) and rms < best[1]["rms"]):
                try: dg = math.sqrt(np.linalg.inv(so.jac.T @ so.jac)[2, 2]) * SC[2]
                except np.linalg.LinAlgError: dg = float("nan")
                best = (tuple(k), dict(rms=rms, q=q0, dist=1 / q0[2], ddist=dg / q0[2]**2, spread=float(np.ptp(T[k]))))
    return best
def pairs(P, T, X, off, TR, g):
    """Pairs within one day whose own motion and place fit the input for one distance, with equal brightness (0.5 mag)."""
    s = P; dt = T - s.t0; D = X - off - TR; o = []; pm = s.a.nsig * s.a.rate_err * 24 / AS * 1.3; r0 = s.a.nsig * s.a.pos_err / AS * 1.3
    for i in range(len(T)):
        for j in range(i + 1, len(T)):
            h = dt[j] - dt[i]
            if not .03 < h < 1 or abs(g[i] - g[j]) > .5: continue
            e = (D[:, j] - D[:, i]) / h; no = .3 / AS / h; d0 = np.hypot(*D[:, i].T)
            if ((np.hypot(*e.T) < pm + no) & (d0 < r0 + pm * abs(dt[i]))).any(): o.append((i, j))
    return o
SC = np.array([1e-4, 1e-4, 1e-2, 1e-4, 1e-4, 1e-5])

# ---------------------------------------------------------------- one look-up
def lookup(name, t0, ra, dec, pe, pn, a, ex):
    """t0 in days from geom.T0; pe, pn in arcsec/h. Prints the report, returns a dict."""
    pr = print; s = Path(t0, ra, dec, pe, pn, a); g = s.g; ng = len(g)
    pr(f"\n=== {name}: JD {t0 + G.T0:.4f} (BJD-2457000 = {t0 + G.T0 - 2457000:.4f}), RA {ra:.5f} Dec {dec:.5f}, motion E {pe:+.2f} N {pn:+.2f} arcsec/h "
       f"({math.hypot(pe, pn) * 24 / 21:.2f} TESS pixels/day), seen from {a.observer}")
    if s.note: pr("NOTE:", s.note)
    ta, tb = max(t0 - a.span, LOGSPAN[0]), min(t0 + a.span, LOGSPAN[1])
    if ta >= tb: pr("VERDICT: NO TEST. The Gaia log does not cover this time."); return dict(name=name, verdict="NO TEST", crossings=0)
    if tb - ta < 2 * a.span - 1: pr(f"NOTE: the log covers only JD {ta + G.T0:.1f} to {tb + G.T0:.1f} of the span asked for")
    P0 = s.par(); sub = np.unique(np.linspace(0, ng - 1, min(ng, 41)).astype(int)); te = np.array([ta, t0, tb]); w = s.at(te, P0)
    wid = [np.hypot(*(np.ptp(w[:, i], axis=0))) * AS for i in range(3)]; R3 = s.radius(te) * AS
    pr(f"Distances searched: {1 / g[-1]:.1f} to {1 / g[0]:.1f} au" + ("" if s.bound else "  (NOTE: no distance in the range gives a bound orbit; whole range kept)") +
       f". Width of the line of distances: {wid[0]:.0f} arcsec at JD {ta + G.T0:.0f}, {wid[1]:.0f} at the given time, {wid[2]:.0f} at JD {tb + G.T0:.0f}.")
    pr(f"Radius around that line ({a.nsig:g} sigma; place {a.pos_err:g} arcsec, rate {a.rate_err:g} arcsec/h): {R3[0]:.0f}, {R3[1]:.0f}, {R3[2]:.0f} arcsec.")
    # crossings for a grid of distances
    ob0 = OB(); i0, i1 = np.searchsorted(ob0, [obmt_of(ta) / 1e9, obmt_of(tb) / 1e9]); i0, i1 = int(i0), int(i1)
    S = np.array(SL[i0:i1]) if ob0 is not _obs else np.array(SL[_order[i0:i1]]); ts = time_of(S[:, 0] * 1e9)
    tk = np.arange(ta - .1, tb + .15, .1); TK = s.at(tk, P0[sub])
    def path_cross(k, off=np.zeros(2)):
        x = np.stack([np.interp(ts, tk, TK[k, :, c]) for c in (0, 1)], 1) + off; return crossings(S, 0, len(S), vs=s.sky(x))
    CR = [path_cross(k) for k in range(len(sub))]
    ev = np.concatenate([np.c_[c, np.full(len(c), k)] for k, c in enumerate(CR)]); ev = ev[np.argsort(ev[:, 0])]
    ncr = [len(c) for c in CR]
    if not len(ev): pr("VERDICT: NO TEST. Gaia's scan law did not cross the path in this span."); return dict(name=name, verdict="NO TEST", crossings=0)
    grp = np.split(ev, np.flatnonzero(np.diff(ev[:, 0]) > 600) + 1)      # one group: one field crossing the line of distances
    ang = np.arange(6) * math.pi / 3; OFF = np.concatenate([[[0, 0]], *[r * 60 / AS * np.stack([np.cos(ang + q), np.sin(ang + q)], 1) for r, q in ((4, .2), (7, .7))]])
    cmax = 7 * 60 / AS; wins = []; gi = []
    for e in grp:
        t = float(time_of(np.mean(e[:, 0]) * 1e9)); x = s.at(t, P0)[:, 0]; r = float(s.radius(t)[0]); mid = (x.max(0) + x.min(0)) / 2
        rad = np.hypot(*(x - mid).T).max() + r + cmax; c = s.sky(mid); dt = (r + cmax) * AS / 60 * 1e9 + 2e9
        wins.append((e[:, 0].min() * 1e9 - dt, e[:, 0].max() * 1e9 + dt, c, rad)); gi.append(dict(t=t, x=x, r=r, mid=mid, rad=rad, c=c))
    # reference transits for the star list: nearest in time but at least 2 days away; neighbours in place share them
    refs = []; rk = []
    for i, q in enumerate(gi):
        for m, (c, rad, _) in enumerate(refs):
            if math.acos(min(1, c @ q["c"])) + q["rad"] < rad: rk.append(m); break
        else:
            rad = q["rad"] + 120 / AS; e = crossings(SL, 0, len(SL), v=np.asarray(q["c"]), margin=min(.12, math.degrees(rad) * .7)); tt = time_of(e[:, 0] * 1e9) if len(e) else np.zeros(0)
            ok = (np.abs(tt - q["t"]) > 2) & (tt > LOGSPAN[0]) & (tt < LOGSPAN[1]); e, tt = e[ok], tt[ok]; o = np.argsort(np.abs(tt - q["t"]))[:a.refs]
            h = rad * AS / 60 * 1e9 + 2e9; refs.append((q["c"], rad, [(x * 1e9 - h, x * 1e9 + h, q["c"], rad) for x in e[o, 0]])); rk.append(len(refs) - 1)
    allw = wins + [x for r in refs for x in r[2]]; say(f"{name}: {len(wins)} field crossings, {len(allw) - len(wins)} reference transits")
    data, npage = read_windows(allw, ex); nw = len(wins); k = nw; stars = []
    from scipy.spatial import cKDTree
    nref = []
    for r in refs:
        d = data[k:k+len(r[2])]; k += len(r[2]); d = [x for x in d if len(x[0])]; nref.append(len(d))
        u = np.concatenate([G.unit(x[1][:, 0], x[1][:, 1]) for x in d]) if d else np.zeros((0, 3)); stars.append(cKDTree(u) if len(u) else None)
    # detections, star removal, distance from the path
    D = []; nraw = 0; live = np.zeros(nw, bool); dens = []
    for i in range(nw):
        tid, d = data[i]; q = gi[i]
        if not len(tid): continue
        u = G.unit(d[:, 0], d[:, 1]); live[i] = True; x = s.plane(u); st = stars[rk[i]]
        iss = np.zeros(len(u), bool) if st is None else st.query(u, distance_upper_bound=0.7 / AS)[0] < 1
        near = np.hypot(*np.moveaxis(x[:, None] - q["x"][None, ::5], -1, 0)).min(1) < q["r"] + 3 / AS; nraw += int(near.sum()); dens.append(((~iss).sum(), len(u)))
        if a.mag is not None: iss |= np.abs(d[:, 2] - a.mag) > a.mag_tol
        for j in np.flatnonzero(~iss): D.append((int(tid[j]), i, *x[j], *d[j]))
    live_k = [sum(live[np.searchsorted([w_[0] for w_ in wins], c * 1e9, side="right") - 1] for c in C[:, 0]) for C in CR]
    tid = np.array([d[0] for d in D], np.int64); X = np.array([d[2:4] for d in D]).reshape(-1, 2); M = np.array([d[4:7] for d in D]).reshape(-1, 3)
    T = G.tid_time(tid) if len(tid) else np.zeros(0); vrs = np.array([-.6, -.3, 0, .3, .6]); res = []
    TRall = np.concatenate([s.at(T, s.par(v)) for v in vrs]) if len(T) else np.zeros((1, 0, 2)); z = slice(2 * ng, 3 * ng); RR = s.radius(T) if len(T) else np.zeros(0)
    mine = np.zeros(len(T), bool); sep = np.zeros(len(T))
    for c, off in enumerate(OFF):
        dd = np.hypot(*np.moveaxis(X - off - TRall[z], -1, 0)).min(0) if len(T) else np.zeros(0); m = dd < RR
        if c == 0: sep = dd
        else: m &= ~mine                                                       # a real linked set must not raise the chance rate
        ix = np.flatnonzero(m); L, so = link(s, T[ix], X[ix], off, TRall[:, ix], vrs); L = ix[list(L)]
        if c == 0 and len(L) >= 3: mine[L] = True
        pp = [(ix[i], ix[j]) for i, j in pairs(s, T[ix], X[ix], off, TRall[:, ix], M[ix, 2])]
        k = len(sub) // 2; res.append((ix, L, so, len(path_cross(k, off)) if c else 0, pp))
    ix, L, so, _, pp = res[0]; inpair = {i for q in pp for i in q}; cpp = sum(len(r[4]) > 0 for r in res[1:]); con = [len(r[0]) for r in res[1:]]; lin = [len(r[1]) for r in res[1:]]; ccr = np.mean([r[3] for r in res[1:]])
    mu = float(np.mean(con)); nx = len(ix)
    pr(f"Gaia crossings expected from the scan law: {min(ncr)} to {max(ncr)} depending on distance (about {np.mean(ncr):.1f}); with log data at that time: {min(live_k)} to {max(live_k)}. "
       f"Pages read: {npage}. Star list from {min(nref)} to {max(nref)} other transits.")
    if min(nref) < 4: pr("NOTE: few reference transits; more stars than usual stay in the list")
    pr(f"Detections in the search area: {nraw} before star removal, {nx} after" + (f" (G within {a.mag_tol:g} of {a.mag:g})" if a.mag is not None else "") + ".")
    rows = []
    for j in sorted(ix, key=lambda j: tid[j]):
        rows.append(dict(name=name, transit_id=int(tid[j]), jd_tdb=round(T[j] + G.T0, 5), ra=round(M[j, 0], 6), dec=round(M[j, 1], 6), g=round(M[j, 2], 2), sep_arcsec=round(sep[j] * AS, 1), linked=int(j in L), pair=int(j in inpair)))
    if rows:
        pr("  transit_id          JD (TDB)        RA         Dec       G     off path  linked")
        for r in rows[:a.maxrows]: pr(f"  {r['transit_id']:<18d} {r['jd_tdb']:.5f} {r['ra']:10.5f} {r['dec']:+10.5f} {r['g']:6.2f} {r['sep_arcsec']:8.1f}\"  {'yes' if r['linked'] else 'pair' if r['pair'] else '-'}")
        if len(rows) > a.maxrows: pr(f"  ... {len(rows) - a.maxrows} more (use --out)")
    nlk = len(L); nex = np.mean(ncr); nlive = float(np.mean(live_k))
    if nlk >= 3:
        k = int(np.argmin(np.abs(g[sub] - 1 / so["dist"]))); nex = ncr[k]; nlive = live_k[k]
        ge = sum(x >= nlk for x in lin); pr(f"Linked set: {nlk} detections on one orbit, rms {so['rms']:.2f} arcsec per axis, {so['spread']:.2f} days, distance {so['dist']:.1f} +- {so['ddist']:.1f} au, median G {np.median(M[L, 2]):.2f}.")
        v = "SEEN" if ge == 0 and nlk >= 4 else "UNCLEAR"
    else:
        ge = sum(x >= 3 for x in lin) if not pp else cpp; v = "NO TEST" if nlive < 1 else "UNCLEAR" if pp and cpp <= 3 else "NOT SEEN"
    pr(f"Control paths (12, shifted 4 and 7 arcmin): {mu:.1f} detections on average ({min(con)} to {max(con)}), about {mu / max(ccr, .01):.2f} per crossing; largest linked set {max(lin)}; {sum(x >= 3 for x in lin)} of 12 have a linked set of 3 or more, {cpp} of 12 a matching pair.")
    pr(f"Matching pairs on the path (two detections within a day, right motion, equal G): {len(pp)}.")
    tail = {"SEEN": "Gaia saw a moving object on this path.", "NO TEST": "Gaia has no useful crossing with data, so this says nothing about the object.",
            "NOT SEEN": f"With {nlive:.0f} crossings" + (", an object brighter than about G 20 should have shown up; fainter than G 20.5 this says little." if nlive >= 3 else " the test is weak, even for a bright object."),
            "UNCLEAR": "There is a set of 3, or a matching pair that is rare on the control paths: look at the list."}[v]
    pr(f"VERDICT: {v}. Expected crossings {nex:.0f} ({nlive:.0f} with data); found {nx} detections, {nlk} linked, {len(pp)} matching pairs; chance {mu:.1f} detections, {ge} of 12 controls do as well or better. {tail}")
    return dict(name=name, verdict=v, crossings=float(nex), crossings_with_data=float(nlive), found=nx, linked=nlk, pairs=len(pp), chance=mu, controls_linked=ge, distance=so["dist"] if nlk >= 3 else None, rows=rows)

_obs = None; _order = None; _col = None
def OB():
    """First column of the scan law in rising order (the file itself may hold blocks out of order)."""
    global _obs, _order, _col
    if _col is None:
        c = np.array(SL[:, 0])
        if (np.diff(c) < 0).any(): _order = np.argsort(c, kind="stable"); _obs = c[_order]; _col = _obs
        else: _col = c
    return _col
def to_t(x): return (x + 2457000 if x < 100000 else x) - G.T0
def motion(rate, pa, east, north, unit):
    k = 21 / 24 if unit == "pix" else 1.
    if rate is not None and pa is not None: east, north = rate * math.sin(math.radians(pa)), rate * math.cos(math.radians(pa))
    if east is None or north is None: sys.exit("give --rate and --pa, or --east and --north")
    return east * k, north * k
def main():
    p = argparse.ArgumentParser(description="Gaia DR4 on-board detections along the path of a TESS moving object")
    p.add_argument("--csv", help="table with columns time, ra, dec and rate, pa or east, north; optional name, unit, dist, mag")
    p.add_argument("--time", type=float, help="JD (TDB) or TESS time BJD-2457000"); p.add_argument("--ra", type=float); p.add_argument("--dec", type=float)
    p.add_argument("--rate", type=float); p.add_argument("--pa", type=float, help="position angle of motion, deg, north through east")
    p.add_argument("--east", type=float, help="motion in RA times cos(Dec)"); p.add_argument("--north", type=float)
    p.add_argument("--unit", choices=["ash", "pix"], default="ash", help="arcsec/h (default) or TESS pixels/day of 21 arcsec")
    p.add_argument("--dist", type=float, help="distance from Earth in au, if known"); p.add_argument("--dist-err", type=float, default=.1, help="fraction, default 0.1")
    p.add_argument("--dmin", type=float, default=5.5); p.add_argument("--dmax", type=float, default=60.)
    p.add_argument("--span", type=float, default=20., help="days before and after"); p.add_argument("--pos-err", type=float, default=15.); p.add_argument("--rate-err", type=float, default=.1, help="arcsec/h")
    p.add_argument("--nsig", type=float, default=2.); p.add_argument("--observer", choices=["tess", "earth"], default="tess", help="tess: mean TESS place over one orbit; earth: Earth's centre")
    p.add_argument("--mag", type=float, help="keep only detections near this G"); p.add_argument("--mag-tol", type=float, default=1.)
    p.add_argument("--refs", type=int, default=8, help="other transits used to remove stars"); p.add_argument("--maxrows", type=int, default=60)
    p.add_argument("--name", default="input"); p.add_argument("--out", help="write the detections to this CSV"); a = p.parse_args()
    if a.csv:
        import pandas as pd
        J = [{k: v for k, v in r.items() if v == v} for r in pd.read_csv(a.csv).to_dict("records")]
    else:
        if None in (a.time, a.ra, a.dec): p.error("give --time, --ra, --dec and a motion, or --csv")
        J = [dict(name=a.name, time=a.time, ra=a.ra, dec=a.dec, rate=a.rate, pa=a.pa, east=a.east, north=a.north)]
    out = []
    with ThreadPoolExecutor(NTHREAD) as ex:
        for i, r in enumerate(J):
            b = argparse.Namespace(**vars(a)); b.dist = r.get("dist", a.dist); b.mag = r.get("mag", a.mag)
            m = motion(*(r.get(k) for k in ("rate", "pa", "east", "north")), r.get("unit", a.unit))
            nm = str(r.get("name", i))
            try: out.append(lookup(nm, to_t(float(r["time"])), float(r["ra"]), float(r["dec"]), *m, b, ex))
            except OSError as e:                                               # a failed download must not look like "not seen"
                print(f"VERDICT: ERROR for {nm}, data could not be read ({str(e)[:200]}). Run it again."); out.append(dict(name=nm, verdict="ERROR"))
            sys.stdout.flush()
    if len(out) > 1:
        print("\nname, verdict, crossings with data, found, linked, pairs, chance")
        for o in out: print(", ".join(f"{o[k]:.1f}" if isinstance(o.get(k), float) else str(o.get(k, "")) for k in ("name", "verdict", "crossings_with_data", "found", "linked", "pairs", "chance")))
    if a.out:
        import pandas as pd
        pd.DataFrame([r for o in out for r in o.get("rows", [])]).to_csv(a.out, index=False)
if __name__ == "__main__": main()
