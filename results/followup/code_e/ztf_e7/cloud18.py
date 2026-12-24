"""Control clouds (S18 1-3 or S6 1-2): JPL track of a known object, blurred by the errors of a z 9 to 10 peak, then treated as a peak."""
from e7 import *; from types import SimpleNamespace
T = dict(s18c1=('603108', 22.2, (18, 1, 3)), s18c2=('523750', 21.4, (18, 1, 3)), qc1=('2010 XT58', 21.9, (6, 1, 2)))
for nm in sys.argv[1:]:
    des, H, fd = T[nm]; F, J = stub(fd=fd); A = known.horizons(des, False, F.t[0] - .5, F.t[-1] + .5); ra, de = np.interp(F.t, A[0], A[1]), np.interp(F.t, A[0], A[2]); XY = F.w.all_world2pix(np.c_[ra, de], 0); rng = np.random.default_rng(int(des) if des.isdigit() else 201058); dt = F.t - F.tref
    Q = XY + rng.normal(0, 3.3 / 21, 2) + rng.normal(0, .42 / 21, 2) * dt[:, None]; x, y = Q[len(Q) // 2]; h = dict(fd=fd, sig=10., x=float(x), y=float(y), z=9.6, tx=int(x) // 256 * 256, ty=int(y) // 256 * 256, delta=40., va=0., vb=0.); print(nm, des, 'pixel', x.round(1), y.round(1))
    orbit.hit_path = lambda *a: Q; orbit.zscore = lambda F_, P, norm: np.sqrt(np.maximum(h['z']**2 - (((P - Q) / (10 / 21))**2).sum((-1, -2)), 0)); orbit.tile_norm = lambda *a: (0., 1., 1.); S = orbit.posterior(F, h, n=1000, steps=3000); S['V'] = H
    o = Path(W + 'run/' + nm); o.mkdir(exist_ok=True); pickle.dump((h, S), open(o / 'orbit.pkl', 'wb')); C = f.Cloud(S, 4000, -60, 60); mj = C.T0 - 2400000.5; print(S['summary']['r'], S['summary']['i'], [round(v, 4) for v in C.middle(mj)])
