"""Session G: prediction test of the S17 1-4 orbit in another season (rule in s0017_1_4_1315_548_rules_G.txt, written before).
s17_2020.py FIT.json MJD0 MJD1 TAG     Orbits drawn from the fit's covariance (errors x 1.5), n-body (nb.py); ZTF difference images with worker B's loader (ztf_stack.load);
stacked S/N along each orbit, against the same orbits moved rigidly to 200 places 15 to 60 arcsec off the line."""
import sys, os, json, math, pickle, numpy as np, concurrent.futures as cf
sys.path.insert(0, '../code_F'); sys.path.insert(0, '/root/work/g_s17/b')
import nb, arc, archives as A, ztf_stack as Z
from astropy.time import Time
W = '/root/work/g_s17/'; F = json.load(open(sys.argv[1])); m0, m1, tag = float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]; y = np.array(F['state']); ep = F['epoch_mjd_tdb']; cov = np.array(F['cov']); AS = math.pi / 648000
NS = 1000; INFL = 1.5; CAP = 330; rng = np.random.default_rng(7)
def sky(y, m):
    t = Time(m, format='mjd', scale='utc').tdb.mjd; ob = nb.earth(t) + A.topo('ztf', tuple(m)); f = nb.integrate(y[:3], y[3:], ep, np.r_[t, ep], rtol=1e-10); a, d, D = nb.observe(f, t, ob); a, d = np.radians(a), np.radians(d); return np.stack([np.cos(d) * np.cos(a), np.cos(d) * np.sin(a), np.sin(d)], 1)
fr = W + f'rows_{tag}.pkl'
if os.path.exists(fr): rows = pickle.load(open(fr, 'rb'))
else:
    e = dict(F['elements']); e['epoch'] = ep; rows = A.ztf_irsa(e, m0, m1); pickle.dump(rows, open(fr, 'wb'))
print(len(rows), 'ZTF images listed', flush=True); t = np.array([r['mjd'] for r in rows]); U0 = sky(y, t); ra, de = np.arctan2(U0[:, 1], U0[:, 0]), np.arcsin(U0[:, 2]); e_ = np.stack([-np.sin(ra), np.cos(ra), 0 * ra], 1); q_ = np.cross(U0, e_)
fs = W + f'samples_{tag}.npz'
if os.path.exists(fs): z = np.load(fs); X, Yo = z['X'], z['Y']
else:
    S = np.r_[y[None], rng.multivariate_normal(y, INFL ** 2 * cov, NS)]; X = np.zeros((len(S), len(t))); Yo = np.zeros((len(S), len(t)))
    for i, s in enumerate(S):
        U = sky(s, t); w = (U * U0).sum(1); X[i] = (U * e_).sum(1) / w / AS; Yo[i] = (U * q_).sum(1) / w / AS
        if i % 200 == 0: print('  orbits', i, flush=True)
    np.savez(fs, X=X, Y=Yo, S=S)
ext = np.hypot(X, Yo).max(1); keep = ext <= CAP; print('orbits kept inside +-%d arcsec: %d of %d; 1 sigma spread at mid-window (after x%.1f): E %.0f N %.0f arcsec' % (CAP, keep.sum(), len(keep), INFL, X[1:, len(t) // 2].std(), Yo[1:, len(t) // 2].std()), flush=True)
X, Yo = X[keep], Yo[keep]; H = CAP + 70; fm = W + f'maps_{tag}.npz'
if os.path.exists(fm): z = np.load(fm); psi, phi, ok = z['psi'], z['phi'], z['ok']
else:
    def one(i):
        try: v = Z.load(rows[i], math.degrees(ra[i]) % 360, math.degrees(de[i]), H)
        except Exception as x: return None
        ps, ph = v; s1 = ps / np.sqrt(np.maximum(ph, 1e-12)); g = ph > 0
        if g.mean() < .2: return None
        nn = max(1.4826 * np.median(abs(s1[g])), 1); b = abs(s1 / nn) > 6; ps[b] = 0; ph[b] = 0; return (ps / nn ** 2).astype('f4'), (ph / nn ** 2).astype('f4')
    out = []
    with cf.ThreadPoolExecutor(2) as ex:
        for i, v in enumerate(ex.map(one, range(len(rows)))):
            out.append(v)
            if i % 20 == 0: print('  images', i, 'usable so far', sum(o is not None for o in out), flush=True)
    ok = np.array([o is not None for o in out]); psi = np.stack([o[0] for o in out if o is not None]); phi = np.stack([o[1] for o in out if o is not None]); np.savez(fm, psi=psi, phi=phi, ok=ok)
X, Yo, tt = X[:, ok], Yo[:, ok], t[ok]; print('usable images', int(ok.sum()), 'of', len(ok), {f: int(sum(1 for r, o in zip(rows, ok) if o and r['filt'] == f)) for f in ('zg', 'zr', 'zi')}, flush=True)
def zs(dx=0., dy=0.):
    a = arc.pick(psi, (X + dx + H).astype('f8'), (Yo + dy + H).astype('f8')).sum(1); b = arc.pick(phi, (X + dx + H).astype('f8'), (Yo + dy + H).astype('f8')).sum(1); return np.where(b > 0, a / np.sqrt(np.maximum(b, 1e-9)), 0), a, b
z, a, b = zs(); i = int(z.argmax()); lim = Z.ZP0 - 2.5 * math.log10(5 / math.sqrt(max(b[0], 1e-9))); mid = len(tt) // 2
# direction of the line at mid-window, to keep controls off it
v = np.array([X[1:, mid].std(), 0]); c = np.cov(X[1:, mid], Yo[1:, mid]); w_, vec = np.linalg.eigh(c); ln = vec[:, 1]; nr = np.array([-ln[1], ln[0]]); ctl = []
while len(ctl) < 200:
    r_, th = rng.uniform(15, 60), rng.uniform(0, 2 * math.pi); o = np.array([r_ * math.cos(th), r_ * math.sin(th)])
    if abs(o @ nr) < 12: continue
    ctl.append(float(zs(o[0], o[1])[0].max()))
ctl = np.array(ctl); p = float(((ctl >= z[i]).sum() + 1) / 201); mag = Z.ZP0 - 2.5 * math.log10(max(a[i] / b[i], 1e-9))
res = dict(tag=tag, window=[m0, m1], listed=len(rows), usable=int(ok.sum()), orbits=int(keep.sum()), sn_best=float(z[i]), sn_nominal=float(z[0]), best_offset_mid=[float(X[i, mid]), float(Yo[i, mid])], rmag_best=float(mag), depth5_nominal=float(lim), ctl_median=float(np.median(ctl)), ctl_max=float(ctl.max()), p=p, z_sorted_top=[float(v) for v in np.sort(z)[-5:]])
print(json.dumps(res), flush=True); json.dump(res, open(W + f'test_{tag}.json', 'w'), indent=1); np.savez(W + f'z_{tag}.npz', z=z, x=X[:, mid], y=Yo[:, mid], ctl=ctl)
