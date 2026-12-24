"""Name the accepted objects: all JPL small bodies with a > 3.7 au or e > 0.7 (planets included), seen from Gaia.
known.py build DIR                     fetch elements (SBDB) and integrate: DIR/known.npz
known.py match DIR OUT.npz [reveal]    nearest known body for each object that passes all rules (any distance)"""
import sys, os, json, time, numpy as np, numba as nb, requests, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geom as M, extend as E, judge as J
F = "full_name,class,epoch,e,q,i,om,w,tp,H,M1,first_obs,data_arc"
def query(c):
    for k in range(6):
        try:
            r = requests.get("https://ssd-api.jpl.nasa.gov/sbdb_query.api", params={"fields": F, "full-prec": "true", "sb-cdata": json.dumps({"AND": c})}, timeout=180).json()
            if "data" in r: return r["data"]
        except (requests.RequestException, ValueError): pass
        time.sleep(5*k+3)
    raise IOError(str(c))
def state(e, q, i, om, w, dt):
    k2 = E.GMS; i, om, w = np.radians([i, om, w])
    if abs(e-1) < 1e-7: e = 1+1e-7
    # start at perihelion, universal variables to dt
    v = math.sqrt(k2*(1+e)/q); P = np.array([np.cos(w)*np.cos(om)-np.sin(w)*np.sin(om)*np.cos(i), np.cos(w)*np.sin(om)+np.sin(w)*np.cos(om)*np.cos(i), np.sin(w)*np.sin(i)])
    Q = np.array([-np.sin(w)*np.cos(om)-np.cos(w)*np.sin(om)*np.cos(i), -np.sin(w)*np.sin(om)+np.cos(w)*np.cos(om)*np.cos(i), np.cos(w)*np.sin(i)]); a = q/(1-e)
    if e < 1:
        n = math.sqrt(k2/a**3); m = (n*dt+np.pi) % (2*np.pi)-np.pi; lo, hi = -np.pi, np.pi; x = m
        for _ in range(100):
            f = x-e*math.sin(x)-m
            if f > 0: hi = x
            else: lo = x
            y = x-f/(1-e*math.cos(x)); x2 = y if lo < y < hi else 0.5*(lo+hi)
            if abs(x2-x) < 1e-14: break
            x = x2
        c, s = math.cos(x), math.sin(x); r = a*(1-e*c); X, Y = a*(c-e), a*math.sqrt(1-e*e)*s; Vx, Vy = -math.sqrt(k2*a)*s/r, math.sqrt(k2*a*(1-e*e))*c/r
    else:
        n = math.sqrt(k2/(-a)**3); m = n*dt; x = math.asinh(m/e)
        for _ in range(200):
            d = (e*math.sinh(x)-x-m)/(e*math.cosh(x)-1); x -= max(-1, min(1, d))
            if abs(d) < 1e-13: break
        c, s = math.cosh(x), math.sinh(x); r = -a*(e*c-1); X, Y = a*(c-e), -a*math.sqrt(e*e-1)*s; Vx, Vy = -math.sqrt(-k2*a)*s/r, math.sqrt(-k2*a*(e*e-1))*c/r
    R = np.array([[1, 0, 0], [0, math.cos(math.radians(23.4392911)), -math.sin(math.radians(23.4392911))], [0, math.sin(math.radians(23.4392911)), math.cos(math.radians(23.4392911))]])
    return np.r_[R @ (X*P+Y*Q), R @ (Vx*P+Vy*Q)]
@nb.njit(cache=True, parallel=True)
def paths(S, PG, k0):
    n = len(S); X = np.empty((n, E.NN, 3), np.float64); V = np.empty((n, E.NN, 3), np.float64)
    for i in nb.prange(n): E.integrate(S[i], k0, PG, X[i], V[i], 0, E.NN-1)
    return X, V
@nb.njit(cache=True, parallel=True)
def off(X, V, T, G, U):
    o = np.empty(len(X))
    for i in nb.prange(len(X)):
        w = np.empty(3); m = 0.
        for k in range(len(T)):
            E.see(X[i], V[i], T[k], G[k], w); d = math.sqrt((w[0]-U[k, 0])**2+(w[1]-U[k, 1])**2+(w[2]-U[k, 2])**2)*M.AS; m = max(m, d if d == d else 1e9)
            if m > 20000: break
        o[i] = m
    return o
