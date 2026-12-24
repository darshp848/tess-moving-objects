"""One picture: the nights stacked along the predicted track, 24" boxes, north up, east left."""
import sys, os, json, pickle, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import night; from astropy.io import fits; from astropy.wcs import WCS; from scipy.ndimage import gaussian_filter, map_coordinates
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
P = '/tmp/claude-0/s/710951617327/scratchpad/p3/'; N = json.load(open(P + 'nights.json')); S = json.load(open(P + 'sdss_pos.json')); H = 12.; fig, ax = plt.subplots(2, 4, figsize=(11, 6.6), layout='constrained'); ax = ax.ravel()
def show(a, im, ext, title, circ=(0, 0), grey=False):
    v = im[np.isfinite(im)]; m = np.median(v); s = 1.4826 * np.median(abs(v - m)); a.imshow(im, origin='lower', extent=ext, cmap='gray_r', vmin=m - 2 * s, vmax=m + 7 * s, interpolation='nearest'); a.set_xlim(H, -H); a.set_ylim(-H, H); a.add_patch(plt.Circle(circ, 1.9, fill=0, color='#0072B2' if not grey else '#D55E00', lw=1.3)); a.set_title(title, fontsize=8.5); a.set_xticks([-10, 0, 10]); a.set_yticks([-10, 0, 10]); a.tick_params(labelsize=7)
im = 0; ra, de, C, dm = night.place(S['jd'], '645'); q = np.arange(-H, H + .01, .25); NN, EE = np.meshgrid(q, q, indexing='ij'); R, D = night.tan(ra, de, EE, NN)
for b in 'gri': h = fits.open(P + f'sd/{b}.fits')[0]; x, y = WCS(h.header).celestial.all_world2pix(R, D, 0); d = np.squeeze(h.data).astype(float); im = im + map_coordinates(d, [y, x], order=1) / (1.4826 * np.median(abs(d - np.median(d))))
show(ax[0], gaussian_filter(im, 1.5), [-H, H, -H, H], '2004-12-15 SDSS g+r+i, 3 x 54 s\nS/N %.1f (catalogue)' % np.hypot.reduce(S['sn_det']))
for a, o in zip(ax[1:6], N):
    st, _ = pickle.load(open(P + 'st_ps1_%s.pkl' % o['night'][:10], 'rb')); k = abs(st['ax']) <= H + 1; g = gaussian_filter(st['raw'], .5 * o['fwhm'] / st['g'] / 2.355)[np.ix_(k, k)]; e = st['ax'][k]; show(a, g, [e[0], e[-1], e[0], e[-1]], '%s PS1 %s, %d images\nS/N %.1f' % (o['night'][:10], '+'.join(o['filt']), o['n_used'], o['sn']))
for a, f, t in ((ax[6], 'wfi', '2016-04-07 ESO WFI Rc, 3 x 30 s'), (ax[7], 'lco', '2020-06-12 LCO 1 m i, 31 x 100 s')):
    st, o = pickle.load(open(P + f'st_{f}.pkl', 'rb')); k = abs(st['ax']) <= H + 1; g = gaussian_filter(st['raw'], .5 * o['fwhm'] / st['g'] / 2.355)[np.ix_(k, k)]; e = st['ax'][k]; show(a, g, [e[0], e[-1], e[0], e[-1]], t + '\nS/N %.1f, below the limit of 5' % o.get('sn', o.get('at_centre', 0)), grey=True)
fig.supxlabel('East offset (arcsec)', fontsize=8); fig.supylabel('North offset (arcsec)', fontsize=8); fig.suptitle('Peak 3 outside DECam and CFHT. Circle: predicted place from the 11 DECam positions (blue: night passes, orange: below the limit)', fontsize=9); plt.savefig(os.path.dirname(os.path.abspath(__file__)) + '/peak3_nights.png', dpi=95)
