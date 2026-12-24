"""Dense first stage for fields with few ZTF images: python dense.py RUN OUT LO HI [NDRAW]
1. Draws NDRAW bound orbits from the TESS track (ln distance and radial speed flat as in search/orbit.py, place and rate with the
   errors of the track), 2-body motion over LO..HI days, and sums the difference images along each.
2. The 2000 best (z^2/2 minus the TESS chi^2/2) are improved by random steps, images and TESS together.
3. The same search with all images shifted to 4 other places gives the chance level.
The best orbits go to run/OUT/orbit.pkl as a start for years.py."""
import sys, time; from e7 import *; import years as Y; from astropy.time import Time; from astropy.coordinates import EarthLocation; import astropy.units as u
nm, out, lo, hi = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]); ND = int(sys.argv[5]) if len(sys.argv) > 5 else 800000; AS = 206264.806; t_ = time.time()
o = Path(W + 'run/' + nm); od = Path(W + 'run/' + out); od.mkdir(exist_ok=True); h, S = pickle.load(open(o / 'orbit.pkl', 'rb')); C = f.Cloud(S, 1500, lo - 20, hi + 20, h=4.); mj0 = C.T0 - 2400000.5
have = json.load(open(o / 'ylist.json')) if (o / 'ylist.json').exists() else dict(days=[], images={}); bad = Y.lister(C, lo, hi, have); (o / 'ylist.json').write_text(json.dumps(have)); (od / 'ylist.json').write_text(json.dumps(have))
rows = Y.thin(sorted((r for r in have['images'].values() if lo <= r['day'] <= hi and r['maglim'] > 20.), key=lambda r: r['mjd'])); half = int(min(330, 45 + 30 * max(max(C.middle(mj0 + d)[2:]) for d in (lo, hi)))); fn = od / 'dense.npz'
for k in range(4):
    if fn.exists(): D = dict(np.load(fn)); [D.pop(q) for q in list(D) if D[q].size == 1]; np.savez(fn, **D)
    D = f.ztf_cutouts(C, rows, fn, half=half, minlim=20., log=lambda *a, **k: None); miss = sum(v.size == 1 for v in D.values())
    if not miss: break
F = f.YearFit(S, D); n = len(F.day); print(nm, 'listed', len(rows), 'used', n, 'missing after 4 tries', miss, 'no list answer', bad, 'half width', half, round(time.time() - t_), 's', flush=True)
psi, phi, ra0, de0 = F.v['psi'], F.v['phi'], np.radians(F.v['ra']), np.radians(F.v['de']); H = F.H; fr = S['frame']
def model(jd, ob):
    M = orbit.Model.__new__(orbit.Model); M.__dict__.update(fr); M.dt = jd - 2457000 - M.t0; M.R = ob - known.sun_state(jd)[0]; return M
MZ = model(F.v['jd'], F.v['ob']); e_ = np.c_[-np.sin(ra0), np.cos(ra0), 0 * ra0]; n_ = np.c_[-np.sin(de0) * np.cos(ra0), -np.sin(de0) * np.sin(ra0), np.cos(de0)]; c_ = np.c_[np.cos(de0) * np.cos(ra0), np.cos(de0) * np.sin(ra0), np.sin(de0)]
Kn = json.load(open(R + ('part-c/s%04d_%d_%d' % (h.get('fd') or FD.get(nm, (7, 1, 4)))) + ('' if nm in FAST else '_slow') + '.json')); x = np.median(S['chain'], 0)
F0, J = stub(fd=tuple(h.get('fd') or FD.get(nm, (7, 1, 4))), mode='fast' if nm in FAST else 'slow'); O = known.tess(F0.meta['sector']); ts = F0.t - O(F0.t) @ fr['n'] / known.CLIGHT; MT = model(ts + 2457000, O(ts))
top = S['chain'][np.argsort(-S['chain_z'])[:1]]                                      # TESS track = best orbit of the TESS fit, seen from TESS
def tplane(p): D_ = MT.sky(p); z = D_ @ fr['n']; return np.stack([D_ @ fr['e'] / z, D_ @ fr['q'] / z], -1)
Yt = tplane(top)[0]; sg = (h.get('sig') or PK[nm][2]) / AS; B = np.c_[np.ones(len(ts)), MT.dt]; A = np.linalg.pinv(B); Lc = np.linalg.cholesky(np.linalg.inv(B.T @ B)) * sg
# seconds to first order: chi^2 of the TESS track for any orbit
chi = lambda p: (((tplane(p) - Yt) / sg)**2).sum((1, 2))
def bound(p): X, V = MT.state(p); return (V * V).sum(1) < 2 * orbit.GM / np.linalg.norm(X, axis=1)
def place(p): D_ = MZ.sky(p); z = np.einsum('nij,ij->ni', D_, c_); return np.einsum('nij,ij->ni', D_, e_) / z * AS, np.einsum('nij,ij->ni', D_, n_) / z * AS
def score(p, off=(0., 0.), xy=None):
    x, y = place(p) if xy is None else xy; x = x + off[0] + H; y = y + off[1] + H; ok = (x > 0) & (x < 2 * H - 1) & (y > 0) & (y < 2 * H - 1); a, b = np.rint(np.where(ok, x, 0)).astype(int), np.rint(np.where(ok, y, 0)).astype(int); i = np.arange(n)[None]; s = (psi[i, b, a] * ok).sum(1); w = (phi[i, b, a] * ok).sum(1); return np.where(ok.mean(1) > .6, s / np.sqrt(np.maximum(w, 1e-9)), 0.)
