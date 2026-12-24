"""Own orbit from the early ZTF images alone (before 2021-04-01). No TESS term, no prior. Reads stamps_early.npz only.
Six corrections to the barycentric state at the epoch of peak4_orbit.json; image offsets are linear in them (checked at the
end against a full integration). Objective: stack S/N. Search: random points in a box of +-BOX arcsec (rms image
displacement) along each of the six principal directions of the Jacobian, then local refinement of the best 300.
The box is centred on the final orbit. That is the only way later data enter: an early-only optimum outside the box
would be missed. The box is much wider than the peak (about 1" per direction)."""
import numpy as np, json, sys, time, eph, lib
from scipy.optimize import minimize
BOX = float(sys.argv[1]) if len(sys.argv) > 1 else 6.; NS = int(float(sys.argv[2])) if len(sys.argv) > 2 else 1000000
tag = sys.argv[3] if len(sys.argv) > 3 else 'early'; src = sys.argv[4] if len(sys.argv) > 4 else 'early'
Z = np.load(lib.W + f'stamps_{src}.npz'); psi, phi, meta = Z['psi'], Z['phi'], Z['meta']; n = len(psi); H = 60
J0 = json.load(open('../../results/followup/peak4_orbit.json')); s0 = np.array(J0['barycentric_icrf_state_au_auday']); ep = J0['epoch_jd_tdb']
tdb, ob = eph.observer(meta[:, 0]); ra0, de0 = meta[:, 1], meta[:, 2]
def offs(s):
    O = eph.Orbit(s, ep, tdb.min() - 5, tdb.max() + 5); ra, de, _ = O.seen(tdb, ob); return np.c_[eph.off(ra, de, ra0, de0)]      # n,2
if src == 'ctl':           # displaced control: the stamp centres stand in for the orbit
    _raw = offs; _c = _raw(s0); offs = lambda s: _raw(s) - _c
e0 = offs(s0); print('images', n, 'days', round(meta[:, 0].min() - 2400000.5), 'to', round(meta[:, 0].max() - 2400000.5), 'final orbit vs stamp centres, max arcsec', abs(e0).max(), flush=True)
d = np.r_[[1e-4] * 3, [1e-7] * 3]; Jc = np.stack([(offs(s0 + d[k] * np.eye(6)[k]) - e0) / d[k] for k in range(6)], 2)       # n,2,6
U, S, Vt = np.linalg.svd(Jc.reshape(2 * n, 6), full_matrices=False); T = Vt.T / S * np.sqrt(2 * n)      # state change per unit y; 1 unit = 1" rms
print('state change (au, au/d) for 1" rms along each direction:', np.abs(T).max(0), flush=True)
A = np.einsum('nik,kj->nij', Jc, T)       # n,2,6
from scipy.ndimage import spline_filter, map_coordinates
# cubic splines, so that the objective has no kinks at the stamp grid (the grid is centred on the final orbit; with
# bilinear reading the optimiser stopped exactly on the grid node, i.e. on the final orbit: a leak, found and removed)
cps = [spline_filter(p.astype('f8'), 3) for p in psi]; cph = [spline_filter(p.astype('f8'), 3) for p in phi]
def sn(Y, base=e0):
    Y = np.atleast_2d(Y); o = base[:, :, None] + A @ Y.T      # n,2,m
    x = o[:, 0] / .5 + H; y = o[:, 1] / .5 + H; a = np.zeros(Y.shape[0]); b = np.zeros(Y.shape[0])
    for i in range(n):
        a += map_coordinates(cps[i], [y[i], x[i]], order=3, prefilter=False, mode='constant', cval=0.); b += map_coordinates(cph[i], [y[i], x[i]], order=3, prefilter=False, mode='constant', cval=0.)
    return a / np.sqrt(np.maximum(b, 1e-9))
print('S/N on the final orbit (early images only)', sn(np.zeros(6))[0], flush=True)
rng = np.random.default_rng(11); t0 = time.time(); best = []
for k in range(0, NS, 4000):
    Y = rng.uniform(-BOX, BOX, (4000, 6)); z = sn(Y); j = np.argsort(-z)[:20]; best += [(z[i], *Y[i]) for i in j]
    if k % 100000 == 0: print(time.strftime('%H:%M:%S'), k, 'best so far %.2f' % max(b[0] for b in best), flush=True)
