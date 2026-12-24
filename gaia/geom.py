"""Times, Gaia's place, two-body motion and orbit fits for the 5.5 to 30 au search (own code)."""
import numpy as np, numba as nb, os, math
GM = 2.959122082855911e-4 * 1.00134      # Sun plus planets, au^3/day^2, used about the barycentre for short arcs
AS = 206264.80624709636
CL = 173.1446326846693
W = os.environ.get("GAIA_WORK", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "work"))
_o = np.load(W + "/obmt_tcb.npy"); _g = np.load(W + "/gaia_eph.npy"); J2010 = 2455197.5
T0 = 2457900.0                            # all times below: days TDB from this date
def tid_time(tid):
    """transit_id to TDB days from T0."""
    tcb = np.interp((np.asarray(tid, np.int64) >> 17) * 204800.0, _o[:, 0], _o[:, 1]) + J2010
    return tcb - (1.550519768e-8 * (tcb - 2443144.5003725)) - T0
_e = np.radians(23.4392911); _E = np.array([[1, 0, 0], [0, np.cos(_e), np.sin(_e)], [0, -np.sin(_e), np.cos(_e)]])     # equator to ecliptic
def turn(phase):
    c, s = np.cos(np.radians(phase)), np.sin(np.radians(phase))
    return _E.T @ np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]) @ _E
def gaia_pos(t, phase=0.0):
    """Barycentric place of Gaia. A phase in degrees gives a control sky: Gaia's orbit turned about the ecliptic pole.
    180 is the reversed parallax. Detections, dates, scan pattern and clustering stay the same."""
    jd = np.asarray(t) + T0; i = np.clip(np.searchsorted(_g[:, 0], jd) - 1, 0, len(_g) - 2)
    h = _g[i + 1, 0] - _g[i, 0]; s = ((jd - _g[i, 0]) / h)[..., None]; h = h[..., None]
    p = (2*s**3-3*s**2+1)*_g[i, 1:4] + (s**3-2*s**2+s)*h*_g[i, 4:7] + (3*s**2-2*s**3)*_g[i+1, 1:4] + (s**3-s**2)*h*_g[i+1, 4:7]
    return p if phase == 0 else p @ turn(phase).T
def unit(ra, dec):
    a, d = np.radians(np.asarray(ra, float)), np.radians(np.asarray(dec, float))
    return np.stack([np.cos(d)*np.cos(a), np.cos(d)*np.sin(a), np.sin(d)], -1)
def radec(u):
    u = np.asarray(u); n = np.linalg.norm(u, axis=-1)
    return np.degrees(np.arctan2(u[..., 1], u[..., 0])) % 360, np.degrees(np.arcsin(u[..., 2] / n))

@nb.njit(cache=True, fastmath=True)
def grav(x, v, t):
    """Two-body displacement from straight-line motion after t days (universal variables, elliptic or hyperbolic)."""
    r0 = math.sqrt(x[0]**2+x[1]**2+x[2]**2); v2 = v[0]**2+v[1]**2+v[2]**2; rv = x[0]*v[0]+x[1]*v[1]+x[2]*v[2]
    al = 2/r0 - v2/GM; sm = math.sqrt(GM); s = rv/sm; chi = sm*t/r0
    C = 0.5; S = 1/6.
    for _ in range(12):
        z = al*chi*chi
        if abs(z) < 0.05: C = 0.5 - z/24 + z*z/720 - z**3/40320; S = 1/6. - z/120 + z*z/5040 - z**3/362880
        elif z > 0: q = math.sqrt(z); C = (1-math.cos(q))/z; S = (q-math.sin(q))/(q*z)
        else:
            q = math.sqrt(-z)
            if q > 50: q = 50.
            C = (math.cosh(q)-1)/(-z); S = (math.sinh(q)-q)/(q*(-z))
        c2 = chi*chi
        F = s*c2*C + (1-al*r0)*c2*chi*S + r0*chi - sm*t
        dF = s*chi*(1-z*S) + (1-al*r0)*c2*C + r0
        d = F/dF; chi -= d
        if abs(d) < 1e-11: break
    f1 = -chi*chi*C/r0                     # f - 1
    g1 = -chi**3*S/sm                      # g - t
    return f1*x[0]+g1*v[0], f1*x[1]+g1*v[1], f1*x[2]+g1*v[2]

