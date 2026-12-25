"""Rule (c) for 8 March 2015, where no second calibrated night exists: star-like sources of S/N 5 or more within 1 magnitude of the object, 20 arcsec or more away, that the Pan-STARRS r and i stacks do not show (S/N below 3.5 in both within 1 arcsec).
Sources fainter than the stack depth count as vanished, so the number is an upper limit. usage: chance15.py image [other image of the same night]: with the second one, sources must be seen in both"""
import sys, os, json, pickle, numpy as np; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import m1, sep; sys.modules['__main__'].PSF = m1.PSF; W = m1.W; from astropy.io import fits; from astropy.wcs import WCS; from scipy.ndimage import gaussian_filter
ks = sys.argv[1:]; ST = {}
for b in 'ri':
    d = [x for x in fits.open(W+f'ps1full_{b}.fits') if x.data is not None][0]; H = d.header; D = d.data.astype(np.float32); D = (H['BOFFSET']+H['BSOFTEN']*2*np.sinh(D*0.4*np.log(10))).astype(np.float32) if 'BSOFTEN' in H else D
    m = ~np.isfinite(D); D[m] = 0; D = np.ascontiguousarray(D); bk = sep.Background(D, mask=m, bw=64, bh=64); s = D-bk.back(); s[m] = 0; g = gaussian_filter(s, 2.04); ST[b] = (WCS(H), g, m, 1.4826*np.median(abs(g[~m][::50]-np.median(g[~m][::50]))))
def st(b, ra, de):
    w, g, m, sd = ST[b]; x, y = map(float, w.all_world2pix(ra, de, 0)); X, Y = int(round(x)), int(round(y))
    if not (10 < X < g.shape[1]-10 and 10 < Y < g.shape[0]-10) or m[Y, X]: return None
    yy, xx = np.mgrid[-4:5, -4:5]; return float(g[Y-4:Y+5, X-4:X+5][np.hypot(xx, yy) <= 4].max()/sd)
def run(k):
    f = pickle.load(open(W+f'out/{k}.pkl', 'rb')); O = json.load(open(W+f'out/{k}.json')); sc, fw, l, rad = f['scale'], f['fwhm'], f['lim'], max(1.5*f['fwhm'], 4); dd = np.ascontiguousarray(f['data'].astype(np.float32)); sm = np.ascontiguousarray(gaussian_filter(dd, fw/2.355)); sig = 1.4826*np.median(abs(sm-np.median(sm))); ob = sep.extract(sm, 3.5*sig, mask=f['mask'], minarea=3, filter_kernel=None); n = 0; H = []
    yy, xx = np.mgrid[20:dd.shape[0]-20:40, 20:dd.shape[1]-20:40]; X, Y = m1.apply(f['t'], xx.ravel(), yy.ravel()); A, D = m1.untan(X, Y, f['r0'], f['d0']); cov = np.mean([st('r', a, d) is not None and st('i', a, d) is not None for a, d in zip(A, D)]); area = cov*(~f['mask']).sum()*sc**2-np.pi*400
    for a, b in zip(ob['x'], ob['y']):
        if np.hypot(a-O['x'], b-O['y'])*sc < 20 or not (l[0]+rad < a < l[1]-rad and l[2]+rad < b < l[3]-rad): continue
        q = m1.fitstar(f, f['psf'], a, b, rad)
        if q is None or q['flux']/O['sky_sd'] < 5 or abs(2.5*np.log10(q['flux']/O['flux'])) > 1: continue
        w = m1.fitstar(f, f['psf'], a, b, rad, width=True)
        if w is None or not .7 <= w['w'] <= 1.4: continue
        X, Y = m1.apply(f['t'], q['x'], q['y']); A, D = m1.untan(X, Y, f['r0'], f['d0']); v = [st(c, float(A[0]), float(D[0])) for c in 'ri']
        if None in v: continue
        n += 1
        if max(v) < 3.5: H.append((float(A[0]), float(D[0]), q['flux']/O['sky_sd'], w['w'], *v))
    return n, np.array(H).reshape(-1, 6), float(area), O
R = [run(k) for k in ks]; reg = np.pi*1.5**2; out = {}
for k, (n, H, a, O) in zip(ks, R):
    out[k] = dict(starlike=n, vanished=len(H), area_arcsec2=a, region_arcsec2=reg, expected=len(H)/a*reg, vanished_as_bright=int((H[:, 2] > .7*O['sn']).sum())); print(k, out[k])
if len(R) == 2:
    A, B = R[0][1], R[1][1]; n = sum(min(np.hypot((B[:, 0]-h[0])*np.cos(np.radians(h[1])), B[:, 1]-h[1]))*3600 < .5 for h in A) if len(B) else 0
    out['both'] = dict(vanished=int(n), expected=float(n/min(R[0][2], R[1][2])*reg)); print(out['both'])
json.dump(out, open(W+'out/chance_2015.json', 'w'), indent=1, default=float)