best = np.array(sorted(best, key=lambda b: -b[0])[:300]); print('random search: top S/N', best[:8, 0].round(2), 'all-sample count', NS, flush=True); print('best random point y', best[0, 1:].round(2))
loc = []; starts = []
for b in best:                                   # 40 starts at least 1" apart
    if all(np.abs(b[1:] - q[1:]).max() > 1. for q in starts): starts.append(b)
    if len(starts) == 40: break
for b in starts:                                 # shrinking random search around each start
    c, zc, sg = b[1:].copy(), b[0], 1.
    for it in range(14):
        Y = c + sg * rng.normal(size=(1500, 6)); z = sn(Y); j = z.argmax()
        if z[j] > zc: c, zc = Y[j], z[j]
        sg *= .65
    loc.append((zc, *c))
r = minimize(lambda y: -sn(y)[0], max(loc)[1:], method='Nelder-Mead', options=dict(xatol=.005, fatol=1e-4, maxiter=1200, initial_simplex=np.array(max(loc)[1:]) + np.r_[np.zeros((1, 6)), .1 * np.eye(6)])); loc.append((-r.fun, *r.x))
loc = np.array(sorted(loc, key=lambda b: -b[0])); uniq = []
for l in loc:
    if all(np.abs(l[1:] - q[1:]).max() > .5 for q in uniq): uniq.append(l)
uniq = np.array(uniq); print('distinct local optima (S/N, y in arcsec rms):'); [print('  %.2f' % q[0], q[1:].round(2)) for q in uniq[:8]]
yb = uniq[0, 1:]; sb = s0 + T @ yb; e1 = offs(sb); lin = e0 + A @ yb; print('linear vs integrated offsets at the optimum, max arcsec', abs(e1 - lin).max())
r = minimize(lambda y: -sn(y, e1)[0], np.zeros(6), method='Nelder-Mead', options=dict(xatol=.003, fatol=1e-5, maxiter=800, initial_simplex=np.r_[np.zeros((1, 6)), .2 * np.eye(6)]))
sb = sb + T @ r.x; e2 = offs(sb); zb = sn(np.zeros(6), e2)[0]; print('refined: S/N %.2f, moved by' % zb, r.x.round(3))
# curvature of S/N^2/2 -> formal covariance in y, then in state
h = .25; Hs = np.zeros((6, 6)); f = lambda y: sn(y, e2)[0] ** 2 / 2; I6 = np.eye(6) * h; f0 = f(np.zeros(6))
for a in range(6):
    for b in range(a, 6):
        Hs[a, b] = Hs[b, a] = (f(I6[a] + I6[b]) - f(I6[a] - I6[b]) - f(-I6[a] + I6[b]) + f(-I6[a] - I6[b])) / (4 * h * h)
ev = np.linalg.eigvalsh(-Hs); print('curvature eigenvalues (1/arcsec^2)', ev.round(2))
Cy = np.linalg.inv(-Hs) if ev.min() > 0 else np.full((6, 6), np.nan); Cs = T @ Cy @ T.T
el = eph.elements(sb, ep); print('elements', {k: round(float(v), 4) for k, v in el.items()}); print('final-orbit elements', {k: round(float(v), 4) for k, v in J0['elements'].items()})
json.dump(dict(state=sb.tolist(), epoch_jd_tdb=ep, sn_early=float(zb), n_images=int(n), last_image_jd=float(meta[:, 0].max()), elements={k: float(v) for k, v in el.items()}, cov_state=Cs.tolist(), T=T.tolist(), cov_y=Cy.tolist(),
               y_from_final=(np.linalg.pinv(T) @ (sb - s0)).tolist(), optima=uniq[:10].tolist(), box_arcsec=BOX, random_points=NS, sn_final_orbit_on_early=float(sn(np.zeros(6))[0]),
               note='fit to ZTF images before 2021-04-01 only; no TESS term; made ' + time.strftime('%Y-%m-%d %H:%M:%S UTC', time.gmtime())), open(f'orbit_{tag}.json', 'w'), indent=1)
print('saved', f'orbit_{tag}.json', round(time.time() - t0), 's')
