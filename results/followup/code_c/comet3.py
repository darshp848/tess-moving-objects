# same with ZTF difference images, one by one
import warnings; warnings.filterwarnings('ignore')
import sys, io, numpy as np; sys.path.insert(0, '.'); import archives as A; from astropy.io import fits; from astropy.wcs import WCS; from scipy.ndimage import map_coordinates, gaussian_filter, maximum_filter
S = []
for im, m in (('ztf_20180922381667_000449_zr_c02_o_q4', 58383.381667), ('ztf_20180922383519_000449_zr_c02_o_q4', 58383.383519), ('ztf_20180924294722_000449_zr_c02_o_q4', 58385.294722), ('ztf_20181006401979_000399_zr_c16_o_q1', 58397.401979)):
    j = A.jpl_radec('DES=C/2012 F3;CAP', [m + 15 / 86400], 'I41')[0]; d = im[4:21]
    try: h = next(q for q in fits.open(io.BytesIO(A.get('https://irsa.ipac.caltech.edu/ibe/data/ztf/products/sci/%s/%s/%s/%s_scimrefdiffimg.fits.fz' % (d[:4], d[4:8], d[8:14], im), dict(center=f'{j[0]:.6f},{j[1]:.6f}', size='150arcsec', gzip='false'), timeout=60).content)) if q.data is not None and q.data.ndim == 2)
    except Exception as e: print(im, str(e)[:100]); continue
    g = np.arange(-50, 51.); E, N = np.meshgrid(g, g); x, y = WCS(h.header).world_to_pixel_values(j[0] + E / 3600 / np.cos(np.radians(j[1])), j[1] + N / 3600); a = np.nan_to_num(h.data.astype(float)); q = map_coordinates(a - np.median(a), [y, x], order=1); G = gaussian_filter(q, 1.4); G = G / (1.48 * np.median(abs(G - np.median(G)))); S.append(G)
    pk = (G == maximum_filter(G, 7)) & (G > 4); print(im, 'E N S/N', [(int(E[b]), int(N[b]), round(float(G[b]), 1)) for b in zip(*np.where(pk))])
G = np.sum(S, 0) / np.sqrt(len(S)); pk = (G == maximum_filter(G, 7)) & (G > 4); print('sum', [(int(E[b]), int(N[b]), round(float(G[b]), 1)) for b in zip(*np.where(pk))])
