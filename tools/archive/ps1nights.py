"""One-night stacks of Pan-STARRS warps for one object. python ps1nights.py s17|p4 DIR OUT.json [night ...]"""
import sys, json, glob, pickle, numpy as np, night, os, ls1
from astropy.io import fits; from astropy.wcs import WCS
nm, d, out = sys.argv[1:4]; sel = [int(x) for x in sys.argv[4:]]; R0 = '../../results/archive/'
# magnitudes at the reference distances: S17 from DECam 2018 (r 21.94, z 21.4) and SDSS (g 22.87, i 21.55); peak 4 r 22.35 (session R), usual colours
if nm == 's17': night.setup(R0 + 's17_orbit5.json', dict(g=22.87, r=21.94, i=21.55, z=21.35), 23.5 * 22.55)
else: night.setup(R0 + 'peak4_orbit.json', dict(g=22.95, r=22.35, i=22.1, z=21.95), 35.34 * 34.5, box=9.)
def load(n):
    I = []
    for e in E:
        if e['night'] != n: continue
        f = d + '/' + e['name'].replace('.fits', '.cut.fits')
        if not os.path.exists(f) or not os.path.exists(f.replace('.cut.', '.mask.cut.')): print('missing', f); continue
        a, h = fits.getdata(f, header=True); m = fits.getdata(f.replace('.cut.', '.mask.cut.')); a = a.astype(float); bad = ~np.isfinite(a) | ((m & 0x3F7F) > 0) & ~((m & 0x3F7F) == 0x40); jd = h['MJD-OBS'] + 2400000.5 + h['EXPTIME'] / 172800; r, q, C, _ = night.place(jd, 'F51'); x, y = map(int, WCS(h).all_world2pix(r, q, 0))
        if not (60 < x < a.shape[1] - 60 and 60 < y < a.shape[0] - 60): print(e['name'], 'place off the cut'); continue
        if bad[y - 8:y + 9, x - 8:x + 9].mean() > .5: print(e['name'], 'masked at the place'); continue
        I.append(dict(a=np.where(bad, np.nanmedian(a), a), bad=bad, w=WCS(h), jd=jd, site='F51', filt=e['filt'], name=e['name'].replace('rings.v3.skycell.', '').replace('.fits', ''), fwhm=h.get('CHIP.SEEING', 5.) if np.isfinite(h.get('CHIP.SEEING', 5.)) else 5., gmin=16.))
    return I
E = json.load(open(d + '/list.json')); R = []
for n in (sel or sorted({e['night'] for e in E})):
    I = load(n)
    if not I: R.append(dict(night=n, n_used=0, result='no usable image')); continue
    try: o, st, k = night.run(str(n), I, .25); o['images'] = [i['name'] for i in k]; pickle.dump((st['Z'], st['den'], st['ax'], o), open(f'{ls1.SP}/st_{nm}_{n}.pkl', 'wb'))
    except Exception as x: o = dict(night=n, result='error ' + repr(x)[:200]); print(o)
    R.append(o); json.dump(R, open(out, 'w'), default=float)
json.dump(R, open(out, 'w'), default=float)