# planets: what the two-body path about the barycentre leaves out (session C, 24 Dec 2026). The difference between the
# path under the Sun and four giant planets and the two-body path is tabulated every 4 days and taken off Gaia's place.
_pl = np.load(W + "/planets.npy"); PLT0 = _pl[0, 0, 0] - T0; PLX = np.ascontiguousarray(_pl[:, :, 1:4].transpose(1, 0, 2)); PLN = len(PLX)
PLM = 2.959122082855911e-4 * np.array([1.0, 1/1047.348644, 1/3497.9018, 1/22902.98, 1/19412.26]); NK = 150
@nb.njit(cache=True, fastmath=True)
def _acc(x, t, a):
    f = (t-PLT0)/2; i = min(max(0, int(f)), PLN-2); f -= i; a[:] = 0
    for b in range(5):
        d0 = PLX[i, b, 0]*(1-f)+PLX[i+1, b, 0]*f-x[0]; d1 = PLX[i, b, 1]*(1-f)+PLX[i+1, b, 1]*f-x[1]; d2 = PLX[i, b, 2]*(1-f)+PLX[i+1, b, 2]*f-x[2]
        r = d0*d0+d1*d1+d2*d2; g = PLM[b]/(r*math.sqrt(r)); a[0] += g*d0; a[1] += g*d1; a[2] += g*d2
@nb.njit(cache=True, fastmath=True)
def perturb(p, A, t0, G0, ta, tb, dl):
    """dl[NK+k] = place under all bodies minus two-body place, at t0+4k days, for ta..tb; constant outside."""
    d = 1/p[2]; X0 = np.empty(3); V0 = np.empty(3); x = np.empty(3); v = np.empty(3); y = np.empty(3); a1 = np.empty(3); a2 = np.empty(3); a3 = np.empty(3)
    for k in range(3):
        X0[k] = G0[k]+d*(p[0]*A[0, k]+p[1]*A[1, k]+A[2, k]); V0[k] = d*(p[3]*A[0, k]+p[4]*A[1, k]+p[5]*A[2, k])
    dl[:] = 0
    for s in (1, -1):
        h = 4.*s; n = min(NK, max(0, int(math.ceil((tb-t0 if s == 1 else t0-ta)/4))+1)); x[:] = X0; v[:] = V0; t = t0
        for q in range(1, n+1):
            _acc(x, t, a1)
            for k in range(3): y[k] = x[k]+0.5*h*v[k]+0.125*h*h*a1[k]
            _acc(y, t+0.5*h, a2)
            for k in range(3): y[k] = x[k]+h*v[k]+0.5*h*h*a2[k]
            _acc(y, t+h, a3)
            for k in range(3): x[k] += h*v[k]+h*h/6*(a1[k]+2*a2[k]); v[k] += h/6*(a1[k]+4*a2[k]+a3[k])
            t += h; tau = t-t0; g0, g1, g2 = grav(X0, V0, tau); j = NK+s*q
            dl[j, 0] = x[0]-X0[0]-V0[0]*tau-g0; dl[j, 1] = x[1]-X0[1]-V0[1]*tau-g1; dl[j, 2] = x[2]-X0[2]-V0[2]*tau-g2
        for q in range(n+1, NK+1): dl[NK+s*q] = dl[NK+s*n]
@nb.njit(cache=True, fastmath=True)
def shift(t, t0, dl, G):
    """Gaia's place minus the neglected motion."""
    f = (t-t0)/4+NK; i = min(max(0, int(f)), 2*NK-1); f = min(max(f-i, 0.), 1.)
    for k in range(3): G[k] -= dl[i, k]*(1-f)+dl[i+1, k]*f

@nb.njit(cache=True, fastmath=True)
def frame(u):
    """Tangent-plane axes: east, north, outward."""
    A = np.empty((3, 3)); h = math.sqrt(u[0]**2+u[1]**2); h = max(h, 1e-9)
    A[0, 0] = -u[1]/h; A[0, 1] = u[0]/h; A[0, 2] = 0
    A[1, 0] = -u[2]*u[0]/h; A[1, 1] = -u[2]*u[1]/h; A[1, 2] = h
    A[2] = u
    return A

