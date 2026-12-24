"""LCO 1 m, Siding Spring, 2020-06-12: 31 images of 100 s in i. Fringes: frame from other fields, then the mean image of the night (camera axes) averaged along the fringes over 47" with sources masked."""
import glob, sys, numpy as np, json, pickle, night, fringe
from astropy.io import fits; from astropy.wcs import WCS; from astropy.time import Time
from scipy.ndimage import gaussian_filter, binary_dilation, uniform_filter1d, shift, uniform_filter
P = '/tmp/claude-0/s/710951617327/scratchpad/p3/'; X0, Y0, Y1 = 2700, 1000, 2800
def shear(a, t, order=1):
    """Moves row y by t*(y - middle) pixels in x."""
    ny, nx = a.shape; x = np.arange(nx); return np.array([np.interp(x + t * (j - ny / 2), x, a[j]) for j in range(ny)])
def stripes(M, src, L=121):
    best = None
    for t in np.arange(-.16, .161, .01):
        m = shear(np.where(src, 0, M), t); g = shear((~src).astype(float), t); s = uniform_filter1d(m, L, axis=0) / np.maximum(uniform_filter1d(g, L, axis=0), .15); v = np.var(s[200:-200, 100:-20])
        if best is None or v > best[0]: best = (v, t, s)
    v, t, s = best; print('stripe tilt %.2f, rms %.2f counts' % (t, v ** .5)); return gaussian_filter(shear(s, -t), (0, 1.))
def load(extra=True, tpl='fringe.npy'):
    I = []; T = np.load(P + tpl).astype(float); amps = []; Q = []
    for fn in sorted(glob.glob(P + 'lco/*.fz')):
        H = fits.open(fn); h = H['SCI'].header; a = H['SCI'].data[Y0:Y1, X0:].astype(float); b = H['BPM'].data[Y0:Y1, X0:] > 0; w = WCS(h); w.wcs.crpix -= [X0, Y0]; b |= ~np.isfinite(a) | (a > 60000); b[:, -6:] = True; d, src, sd = fringe.flat(a, b); k = (d * T)[~src].sum() / (T * T)[~src].sum(); d = np.where(b, 0, d - k * T); amps.append(k); Q.append(d.astype(np.float32)); I.append(dict(a=d, bad=b, w=w, jd=Time(h['DATE-OBS']).jd + h['EXPTIME'] / 172800, site='Q63', filt='i', name=fn.split('/')[-1][:-8], fwhm=h['L1FWHM'] / .389)); H.close()
    print('fringe amplitude (counts rms):', np.round(amps, 1))
    if extra:
        M = np.mean(Q, 0); bad = np.mean([i['bad'] for i in I], 0) > .5; bg = uniform_filter(np.where(bad, 0, np.clip(M, -15, 15)), 101); sm = gaussian_filter(M - bg, 1.5); sd = 1.4826 * np.median(abs(sm)); src = binary_dilation(sm > 3.5 * sd, iterations=4) | bad; B = stripes(M, src)
        for i in I: i['a'] = i['a'] - B
        np.save(P + 'lco_mean.npy', (M - B).astype(np.float32))
    return I
if __name__ == '__main__':
    # the template is chosen by the scatter of the filtered stack at blank places (noise_scale, 1 = photon noise), never by the value at the predicted place
    best = None
    for t in ('fringe_2.npy', 'fringe_8.npy', 'fringe_16.npy', 'fringe_32.npy', 'fringe_64.npy', 'fringe_128.npy'):
        I = load(tpl=t); o, st, keep = night.run('2020-06-12 LCO', I, .3895, verbose=0, half=60); V = (st['Z'] - o['noise_zero']) / o['noise_scale']; n = st['n']; r = np.hypot(st['E'], st['N']); print('TEMPLATE', t, 'noise scale %.2f expected S/N %.2f value at place %.2f, highest within 0.75" %.2f' % (o['noise_scale'], o['expected'], V[n, n], V[r < .75].max()), o.get('sn'), flush=True); o.update(template=t, at_centre=float(V[n, n]), max075=float(V[r < .75].max()))
        if best is None or o['noise_scale'] < best[0]['noise_scale']: best = (o, st)
    o, st = best; json.dump(o, open(P + 'r_lco.json', 'w'), default=float); pickle.dump((st, o), open(P + 'st_lco.pkl', 'wb'))
