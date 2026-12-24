import numpy as np, orb, json
from scipy.optimize import least_squares
T1, T2 = 2458150., 2461500.
def model(st, t0, obs):
    f = orb.integrate(st, t0, T1, T2); r = np.empty(len(obs['jd'])); d = np.empty(len(obs['jd']))
    for s in set(obs['site']):
        m = np.array([x == s for x in obs['site']]); r[m], d[m], _ = orb.radec(f, obs['jd'][m], s)
    return r, d, f
def resid(st, t0, obs):
    r, d, _ = model(st, t0, obs)
    return np.concatenate([(obs['ra'] - r) * np.cos(np.radians(obs['dec'])) * 3600 / obs['sig'], (obs['dec'] - d) * 3600 / obs['sig']])
def fit(st0, t0, obs, iters=4):
    st = np.array(st0, float); h = np.array([1e-5] * 3 + [1e-8] * 3)
    for it in range(iters):
        r0 = resid(st, t0, obs); J = np.empty((len(r0), 6))
        for k in range(6):
            s2 = st.copy(); s2[k] += h[k]; J[:, k] = (resid(s2, t0, obs) - r0) / h[k]
        sc = np.linalg.norm(J, axis=0); U, sv, Vt = np.linalg.svd(J / sc, full_matrices=False)
        dx = -(Vt.T @ ((U.T @ r0) / sv)) / sc; st = st + dx
    r0 = resid(st, t0, obs); C = np.linalg.inv((J / sc).T @ (J / sc)) / np.outer(sc, sc)
    return st, r0, C, J
def tracklets():
    O = json.load(open('/home/user/tess-moving-objects/results/followup/peak2_itf.json'))['observations']
    return dict(jd=np.array([orb.parse_mpc_date(o['utc']) for o in O]), ra=np.array([orb.sex(o['ra'], o['dec'])[0] for o in O]), dec=np.array([orb.sex(o['ra'], o['dec'])[1] for o in O]), site=[o['site'] for o in O], sig=np.full(len(O), 0.15))
def cat(a, b):
    return dict(jd=np.concatenate([a['jd'], b['jd']]), ra=np.concatenate([a['ra'], b['ra']]), dec=np.concatenate([a['dec'], b['dec']]), site=list(a['site']) + list(b['site']), sig=np.concatenate([a['sig'], b['sig']]))
def el_sigma(st, t0, C):
    e0 = orb.elements(st, t0); keys = ['a', 'e', 'i', 'node', 'peri', 'M', 'q', 'r']; G = np.empty((len(keys), 6)); h = np.array([1e-6] * 3 + [1e-9] * 3)
    for k in range(6):
        s2 = st.copy(); s2[k] += h[k]; e2 = orb.elements(s2, t0); G[:, k] = [(e2[x] - e0[x]) / h[k] for x in keys]
    return {x: (float(e0[x]), float(np.sqrt(G[j] @ C @ G[j]))) for j, x in enumerate(keys)}
