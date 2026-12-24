"""Picture and record: DECam nights, ZTF stacks on one orbit, orbit and image list.   python fig.py ORBIT.pkl OUTPREFIX"""
import sys, json, pickle
sys.path.insert(0, '/home/user/tess-moving-objects/results/followup/code_d')
A_ = sys.argv[1:]; sys.argv = ['x']
from decdiff import *
from steps import Set_
from search import orbit
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
_, S = pickle.load(open(D0 / A_[0], 'rb')); S0 = pickle.load(open(D0 / 'orbit.pkl', 'rb'))[1]; best = S['best'] if isinstance(S['best'], np.ndarray) else S['best']['p']
sets = [('near', 'days -44 to 44 (after the blind test)'), ('season', 'days -111 to 95, predicted first'), ('season2', 'days 261 to 462, predicted first'), ('season3', 'days 560 to 900, predicted first')]; sets = [s for s in sets if (D0 / f'cut_{s[0]}.npz').exists()]
fig, ax = plt.subplots(2, 4, figsize=(14, 7.2)); P = json.load(open(D0 / 'ground_decam.json'))
for q in (0, 1):
    d, bad, w, *_ = load(q); d = flat(d, bad)
    for k, (o, nm) in enumerate(((q, 'object'), (1 - q, 'same place as the other night'))):
        x, y = map(float, w.all_world2pix(P[o][2], P[o][3], 0)); X, Y = int(round(x)), int(round(y)); a = ax[0, 2 * q + k]; a.imshow(d[Y - 38:Y + 39, X - 38:X + 39], origin='lower', cmap='gray_r', vmin=-60, vmax=350, extent=[-10, 10, -10, 10]); a.plot([-6, -3], [0, 0], 'r-'); a.plot([0, 0], [-6, -3], 'r-'); a.set_title(f'DECam {["11", "12"][q]} Jan 2019: {nm}', fontsize=9)
tot = []
for a, (n, t) in zip(ax[1], sets):
    s = Set_([n]); E, N = s.tracks(S0, best); g = np.arange(-20, 21); im = np.array([[s.sn(E, N, (i, j))[0] for i in g] for j in g]); a.imshow(im, origin='lower', cmap='gray_r', vmin=-3, vmax=10, extent=[-20.5, 20.5, -20.5, 20.5]); a.set_title(f'ZTF {t}\n{len(s.k)} images, S/N {im[20, 20]:.1f}, highest beyond 5" {im[np.hypot(*np.meshgrid(g, g)) > 5].max():.1f}', fontsize=9); u, v = s.sums(E, N); fl = np.array([k.split('_')[3] for k in s.k]); tot += list(zip(s.k, s.t.tolist(), fl.tolist(), u[:, 0].tolist(), v[:, 0].tolist(), [n] * len(s.k))); print(n, len(s.k), 'S/N', round(float(im[20, 20]), 2))
for a in ax.flat: a.tick_params(labelsize=7)
plt.tight_layout(); plt.savefig(A_[1] + '.png', dpi=80); fl = np.array([x[2] for x in tot]); U, V = np.array([x[3] for x in tot]), np.array([x[4] for x in tot]); mags = {k: dict(images=int((fl == k).sum()), mag=round(float(25 + dict(zg=.5, zr=0, zi=-.2)[k] - 2.5 * np.log10(max(U[fl == k].sum() / V[fl == k].sum(), 1e-6))), 2), sn=round(float(U[fl == k].sum() / V[fl == k].sum()**.5), 1)) for k in sorted(set(fl))}; print('all', len(tot), round(float(U.sum() / V.sum()**.5), 2), mags, 'positive', (U[V > 0] > 0).mean().round(2))
C = f.Cloud(S, 500, -10, 2960); m0 = C.T0 - 2400000.5; pred = {}
for d in ('2019-12-24', '2026-12-25', '2027-01-15', '2027-02-15'):
    from astropy.time import Time
    ra, de, L, W = C.middle(Time(d).mjd); pred[d] = [round(ra, 5), round(de, 5), f'region {L * 60:.1f} x {W * 60:.1f} arcsec']
print(pred); json.dump(dict(note='heliocentric ecliptic J2000 elements, percentiles 2.5 16 50 84 97.5', orbit=S['info'], ground_positions_mjd_utc_mid=json.load(open(D0 / 'ground_itf.json')), ztf_mags=mags, ztf_total_sn=float(U.sum() / V.sum()**.5), predicted_geocentric=pred, ztf_images=[(x[0], round(x[1], 5), x[5]) for x in tot]), open(A_[1] + '.json', 'w'), default=float)
