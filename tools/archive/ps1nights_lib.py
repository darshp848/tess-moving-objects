"""Setup and loading of Pan-STARRS warps for the one-night stacks."""
import json, numpy as np, night, os
from astropy.io import fits; from astropy.wcs import WCS
MAGS = dict(s17=dict(g=22.87, r=21.94, i=21.55, z=21.35), p4=dict(g=22.95, r=22.35, i=22.1, z=21.95)); RD = dict(s17=23.5 * 22.55, p4=35.34 * 34.5)
def setup(nm, orbit): night.setup(orbit, MAGS[nm], RD[nm], box=9. if nm == "p4" else 4.)
def load(d, n):
    I = []; E = json.load(open(d + '/list.json'))
    for e in E:
        if e['night'] != n: continue
        f = d + '/' + e['name'].replace('.fits', '.cut.fits')
        if not os.path.exists(f) or not os.path.exists(f.replace('.cut.', '.mask.cut.')): print('missing', f); continue
        a, h = fits.getdata(f, header=True); m = fits.getdata(f.replace('.cut.', '.mask.cut.')); a = a.astype(float); bad = ~np.isfinite(a) | ((m & 0x3F7F) > 0) & ~((m & 0x3F7F) == 0x40); jd = h['MJD-OBS'] + 2400000.5 + h['EXPTIME'] / 172800; r, q, C, _ = night.place(jd, 'F51'); x, y = map(int, WCS(h).all_world2pix(r, q, 0))
        if not (60 < x < a.shape[1] - 60 and 60 < y < a.shape[0] - 60): print(e['name'], 'place off the cut'); continue
        if bad[y - 8:y + 9, x - 8:x + 9].mean() > .5: print(e['name'], 'masked at the place'); continue
        I.append(dict(a=np.where(bad, np.nanmedian(a), a), bad=bad, w=WCS(h), jd=jd, site='F51', filt=e['filt'], name=e['name'].replace('rings.v3.skycell.', '').replace('.fits', ''), fwhm=h.get('CHIP.SEEING', 5.) if np.isfinite(h.get('CHIP.SEEING', 5.)) else 5., gmin=16.))
    return I
