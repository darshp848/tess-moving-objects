# comet C/2012 F3 in ZTF images inside the sector: sum centred on the JPL place, to see whether the comet itself is off JPL by the 20 arcsec that TESS shows
import warnings; warnings.filterwarnings('ignore')
import sys, numpy as np, json; sys.path.insert(0, '.'); import archives as A; from scipy.ndimage import map_coordinates, gaussian_filter, maximum_filter
el = A.jpl_elements('DES=C/2012 F3', 58396.) if 0 else None
import requests
def els(m):
    q = dict(format='json', COMMAND="'DES=C/2012 F3;CAP'", EPHEM_TYPE="'ELEMENTS'", CENTER="'@10'", TLIST=f"'{m + 2400000.5}'", TLIST_TYPE="'JD'", REF_PLANE="'ECLIPTIC'", REF_SYSTEM="'ICRF'", OUT_UNITS="'AU-D'", CSV_FORMAT="'YES'")
    s = A.get('https://ssd.jpl.nasa.gov/api/horizons.api', q).json()['result']; f = [x.strip() for x in s.split('$$SOE')[1].split('$$EOE')[0].strip().split(',')]; print(f[:12]); return f
# places from JPL; image names from the list made for the peak (field 450 covers both), CCD and quadrant searched by SSOIS with the position and time only
R = [x for x in json.load(open('../exp.json')) if x['archive'] == 'ztf' and 58381.5 < x['mjd'] < 58398 and '_zr_' in x['image']]; print(len(R))
base = sorted({(x['image'][:25], x['mjd'], x['filt']) for x in R}); out = []
W = {}
for b, m, f in base:
    j = A.jpl_radec('DES=C/2012 F3;CAP', [m + 15 / 86400], 'I41')[0]
    t = A.get('https://irsa.ipac.caltech.edu/ibe/search/ztf/products/sci', dict(POS=f'{j[0]:.5f},{j[1]:.5f}', WHERE=f'obsjd>{m + 2400000.5 - .001:.5f} AND obsjd<{m + 2400000.5 + .001:.5f}', ct='csv'), timeout=60).text.strip().split('\n')
    if len(t) < 2: print(b, 'none'); continue
    h = t[0].split(',')
    for l in t[1:]:
        d = dict(zip(h, l.split(','))); im = 'ztf_%s_%06d_%s_c%02d_o_q%s_sciimg' % (d['filefracday'], int(d['field']), d['filtercode'], int(d['ccdid']), d['qid'])
        try: a, w, zp = A.cut_ztf(dict(image=im, ra=j[0], dec=j[1]), 130)
        except Exception as e: print(im, str(e)[:80]); continue
        g = np.arange(-50, 51.); E, N = np.meshgrid(g, g); x, y = w.world_to_pixel_values(j[0] + E / 3600 / np.cos(np.radians(j[1])), j[1] + N / 3600); q = map_coordinates(np.nan_to_num(a - np.nanmedian(a)), [y, x], order=1) * 10 ** (-.4 * (zp - 25)); out.append(q); print(im, d.get('seeing'), d.get('maglimit'))
O = np.array(out); med = np.median(O, 0); G = gaussian_filter(med, 1.5); sd = 1.48 * np.median(abs(G - np.median(G))); q = (G - np.median(G)) / sd; pk = (q == maximum_filter(q, 7)) & (q > 4); print(len(O), 'images; peaks in the median (E, N, S/N):', [(int(E[y, x]), int(N[y, x]), round(q[y, x], 1)) for y, x in zip(*np.where(pk))]); np.save('../comet_med.npy', med)
