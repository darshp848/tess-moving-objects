"""Rule 3/4 stand-in: Pan-STARRS DR2 stack at a sky place. Forced Gaussian flux at the place over the scatter at empty places, the depth, and stack sources near. usage: ps1stack.py ra dec bands [mag]"""
import sys, os, io, json, numpy as np; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import prep
from astropy.io import fits; from astropy.wcs import WCS; import sep
W = os.environ['W']
ra, de, bands = float(sys.argv[1]), float(sys.argv[2]), sys.argv[3]; mag = float(sys.argv[4]) if len(sys.argv) > 4 else None; R = []
# fitscut answered "FITS file not found" on 25 December 2026, so the whole stack files were fetched before: $W/ps1full_<band>.fits
for bnd in bands:
    d = [x for x in fits.open(W+f'ps1full_{bnd}.fits') if x.data is not None][0]; H = d.header; xc, yc = map(float, WCS(H).all_world2pix(ra, de, 0)); a0, a1 = max(0, int(yc)-480), max(0, int(xc)-480); D = d.data[a0:a0+960, a1:a1+960].astype(float); q = dict(filename=H.get('EXTNAME') or f'stk.{bnd}', filter=bnd)
    bs, b0 = H.get('BSOFTEN'), H.get('BOFFSET')      # stacks are stored in asinh units
    if bs is not None: D = b0+bs*2*np.sinh(D*0.4*np.log(10))
    m = ~np.isfinite(D); D[m] = 0; D = np.ascontiguousarray(D); bk = sep.Background(D, mask=m, bw=64, bh=64); s = D-bk.back(); s[m] = 0; ob = sep.extract(s, 1.5, err=bk.globalrms, mask=m, minarea=5)
    x0, y0 = xc-a1, yc-a0; sg = 1.2/2.355/.25; yy, xx = np.mgrid[-8:9, -8:9]
    def fg(x, y):
        a, b = int(round(x)), int(round(y)); c = s[b-8:b+9, a-8:a+9]; g = np.exp(-((xx+a-x)**2+(yy+b-y)**2)/2/sg**2)/(2*np.pi*sg**2); return (g*c).sum()/(g*g).sum()
    rng = np.random.default_rng(3); T = np.c_[ob['x'], ob['y']]; E = []
    for _ in range(20000):
        p = rng.uniform(30, min(D.shape)-30, 2)
        if np.hypot(*(T-p).T).min() > 12: E.append(fg(*p))
        if len(E) >= 300: break
    E = np.array(E); sd = 1.4826*np.median(abs(E-np.median(E))); zp = 25+2.5*np.log10(float(H['EXPTIME']))
    v = max((fg(x0+a, y0+b)/sd, np.hypot(a, b)*.25) for a in range(-4, 5) for b in range(-4, 5) if np.hypot(a, b) <= 4)
    r = dict(file=q['filename'].split('/')[-1], band=q['filter'], n_blank=len(E), sn_max_1arcsec=float(v[0]), at=float(v[1]), mag5=float(zp-2.5*np.log10(5*sd)), near=[(round(float(np.hypot(a-x0, b-y0)*.25), 2), round(float(zp-2.5*np.log10(max(z, 1e-9))), 2)) for a, b, z in zip(ob['x'], ob['y'], ob['flux']) if np.hypot(a-x0, b-y0) < 24])
    if mag: r['same_mag_sn'] = float(10**(-.4*(mag-zp))/sd)
    R.append(r); print(r, flush=True)
json.dump(R, open(os.environ['W']+f'out/ps1stack_{ra:.3f}.json', 'w'), indent=1)
