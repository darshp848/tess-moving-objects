"""Picture: ZTF images added along the final orbit for each set, and the DECam cutouts at the predicted places."""
import sys; sys.argv = ['fig', 'run']
from zt import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from fit import load_set
h, S = pickle.load(open(D0 / 'orbitF.pkl', 'rb')); fig, ax = plt.subplots(2, 4, figsize=(12, 6.3)); g = np.arange(-20, 21); xx, yy = np.meshgrid(g, g); SJ = pickle.load(open(D0 / 'orbitJ.pkl', 'rb'))[1]
for a, (n, d0, d1, lab) in zip(ax[0], (('2018J', -769.1, -703.1, 'ZTF Dec 2018'), ('2020', -48, 48, 'ZTF Dec 2020'), ('1920', -480, -300, 'ZTF 2019-20'))):
    try: rows, psi, phi = load_set(n, d0, d1, S)
    except Exception as e: print(n, e); a.axis('off'); continue
    E, N = tracks(S, S['best'], rows); P = np.zeros(xx.shape); Q = P.copy()
    for i in range(len(rows)): X, Y = np.rint(E[i, 0]).astype(int) + xx + HALF, np.rint(N[i, 0]).astype(int) + yy + HALF; P += psi[i, Y, X]; Q += phi[i, Y, X]
    Z_ = P / np.sqrt(np.maximum(Q, 1e-9)); print(lab, len(rows), 'S/N within 1"', Z_[19:22, 19:22].max().round(1), 'highest beyond 5"', Z_[np.hypot(xx, yy) > 5].max().round(1)); a.imshow(Z_, origin='lower', extent=(-20.5, 20.5) * 2, vmin=-3, vmax=7, cmap='gray_r'); a.set_title(f'{lab}: {len(rows)} images', fontsize=9)
ax[0, 3].axis('off')
for a, (c, r, d, lab) in zip(ax[1], (('decam-789669-N27', 74.091773, -3.547201, 'DECam z 1 Nov 2018 06:10'), ('decam-789724-S9', None, None, 'DECam z 1 Nov 2018 08:47'), ('decam-895378-N12', 77.205609, -.394423, 'DECam z 15 Sep 2019'), ('decam-901934-N25', 77.029156, -.696341, 'DECam r 9 Oct 2019'))):
    if r is None: C = f.Cloud(dict(S, chain=S['best'], chain_z=np.zeros(1)), 1, -800, 10, h=4.); q = known.unit2sky(C.at(58423.36629, 'decam')); r, d = float(q[0][0]), float(q[1][0])
    im, w = f.ccd_image(c, 'ls-dr10', D0 / 'dec'); from scipy.ndimage import gaussian_filter as G; u_ = np.arange(-10, 10.1, .26); EE, NN = np.meshgrid(u_, u_); X, Y = w.all_world2pix(r + EE / 3600 / np.cos(np.radians(d)), d + NN / 3600, 0); x0, y0 = int(X.min()) - 40, int(Y.min()) - 40; x0, y0 = max(x0, 0), max(y0, 0); s = np.array(im[y0:int(Y.max()) + 40, x0:int(X.max()) + 40], float); s = np.where(np.isfinite(s), s, np.nanmedian(s)); s = G(s, 1.2); Z_ = map_coordinates(s - np.median(s), [Y - y0, X - x0], order=1, cval=0); sd = 1.48 * np.median(np.abs(s - np.median(s))); a.imshow(Z_ / sd, origin='lower', extent=(-10, 10) * 2, vmin=-3, vmax=12, cmap='gray_r'); a.plot([-6, -2.5], [0, 0], 'r', lw=1); a.plot([0, 0], [-6, -2.5], 'r', lw=1); a.set_title(lab, fontsize=9)
for a in ax.flat: a.set_xlabel('arcsec east', fontsize=8); a.set_ylabel('arcsec north', fontsize=8); a.tick_params(labelsize=7)
fig.suptitle('S32 1-2 (815, 1533) with S5 1-2 (759, 697): images at the places of the final orbit', fontsize=10); fig.tight_layout(); fig.savefig('../../s32_1_2_815_1533_ground.png', dpi=80)
