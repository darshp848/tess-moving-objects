import sys; from e7 import *; from astropy.time import Time; import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
nm, out = sys.argv[1:3]; o = Path(W + 'run/' + nm); D = [r for r in json.load(open(o / 'dig.json')) if r.get('hits')]; fig, ax = plt.subplots(2, len(D), figsize=(2.6 * len(D), 5.6)); from scipy.ndimage import map_coordinates; res = []
for c, r in enumerate(D):
    H = r['hits'][0]; g = np.arange(-8, 8.01, .262); X, Y = np.meshgrid(g, g); ra, de = r['pred']; R = ra + X / 3600 / np.cos(np.radians(de)); E = de + Y / 3600
    near = [q for q in f.legacy_at(ra, de) if q[1][4:10] != r['image'][4:10]]; near.sort(key=lambda q: q[1])
    def show(A, ccd, t):
        a, w = f.ccd_image(ccd, 'ls-dr10', o / 'ccd'); x, y = w.all_world2pix(R, E, 0); m = map_coordinates(np.nan_to_num(np.array(a, float)), [y, x], order=1, cval=np.nan); s = 1.48 * np.nanmedian(np.abs(m - np.nanmedian(m))); A.imshow((m - np.nanmedian(m))[:, ::-1] / s, origin='lower', extent=(8, -8, -8, 8), cmap='gray', vmin=-3, vmax=8); A.plot(0, 0, marker='o', ms=22, mfc='none', mec='red', lw=.6); A.set_title(t, fontsize=8); return w
    w = show(ax[0, c], r['ccd'], r['image'] + '\nS/N %.1f' % H['sn'])
    ok = 0
    for q in near:
        try: show(ax[1, c], q[0], q[1] + '\nsame place, other night'); ok = 1; break
        except Exception: continue
    res.append(dict(image=r['image'], ccd=r['ccd'], start_utc=Time(r['mjd'], format='mjd').iso, ra=round(H['ra'], 5), dec=round(H['dec'], 5), sn=H['sn'], off_E=H['E'], off_N=H['N'], other_images=H['other_images'], other_max=H['other_nights_max'], shifted=r['shifted_places_passing'], nhits=len(r['hits'])))
fig.tight_layout(); fig.savefig(out, dpi=60); [print(x) for x in res]