@nb.njit(cache=True, fastmath=True)
def model(p, A, t0, G0, t, G, out):
    """Tangent-plane place (radians) for p = (a, b, g, da, db, dg); g = 1/distance from Gaia at t0. Also light time."""
    d = 1/p[2]
    X = np.empty(3); V = np.empty(3)
    for k in range(3):
        X[k] = G0[k] + d*(p[0]*A[0, k]+p[1]*A[1, k]+A[2, k]); V[k] = d*(p[3]*A[0, k]+p[4]*A[1, k]+p[5]*A[2, k])
    tau = t - t0
    for _ in range(2):
        a, b, c = grav(X, V, tau)
        q0 = X[0]+V[0]*tau+a-G[0]; q1 = X[1]+V[1]*tau+b-G[1]; q2 = X[2]+V[2]*tau+c-G[2]
        tau = t - t0 - (math.sqrt(q0*q0+q1*q1+q2*q2) - d)/CL
    x = A[0, 0]*q0+A[0, 1]*q1+A[0, 2]*q2; y = A[1, 0]*q0+A[1, 1]*q1+A[1, 2]*q2; z = A[2, 0]*q0+A[2, 1]*q1+A[2, 2]*q2
    out[0] = x/z; out[1] = y/z

@nb.njit(cache=True, fastmath=True)
def solve6(M, b):
    """Gauss elimination with pivots; returns solution."""
    n = len(b); M = M.copy(); b = b.copy()
    for i in range(n):
        p = i
        for k in range(i+1, n):
            if abs(M[k, i]) > abs(M[p, i]): p = k
        if p != i:
            for k in range(n): M[i, k], M[p, k] = M[p, k], M[i, k]
            b[i], b[p] = b[p], b[i]
        if M[i, i] == 0: return np.full(n, np.nan)
        for k in range(i+1, n):
            f = M[k, i]/M[i, i]
            for m in range(i, n): M[k, m] -= f*M[i, m]
            b[k] -= f*b[i]
    for i in range(n-1, -1, -1):
        for k in range(i+1, n): b[i] -= M[i, k]*b[k]
        b[i] /= M[i, i]
    return b

@nb.njit(cache=True, fastmath=True)
def fit(U, T, G, p, A, t0, G0, sig, nit):
    """Least squares over detections U (n,3) at T with Gaia at G. p is changed in place. Radial speed has a weak prior
    (0.35 of escape speed). Returns chi2 of the data and the normal matrix. sig in radians."""
    n = len(T); N = np.zeros((6, 6)); o = np.empty(2); o1 = np.empty(2); q = np.empty(6); chi = 1e99
    X = np.empty((n, 2))
    for i in range(n):
        z = U[i, 0]*A[2, 0]+U[i, 1]*A[2, 1]+U[i, 2]*A[2, 2]
        X[i, 0] = (U[i, 0]*A[0, 0]+U[i, 1]*A[0, 1]+U[i, 2]*A[0, 2])/z; X[i, 1] = (U[i, 0]*A[1, 0]+U[i, 1]*A[1, 1]+U[i, 2]*A[1, 2])/z
    st = np.array([1e-6, 1e-6, 1e-5, 1e-7, 1e-7, 1e-6])
    for it in range(nit+1):
        N[:] = 0; b = np.zeros(6); chi = 0.
        for i in range(n):
            model(p, A, t0, G0, T[i], G[i], o); r0 = X[i, 0]-o[0]; r1 = X[i, 1]-o[1]; chi += (r0*r0+r1*r1)/sig**2
            J = np.empty((6, 2))
            for k in range(6):
                q[:] = p; q[k] += st[k]; model(q, A, t0, G0, T[i], G[i], o1); J[k, 0] = (o1[0]-o[0])/st[k]; J[k, 1] = (o1[1]-o[1])/st[k]
            for k in range(6):
                b[k] += (J[k, 0]*r0+J[k, 1]*r1)/sig**2
                for m in range(6): N[k, m] += (J[k, 0]*J[m, 0]+J[k, 1]*J[m, 1])/sig**2
        w = 1/(0.35**2*2*GM*p[2]**3); N[5, 5] += w; b[5] -= w*p[5]
        if it == nit: break
        # scaled solve
        D = np.empty(6); M = np.empty((6, 6))
        for k in range(6): D[k] = 1/math.sqrt(N[k, k]+1e-300)
        for k in range(6):
            for m in range(6): M[k, m] = N[k, m]*D[k]*D[m]
            M[k, k] += 1e-9
        d = solve6(M, b*D)*D
        if not np.isfinite(d[0]): return 1e99, N
        g = p[2]+d[2]
        if g < 0.02: d *= (0.02-p[2])/d[2] if d[2] != 0 else 0
        elif g > 0.4: d *= (0.4-p[2])/d[2]
        for k in range(6): p[k] += d[k]
    return chi, N