def build(D):
    R = {}
    for c in (["a|GT|3.7", "a|LT|5.15"], ["a|GE|5.15", "a|LT|5.25"], ["a|GE|5.25"], ["e|GT|0.7"]):
        d = query(c); print(c, len(d), flush=True)
        for r in d: R[r[0]] = r
    N, S, I = [], [], []; P = E._p; tp = P[0, :, 0]; bad = 0
    for r in R.values():
        try: ep, e, q, i, om, w, t = (float(x) for x in r[2:9])
        except (TypeError, ValueError): bad += 1; continue
        # osculating at ep: two-body state there, Sun's place added, then with planets back to the grid
        ep2 = min(max(ep, tp[2]), tp[-3]); s = state(e, q, i, om, w, ep2-t); j = int(np.searchsorted(tp, ep2)); j = min(max(1, j), len(tp)-2); f = ep2-tp[j]; s[:3] += P[0, j, 1:4]+f*P[0, j, 4:7]; s[3:] += P[0, j, 4:7]
        N.append(r[0].strip()); S.append(np.r_[s, ep2]); I.append((r[1], r[9], r[10], r[11], r[12]))
    S = np.array(S); print(len(N), "bodies,", bad, "without elements", flush=True); t = time.time(); k0 = E.NN//2; Y = carry(S, np.ascontiguousarray(P[:, :, 1:4].transpose(1, 0, 2)), tp[0], M.T0+E.TN0+k0*E.H)
    X, V = paths(Y, E.PG, k0); np.savez(D+"/known.npz", X=X.astype(np.float64), V=V.astype(np.float64), name=np.array(N), info=np.array(I, dtype=object)); print("integrated in", round(time.time()-t), "s")
@nb.njit(cache=True, parallel=True)
def carry(S, PA, t0, tend):
    """Each body from its own epoch to tend; step at most 1 day, positions of the planets from the 2-day table."""
    out = np.empty((len(S), 6))
    for i in nb.prange(len(S)):
        y = S[i, :6].copy(); t = S[i, 6]; a1 = np.empty(3); a2 = np.empty(3); a3 = np.empty(3); z = np.empty(3); n = int(abs(tend-t))+1; h = (tend-t)/n; Q = np.empty((5, 3))
        for k in range(n):
            for st in range(3):
                x = (t+0.5*st*h-t0)/2; j = min(max(1, int(x)), len(PA)-3); f = x-j
                for b in range(5):
                    for c in range(3): Q[b, c] = -f*(f-1)*(f-2)/6*PA[j-1, b, c]+(f+1)*(f-1)*(f-2)/2*PA[j, b, c]-(f+1)*f*(f-2)/2*PA[j+1, b, c]+(f+1)*f*(f-1)/6*PA[j+2, b, c]
                if st == 0:
                    E.acc(y[:3], Q, a1)
                    for c in range(3): z[c] = y[c]+0.5*h*y[3+c]+0.125*h*h*a1[c]
                elif st == 1:
                    E.acc(z, Q, a2)
                    for c in range(3): z[c] = y[c]+h*y[3+c]+0.5*h*h*a2[c]
                else: E.acc(z, Q, a3)
            for c in range(3): y[c] += h*y[3+c]+h*h/6*(a1[c]+2*a2[c]); y[3+c] += h/6*(a1[c]+4*a2[c]+a3[c])
            t += h
        out[i] = y
    return out
def match(D, f, reveal):
    import link as L
    K = np.load(D+"/known.npz", allow_pickle=True); X, V = K["X"], K["V"]; name, info = K["name"], K["info"]; z = np.load(f, allow_pickle=True)["obj"]; S = J.tags(D+"/sso/all.parquet"); W = []; n = 0; far = 0
    s0 = L.Det(D, 0, "idx")
    for r in z:
        q = J.rules(r)
        if not all(v for k, v in q.items() if k != "r"): continue
        n += 1; i = np.unique(np.linspace(0, len(r["T"])-1, 4).astype(int)); R = s0.rows(r["tid"][i]); U = np.empty((len(i), 3))
        for k, x in enumerate(R): L.row(s0.X[0], s0.X[1], s0.n0, x, s0.rt, U[k])
        o = off(X, V, r["T"][i], M.gaia_pos(r["T"][i]), U); b = int(np.argmin(o)); tag = S.reindex(r["tid"]).dropna(); tag = tag.value_counts().index[0] if len(tag) else "-"; W.append((r, q["r"], str(name[b]).strip(), o[b], tag, info[b]))
    d = np.array([w[3] for w in W]); print(n, "objects pass all rules but distance;", (d < 120).sum(), "match one JPL body within 120 arcsec at four times over the arc; median offset", np.round(np.median(d), 2))
    U = [w for w in W if w[3] >= 120]; print("not matched:", len(U), "of them at 5.5 to 30 au:", sum(w[1] for w in U), ", with a Gaia tag:", sum(w[4] != "-" for w in U))
    for r, ok, nm, o, tag, inf in U:
        if tag != "-" or reveal: print(f"r {J.rmid(r):6.2f} a {r['el'][0]:8.2f} e {r['el'][1]:.3f} i {r['el'][2]:5.1f} G {r['g'].mean():.2f} n {len(r['tid'])} visits {r['vis'][-1]+1} arc {np.ptp(r['T']):.0f} score {r['score']:.0f} tag {tag} nearest {nm} {o:.0f} arcsec")
    return W
if __name__ == "__main__":
    build(sys.argv[2]) if sys.argv[1] == "build" else match(sys.argv[2], sys.argv[3], len(sys.argv) > 4)
