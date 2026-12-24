"""Session G: own measurement of p1 (S13 1-3 slow 868.5, 1928.2) in the DECam images that worker E named.
p1_measure.py : for each approximate place (from NSC DR2 or from E's written offsets) find the exposure in the Legacy viewer list,
fit a Gaussian (code_e/measure.py), and print position, S/N, width, and S/N at the same place in other-night images."""
import sys, json, numpy as np
sys.path.insert(0, '../code_e'); sys.path.insert(0, '/root/work/fu13/b/tools/b')
import pix, archives as A
from measure import measure
pix.D = '/root/work/g_p1/img/'
# date tag, approx RA, Dec (source of the approximate place)
T = [('190606', 293.81640, -38.59406, 'NSC DR2'), ('190808', 292.08580, -38.90415, 'NSC DR2'),
     ('191005', 291.30349, -38.66007, 'E: prediction + offset'), ('180713', 290.02243, -38.82770, 'E: prediction + offset'),
     ('221009', 299.40255, -38.40751, 'E: prediction + offset')]
out = []
for tag, ra, de, src in T:
    L = pix.lst(ra, de); me = sorted(i for i in L if i[4:10] == tag); print(tag, src, 'exposures listed here:', len(L), 'this date:', me, flush=True)
    for i in me:
        y, c, b = L[i]
        try: z = measure(y, c, ra, de)
        except Exception as e: print('   ', i, 'error', str(e)[:100]); continue
        hd = z.pop('zp'); r = dict(image=i, band=b, layer=y, ccd=c, src=src, **z, hdr={k: (v if isinstance(v, (int, float)) else str(v)) for k, v in hd.items()}); out.append(r)
        print('   ', i, b, 'RA %.6f Dec %.6f err %.2f" S/N %.1f fwhm %.2f (stars %.2f) off %.2f %.2f' % (z['ra'], z['dec'], z['err_arcsec'], z['sn'], z['fwhm'], z['star_fwhm'], *z['off']), {k: hd[k] for k in ('MJD-OBS', 'EXPTIME') if k in hd}, flush=True)
    json.dump(out, open('/root/work/g_p1/measure.json', 'w'), indent=1)
