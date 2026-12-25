"""The same measurement with the mask of the survey switched off within 12 px of the object: only to say what the image shows, never an accepted position."""
import sys, os, json, numpy as np; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import m1; L0 = m1.load
def load(fid):
    from astropy.io import fits; b = m1.W+'img/'+m1.BOK[fid]; q = fits.open(b+'_dq.fits'); iv = fits.open(b+'_iv.fits'); from astropy.wcs import WCS
    v = m1.VIEW[fid]; x, y = map(float, WCS(fits.getheader(b+'_image.fits', 1)).all_world2pix(v['ra'], v['dec'], 0)); s = np.s_[int(y)-12:int(y)+13, int(x)-12:int(x)+13]
    print(fid, 'codes', np.unique(q[1].data[s], return_counts=True), 'iv<=0', (iv[1].data[s] <= 0).sum()); old = m1.BOK[fid]; n = old+'nm'
    q[1].data[s] = 0; w = iv[1].data; w[s] = np.where(w[s] <= 0, np.median(w[w > 0]), w[s]); q.writeto(m1.W+f'img/{n}_dq.fits', overwrite=True); iv.writeto(m1.W+f'img/{n}_iv.fits', overwrite=True)
    if not os.path.exists(m1.W+f'img/{n}_image.fits'): os.symlink(b+'_image.fits', m1.W+f'img/{n}_image.fits')
    m1.BOK[fid] = n
    try: return L0(fid)
    finally: m1.BOK[fid] = old
m1.load = load
for k in sys.argv[1:]: f, o = m1.measure(k); json.dump(o, open(m1.W+f'out/{k}_nomask.json', 'w'), indent=1, default=float); print(k, {a: (round(float(o[a]), 3) if isinstance(o.get(a), float) else o.get(a)) for a in ('sn', 'width', 'plant_w', 'off_e', 'off_n', 'rms', 'second', 'cr_max', 'mag', 'edge_px', 'flux')})
