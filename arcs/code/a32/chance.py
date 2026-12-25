"""Rule (c): sources in the same chip, 20 arcsec or more from the object, S/N 5 or more, star-like, within 1 magnitude of the object, with nothing at the place on the other nights.
Gives the number, the area searched and the expected number in the search region. usage: chance.py image err_long err_short other-night ..."""
import sys, os, json, pickle, numpy as np; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import m1; sys.modules['__main__'].PSF = m1.PSF; W = m1.W; k, el, es = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]); N = sys.argv[4:]
f = pickle.load(open(W+f'out/{k}.pkl', 'rb')); O = json.load(open(W+f'out/{k}.json')); sc, fw = f['scale'], f['fwhm']; l = f['lim']; rad = max(1.5*fw, 4)
F = {n: pickle.load(open(W+f'out/{n}.pkl', 'rb')) for n in N}
import sep; dd = np.ascontiguousarray(f['data'].astype(np.float32)); g = f['psf']
from scipy.ndimage import gaussian_filter
s = fw/2.355; sm = gaussian_filter(dd, s); sig = 1.4826*np.median(abs(sm-np.median(sm))); ob = sep.extract(np.ascontiguousarray(sm), 3.5*sig, mask=f['mask'], minarea=3, filter_kernel=None)
def fr(n, ra, dec):
    F_ = F[n]; t = F_['t']; X, Y = m1.tan(ra, dec, F_['r0'], F_['d0']); x, y = [v[0] for v in m1.invert(t, X, Y, *np.median(F_['st'][:, :2], 0))]; L = F_['lim']; r = max(1.5*F_['fwhm'], 4)
    if min(x-L[0], L[1]-x, y-L[2], L[3]-y) < 8: return None
    g = np.arange(-1, 1.01, .33)/F_['scale']; v = [m1.forced(F_, F_['psf'], x+a, y+b, r) for a in g for b in g if np.hypot(a, b)*F_['scale'] <= 1.]
    if 'sdg' not in F_: F_['sdg'] = m1.scatter(np.array([m1.forced(F_, F_['psf'], a, b, r) for a, b in m1.blanks(F_, *[(L[i]+L[i+1])/2 for i in (0, 2)], 200, rmax=600)]))[0]
    return float(np.nanmax(v)/F_['sdg']) if np.isfinite(v).any() else None
np_ = 0; nstar = 0; nall = 0; hits = []; sd = O['sky_sd']; yy, xx = np.mgrid[:dd.shape[0]:4, :dd.shape[1]:4]
okA = (np.hypot(xx-O['x'], yy-O['y'])*sc > 20) & (xx > l[0]+rad) & (xx < l[1]-rad) & (yy > l[2]+rad) & (yy < l[3]-rad) & ~f['mask'][::4, ::4]
# area is only counted where all other-night frames cover the place
cov = np.ones(okA.shape, bool)
for n in N:
    t = f['t']; F_ = F[n]; X, Y = m1.apply(t, xx.ravel()[::25], yy.ravel()[::25]); A, D = m1.untan(X, Y, f['r0'], f['d0']); X, Y = m1.tan(A, D, F_['r0'], F_['d0']); x, y = m1.invert(F_['t'], X, Y, *np.median(F_['st'][:, :2], 0)); L = F_['lim']; c = (x > L[0]+8) & (x < L[1]-8) & (y > L[2]+8) & (y < L[3]-8); F_['cov'] = float(c.mean())
frac = min([F[n]['cov'] for n in N] or [1]); area = okA.sum()*16*sc**2*frac
for a, b in zip(ob['x'], ob['y']):
    if np.hypot(a-O['x'], b-O['y'])*sc < 20 or not (l[0]+rad < a < l[1]-rad and l[2]+rad < b < l[3]-rad): continue
    q = m1.fitstar(f, g, a, b, rad)
    if q is None or q['flux']/sd < 5: continue
    nall += 1
    if abs(2.5*np.log10(q['flux']/O['flux'])) > 1: continue
    w = m1.fitstar(f, g, a, b, rad, width=True)
    if w is None or not .7 <= w['w'] <= 1.4: continue
    nstar += 1; X, Y = m1.apply(f['t'], q['x'], q['y']); A, D = m1.untan(X, Y, f['r0'], f['d0']); v = [fr(n, float(A[0]), float(D[0])) for n in N]
    if any(z is None for z in v): continue
    xx1, yy1, DD, V, M = m1.stamp(f, q['x'], q['y'], int(4*fw)); mod = q['flux']*g(xx1-q['x'], yy1-q['y'])+q['bg']; cr = float((((DD-mod)/np.sqrt(np.median(f['rms'])**2+np.clip(mod, 0, None)/f['gain']))[np.hypot(xx1-q['x'], yy1-q['y']) < fw]).max())
    if max(v) < 3.5: hits.append(dict(x=q['x'], y=q['y'], ra=float(A[0]), dec=float(D[0]), sn=q['flux']/sd, w=w['w'], other=v, cr=cr, masked=int(M[np.hypot(xx1-q['x'], yy1-q['y']) < 4].sum())))
h2 = [h for h in hits if h['cr'] < 5 and not h['masked']]
a, b = max(1.5, 6*el), max(1.5, 6*es); reg = np.pi*a*b if es*6 >= 1.5 else np.pi*1.5**2+4*max(0, a-1.5)*min(6*es, 1.5)*np.pi/4
r = dict(image=k, nights=N, n_sources=nall, n_starlike=nstar, vanished=len(h2), hits=hits, area_arcsec2=float(area), region_arcsec2=float(reg), expected=len(h2)/area*reg, upper=(len(h2)+1)/area*reg)
json.dump(r, open(W+f'out/chance_{k}.json', 'w'), indent=1, default=float); print({a: (round(b, 6) if isinstance(b, float) else b) for a, b in r.items() if a != 'hits'}); [print('  ', {a: np.round(b, 6) for a, b in h.items()}) for h in hits]
