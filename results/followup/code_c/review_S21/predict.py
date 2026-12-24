"""Step 1: predicted places from the claim's state vector only. Writes the pass rule and places BEFORE any pixel is fetched."""
import json, time, numpy as np, eph
J = json.load(open('/home/user/tess-moving-objects/results/followup/s0021_1334_1213_orbit.json'))
o = eph.Orbit(np.array(J['state']), J['epoch'])
# image, band, mid MJD UTC as listed by the viewer (to be checked against headers after download)
IM = [('ksb_180221_090025','g',58170.375893),('ksb_170302_080645','g',57814.338586),('ksb_160313_052110','r',57460.223556),
      ('ksb_160211_070222','g',57429.293921),('ksb_160216_055141','r',57434.244841),('k4m_160225_070537','z',57443.296100),
      ('ksb_160402_044319','r',57480.197144),('ksb_160402_044927','r',57480.201408)]
out = {}
L = [time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime()) + ' reviewer rule, written before any Bok or Mosaic-3 pixel was fetched by the reviewer.',
     'Orbit: state vector and epoch of s0021_1334_1213_orbit.json only, own propagator (eph.py), topocentric Kitt Peak, mid-exposure.',
     'PASS for an image: a peak with S/N >= 5 within 1.0 arcsec of the place below (Gaia DR3 frame, proper motion applied), star-like (width 0.7 to 1.4 of stars),',
     'and S/N < 3.5 at that same sky place in the images of other nights. No peak >= 5 within 1 arcsec = FAIL if the image is deep enough (5 sigma limit >= 0.3 mag fainter than the object), else NO TEST.',
     'Untested by the claim (true tests): ksb_160211_070222, ksb_160216_055141, k4m_160225_070537, ksb_160402_044927 (and 044319). The first three are re-measurements.',
     'Caveat known before: the state was fitted with the three Bok places, so the first three are not independent of the orbit; the four others are.']
for n, b, m in IM:
    ra, de, r = eph.place(o, m); ra2, de2, _ = eph.place(o, m + 1/24.)
    rate = np.hypot((ra2-ra)*np.cos(np.radians(de)), de2-de)*3600
    out[n] = dict(band=b, mjd=m, ra=ra, dec=de, dist=r, rate_arcsec_h=rate)
    L.append(f' {n} {b} MJD {m:.6f}  RA {ra:.6f} Dec {de:+.6f}  dist {r:.3f} au  motion {rate:.2f} arcsec/h')
open('/home/user/work/fu_review2/pred.json','w').write(json.dumps(out, indent=1))
open('/home/user/tess-moving-objects/results/followup/code_c/review_S21/review_rule.txt','w').write('\n'.join(L)+'\n'); print('\n'.join(L))
