"""Numba kernels: Kepler drift, planetary kicks, ephemeris. Units AU, day, ICRF equatorial."""
import numpy as np, numba as nb
K2 = 0.01720209895**2           # GM Sun, AU^3/day^2
C = 173.144632674               # AU/day
EPS = np.deg2rad(84381.448/3600)

@nb.njit(fastmath=True, cache=True)
def stumpff(z):
    if z > 1e-3:
        s = np.sqrt(z); return (1-np.cos(s))/z, (s-np.sin(s))/(z*s)
    if z < -1e-3:
        s = np.sqrt(-z); return (1-np.cosh(s))/z, (np.sinh(s)-s)/(-z*s)
    return .5-z/24+z*z/720-z**3/40320, 1/6-z/120+z*z/5040-z**3/362880

@nb.njit(cache=True, error_model='numpy')
def drift(y, dt):
    """Two-body step about the Sun, universal variables, in place."""
    r0 = np.sqrt(y[0]**2+y[1]**2+y[2]**2)
    v2 = y[3]**2+y[4]**2+y[5]**2
    k = np.sqrt(K2)
    u = (y[0]*y[3]+y[1]*y[4]+y[2]*y[5])/k
    a = 2/r0-v2/K2
    x = k*dt/r0 if a <= 0 or abs(dt)*k*a**1.5 < .5 else k*dt*a
    for _ in range(60):
        z = a*x*x
        c, s = stumpff(z)
        F = u*x*x*c+(1-a*r0)*x**3*s+r0*x-k*dt
        d = u*x*(1-z*s)+(1-a*r0)*x*x*c+r0
        dd = u*(1-z*c)+(1-a*r0)*x*(1-z*s)
        q = np.sqrt(abs(16*d*d-20*F*dd))      # Laguerre, n=5
        dx = 5*F/(d+q) if d > 0 else 5*F/(d-q)
        x -= dx
        if abs(dx) < 1e-13*(1+abs(x)): break
    z = a*x*x
    c, s = stumpff(z)
    f = 1-x*x*c/r0; g = dt-x**3*s/k
    X = f*y[0]+g*y[3]; Y = f*y[1]+g*y[4]; Z = f*y[2]+g*y[5]
    r = np.sqrt(X*X+Y*Y+Z*Z)
    gd = 1-x*x*c/r; fd = k*x*(z*s-1)/(r*r0)
    vx = fd*y[0]+gd*y[3]; vy = fd*y[1]+gd*y[4]; vz = fd*y[2]+gd*y[5]
    y[0] = X; y[1] = Y; y[2] = Z; y[3] = vx; y[4] = vy; y[5] = vz

@nb.njit(fastmath=True, cache=True)
def kick(y, P, gm, h):
    """P[j]: heliocentric planet positions at this time. Direct plus indirect term."""
    ax = ay = az = 0.
    for j in range(len(gm)):
        px, py, pz = P[j, 0], P[j, 1], P[j, 2]
        dx = px-y[0]; dy = py-y[1]; dz = pz-y[2]
        d2 = dx*dx+dy*dy+dz*dz+1e-12
        p2 = px*px+py*py+pz*pz
        d = 1/(d2*np.sqrt(d2)); p = 1/(p2*np.sqrt(p2))
        ax += gm[j]*(dx*d-px*p); ay += gm[j]*(dy*d-py*p); az += gm[j]*(dz*d-pz*p)
    y[3] += h*ax; y[4] += h*ay; y[5] += h*az

@nb.njit(parallel=True, cache=True, error_model='numpy')
def propagate(Y, t0, grid0, step, T, gm, targets, sub):
    """Drift-kick-drift from each object's own epoch t0 to grid day-indices targets (descending
    index into T). T[i] = planet positions at grid0+i*0.5 day. sub[i] = step in days (1 or 4).
    First step brings the object onto the integer-day grid."""
    n = len(Y); m = len(targets)
    out = np.zeros((m, n, 6), np.float32)
    lo = targets.min(); hi = targets.max()
    for i in nb.prange(n):
        d0 = int(np.round(t0[i]-grid0))
        for sgn in (-1, 1):
            y = Y[i].copy(); d = d0
            for k in range(m):
                if targets[k] == d0 and sgn == 1: out[k, i] = y
            end = lo if sgn < 0 else hi
            if (end-d)*sgn <= 0: continue
            kk = m-1 if sgn < 0 else 0
            while kk >= 0 and kk < m and (targets[kk]-d)*sgn <= 0: kk += sgn
            while kk >= 0 and kk < m:
                h = min(sub[i], (targets[kk]-d)*sgn)*sgn
                drift(y, h/2)
                kick(y, T[2*d+h], gm, float(h))
                drift(y, h/2)
                d += h
                if d == targets[kk]:
                    out[kk, i] = y; kk += sgn
    return out

@nb.njit(parallel=True, cache=True, error_model='numpy')
def observe(S, dt, sun, obs):
    """S: heliocentric states at reference time; dt: days from it; sun, obs barycentric at t.
    Returns astrometric unit vector (3), delta, r. Light time included."""
    n = len(S); out = np.zeros((n, 5))
    for i in nb.prange(n):
        y = np.empty(6); tau = 0.
        dl = 0.; X = Y = Z = r = 0.
        for it in range(3):
            y[:] = S[i]
            if y[0] == 0 and y[1] == 0: break
            drift(y, dt-tau)
            X = y[0]+sun[0]-obs[0]; Y = y[1]+sun[1]-obs[1]; Z = y[2]+sun[2]-obs[2]
            dl = np.sqrt(X*X+Y*Y+Z*Z); tau = dl/C
        if dl == 0: continue
        r = np.sqrt(y[0]**2+y[1]**2+y[2]**2)
        out[i, 0] = X/dl; out[i, 1] = Y/dl; out[i, 2] = Z/dl; out[i, 3] = dl; out[i, 4] = r
    return out

def elements_to_state(q, e, inc, node, peri, dtp):
    """Vectorised over arrays, any e. dtp = days since perihelion. Angles in radians, ecliptic J2000."""
    q, e, inc, node, peri, dtp = np.broadcast_arrays(*[np.asarray(v, float) for v in (q, e, inc, node, peri, dtp)])
    cw, sw, co, so, ci, si = np.cos(peri), np.sin(peri), np.cos(node), np.sin(node), np.cos(inc), np.sin(inc)
    P = np.stack([cw*co-sw*so*ci, cw*so+sw*co*ci, sw*si], -1)
    Q = np.stack([-sw*co-cw*so*ci, -sw*so+cw*co*ci, cw*si], -1)
    vp = np.sqrt(K2*(1+e)/q)
    Y = np.concatenate([P*q[..., None], Q*vp[..., None]], -1).reshape(-1, 6)
    d = dtp.reshape(-1)
    _drift_all(Y, d)
    c, s = np.cos(EPS), np.sin(EPS)
    R = np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
    return np.concatenate([Y[:, :3]@R.T, Y[:, 3:]@R.T], 1)

@nb.njit(parallel=True, cache=True, error_model='numpy')
def _drift_all(Y, d):
    for i in nb.prange(len(Y)):
        drift(Y[i], d[i])
