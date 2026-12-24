"""Deep Pan-STARRS stacks under the warp cut-outs of peak 4 (same tile, same pixels). python getstk.py DIR"""
import sys, json, os, io, time, requests, numpy as np; from astropy.io import fits; from concurrent.futures import ThreadPoolExecutor
src = open('stackfixed.py').read(); a = src.index('class Far'); b = src.index('def one(p)'); exec(src[a:b])
d = sys.argv[1]; L = json.load(open(d + '/list.json')); G = {}
for e in L:
    f = d + '/' + e['name'].replace('.fits', '.cut.fits')
    if not os.path.exists(f): continue
    h = fits.getheader(f); c = e['name'].split('.'); G.setdefault((c[3], c[4], c[6]), []).append((h['CRPIX1'], h['CRPIX2'], h['NAXIS1'], h['NAXIS2'], e['ra'], e['dec']))
print(len(G), 'tiles and filters', flush=True); from astropy.wcs import WCS
def one(k):
    out = f'{d}/stk_{k[0]}.{k[1]}.{k[2]}.fits'
    if os.path.exists(out): return k, 'have'
    try:
        u = f'https://ps1images.stsci.edu/rings.v3.skycell/{k[0]}/{k[1]}/rings.v3.skycell.{k[0]}.{k[1]}.stk.{k[2]}.unconv.fits'; H = next(q for q in fits.open(Far(u), lazy_load_hdus=True) if q.header.get('NAXIS') == 2 and hasattr(q, 'section')); h = H.header; w = WCS(h); X = [w.all_world2pix(v[4], v[5], 0) for v in G[k]]; x0, x1 = int(min(x[0] for x in X)) - 640, int(max(x[0] for x in X)) + 641; y0, y1 = int(min(x[1] for x in X)) - 640, int(max(x[1] for x in X)) + 641; x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, h['NAXIS1']), min(y1, h['NAXIS2'])
        a = np.array(H.section[y0:y1, x0:x1], float)
        if 'BSOFTEN' in h: x = a * .4 * np.log(10); a = h['BOFFSET'] + h['BSOFTEN'] * (np.exp(x) - np.exp(-x))
        q = fits.PrimaryHDU(a.astype(np.float32)); q.header['X0'], q.header['Y0'], q.header['CRPIX1'], q.header['CRPIX2'], q.header['EXPT'] = x0, y0, h['CRPIX1'], h['CRPIX2'], h.get('EXPTIME', 0); q.writeto(out, overwrite=True); return k, a.shape
    except Exception as e: return k, repr(e)[:150]
with ThreadPoolExecutor(4) as ex:
    for r in ex.map(one, sorted(G)): print(r, flush=True)