rng = np.random.default_rng(7); lim = np.log(np.percentile(S['delta'], [.1, 99.9])) + [-.03, .03]
def draw(m):
    p = np.zeros((m, 6)); p[:, 4] = rng.uniform(*lim, m); d = np.exp(p[:, 4]); ve = np.sqrt(2 * orbit.GM / np.linalg.norm(fr['R0'] + d[:, None] * fr['n'], axis=1)); p[:, 5] = rng.uniform(-1, 1, m) * ve / d
    for _ in range(3): k = np.einsum('ij,njk->nik', A, Yt - tplane(p)); p[:, :2] += k[:, 0]; p[:, 2:4] += k[:, 1]
    g = np.einsum('ij,njk->nik', Lc, rng.normal(size=(m, 2, 2))); p[:, :2] += g[:, 0]; p[:, 2:4] += g[:, 1]; return p[bound(p)]
P = []
while sum(map(len, P)) < ND: q = draw(8000); P.append(q[chi(q) < 40].astype('f8'))
P = np.concatenate(P); X2 = np.concatenate([chi(P[k:k + 8000]) for k in range(0, len(P), 8000)]); X2 -= X2.min(); print('orbits', len(P), round(time.time() - t_), 's', flush=True); sd = P.std(0); XY = [tuple(v.astype('f4') for v in place(P[k:k + 8000])) for k in range(0, len(P), 8000)]
def search(off, keep=2000, it=50):
    z = np.concatenate([score(None, off, q) for q in XY]); l = np.maximum(z, 0)**2 / 2 - X2 / 2; k = np.argpartition(-l, keep)[:keep]; p, l, z = P[k], l[k], z[k]
    for s in range(it):
        sc = .25 * (.93**s); q = p + rng.normal(size=p.shape) * sd * sc * rng.choice([1., .3], (len(p), 1)); 
        if s % 2: j = rng.integers(len(p), size=(len(p), 2)); q = p + (p[j[:, 0]] - p[j[:, 1]]) * sc * rng.random((len(p), 1))
        # keep the TESS place and rate when distance or radial speed change
        k2 = np.einsum('ij,njk->nik', A, tplane(p) - tplane(q)); g = np.einsum('ij,njk->nik', Lc, rng.normal(size=(len(p), 2, 2))) * sc * 2; q[:, :2] += k2[:, 0] + g[:, 0]; q[:, 2:4] += k2[:, 1] + g[:, 1]; b = bound(q); zq = np.where(b, score(q, off), 0); lq = np.where(b, np.maximum(zq, 0)**2 / 2 - chi(q) / 2, -1e9); y = lq > l; p[y], l[y], z[y] = q[y], lq[y], zq[y]
    j = np.argsort(-l); return p[j], l[j], z[j]
p, l, z = search((0., 0.)); print('best: gain %.1f S/N %.2f' % (l[0], z[0]), 'next clearly other orbits', flush=True); el = orbit.pack(fr, p[:400], z[:400])['el']; seen = []
for i in range(400):
    if all(abs(el['r'][i] - el['r'][q]) > 1 or abs(el['i'][i] - el['i'][q]) > 1 for q in seen):
        seen.append(i); print('   gain %.1f S/N %.2f' % (l[i], z[i]), {k: round(float(v[i]), 3) for k, v in el.items()})
    if len(seen) > 5: break
w = l > l[0] - 8; q = p[w][:200]; q = q if len(q) > 12 else p[:50]; c = np.repeat(q, 5, 0) + rng.normal(size=(len(q) * 5, 6)) * np.maximum(q.std(0), sd * 1e-3) * .3; S2 = dict(S, chain=np.r_[p[:1], c], chain_z=np.r_[l[0], np.full(len(c), l[0] - 5)]); pickle.dump((h, S2), open(od / 'orbit.pkl', 'wb'))
ct = []
for a in np.arange(4) * np.pi / 2 + .5: q = search((60 * np.cos(a), 60 * np.sin(a))); ct.append((round(float(q[1][0]), 1), round(float(q[2][0]), 2)))
ct.sort(reverse=True); print('4 shifted places (gain, S/N):', ct, round(time.time() - t_), 's', flush=True)
(od / 'dense.json').write_text(json.dumps(dict(images=n, window=[lo, hi], orbits=len(P), gain=float(l[0]), sn=float(z[0]), best={k: float(v[0]) for k, v in el.items()}, shifted=ct)))
