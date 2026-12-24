"""Pictures of the single nights. python figures.py s17|p4 OUT.png"""
import sys, json, io, os, pickle, numpy as np, night, ls1, places, requests, time; from astropy.io import fits; from astropy.wcs import WCS; from scipy.ndimage import gaussian_filter, map_coordinates
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
nm, out = sys.argv[1:3]; S = ls1.SP + '/'; R0 = '../../results/archive/'; P = {p['image']: p for p in json.load(open(R0 + nm + '_positions.json'))}; H = 12.
night.setup(R0 + ('s17_orbit8.json' if nm == 's17' else 'peak4_orbit3.json'), dict(g=1, r=1, i=1, z=1), 500.); q = np.arange(-H, H + .01, .25); NN, EE = np.meshgrid(q, q, indexing='ij'); X = [-H, H, -H, H]
def sdss(p):
    im = 0
    for b in 'gri':
        f = S + f"sdss_{p['run']}_{b}.fits"
        if not os.path.exists(f):
            for k in range(5):
                try: t = requests.get('https://www.legacysurvey.org/viewer/fits-cutout', params=dict(ra=p['ra'], dec=p['dec'], layer='sdss', pixscale=.396, size=120, bands=b), timeout=60)
                except requests.RequestException: time.sleep(2); continue
                if t.ok: open(f, 'wb').write(t.content); break
        h = fits.open(f)[0]; d = np.squeeze(h.data).astype(float); R, D = night.tan(p['ra'], p['dec'], EE, NN); x, y = WCS(h.header).celestial.all_world2pix(R, D, 0); im = im + map_coordinates(d, [y, x], order=1) / (1.4826 * np.median(abs(d - np.median(d))) + 1e-9)
    return gaussian_filter(im, 1.5)
def decam(p):
    ra, de = night.place(p['jd_mid'], 'W84')[:2]; R, D = night.tan(ra, de, EE, NN)
    if p['key'].startswith('c4d'): import nochip; k = nochip.load(p['key']); a, h = nochip.F[k][:2]
    else: a, h = ls1.ccd(p['key'], 'ls-dr10')
    x, y = WCS(h).all_world2pix(R, D, 0); i0, j0 = max(int(x.min()) - 9, 0), max(int(y.min()) - 9, 0); c = a[j0:int(y.max()) + 9, i0:int(x.max()) + 9]; c = np.where(np.isfinite(c), c, np.nanmedian(c)); return gaussian_filter(map_coordinates(c.astype(float), [y - j0, x - i0], order=1, cval=float(np.median(c))), 1.4)
def ps1(p):
    Z, raw, ax, o = pickle.load(open(S + 'st_%s_%s.pkl' % (nm, p['image'].split('-')[2]), 'rb')); ax = np.asarray(ax); Z, raw = np.asarray(Z), np.asarray(raw); a = Z; m = map_coordinates(np.nan_to_num(a), [(NN - ax[0]) / (ax[1] - ax[0]), (EE - ax[0]) / (ax[1] - ax[0])], order=1); return m
def ztf(p):
    import ztf1night as Z, glob; A = B = 0
    N = next(r for r in json.load(open(R0 + nm + '_ztf_nights.json')) if r['night'] == int(p['image'].split('-')[2]))
    for i in N['images']:
        for f in sorted(glob.glob(Z.D + '/' + i + '_*.npz'))[:1]: z = np.load(f); s1 = z['psi'] / np.sqrt(np.maximum(z['phi'], 1e-12)); k = 1.4826 * np.median(abs(s1[z['phi'] > 0])); A = A + z['psi'] / k ** 2; B = B + z['phi'] / k ** 2
    m = A / np.sqrt(np.maximum(B, 1e-12)); return map_coordinates(m, [(NN + Z.H) / Z.G, (EE + Z.H) / Z.G], order=1)
L = [k for k in P if P[k].get('use', True)]
if nm == 's17': z = sorted((k for k in L if k.startswith('ztf')), key=lambda k: -P[k]['snr'])[:2]; L = [k for k in L if not k.startswith('ztf') or k in z]
n = len(L); nc = 5 if nm == 's17' else 4; nr = -(-n // nc); fig, ax = plt.subplots(nr, nc, figsize=(2.35 * nc, 2.6 * nr + .5), layout='constrained'); ax = np.ravel(ax)
for a, k in zip(ax, L):
    p = P[k]; f = sdss if k.startswith('sdss') else decam if k.startswith('c4d') else ps1 if k.startswith('ps1') else ztf
    try: im = f(p)
    except Exception as e: a.set_title(k + '\n' + str(e)[:40], fontsize=7); print(k, type(e).__name__, e); continue
    v = im[np.isfinite(im)]; m = np.median(v); s = 1.4826 * np.median(abs(v - m)); a.imshow(im, origin='lower', extent=X, cmap='gray_r', vmin=m - 2 * s, vmax=m + 7 * s, interpolation='nearest'); a.set_xlim(H, -H); a.set_ylim(-H, H); a.add_patch(plt.Circle((0, 0), 2.2, fill=0, color='#0072B2', lw=1.2)); a.set_xticks([-10, 0, 10]); a.set_yticks([-10, 0, 10]); a.tick_params(labelsize=7)
    cam = 'SDSS g+r+i' if k.startswith('sdss') else 'DECam ' + p['filt'] if k.startswith('c4d') else ('Pan-STARRS ' if k.startswith('ps1') else 'ZTF ') + '+'.join(k.split('-')[-1]); from astropy.time import Time; a.set_title('%s %s\nS/N %.1f' % (Time(p['jd_mid'], format='jd').iso[:10], cam, p['snr']) if 'run8142' not in k else 'Same place on 2009-10-17, SDSS g+r+i\n(empty, 24 days before the detection)', fontsize=8 if 'run8142' not in k else 6.8)
for a in ax[n:]: a.axis('off')
fig.supxlabel('East offset (arcsec)', fontsize=8); fig.supylabel('North offset (arcsec)', fontsize=8); fig.suptitle('%s, single nights. Circle: place from the orbit. Smoothed with the star shape; Pan-STARRS and ZTF panels are S/N maps' % ('Sector 17 object' if nm == 's17' else 'Peak 4'), fontsize=9); plt.savefig(out, dpi=100); print('ok', n)
