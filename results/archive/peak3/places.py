"""Peak 3: predicted places for every image outside DECam and CFHT that could hold it (no pixel is read). Lists come from the archive queries of 2026-12-24 (scratch files in P)."""
import sys, json, glob, numpy as np
sys.path.insert(0, '/home/user/tess-moving-objects/tools/archive'); P = '/tmp/claude-0/s/710951617327/scratchpad/p3/'
import eph, fit
from astropy.time import Time; from astropy.io import fits
for l in open(P + 'ObsCodes.html'):
    if l[:3] in ('Q63', '809', '645', 'F51', 'T09'): eph.SITES[l[:3]] = (float(l[4:13]), float(l[13:21]), float(l[21:30]))
o = json.load(open(eph.ROOT + '/results/archive/peak3_orbit.json')); S = fit.draw(np.array(o['state']), np.array(o['cov']), 400); F = eph.integrate(S, o['epoch'], 2453000, 2461000)
MAG = dict(u=25.3, g=23.2, r=22.3, i=21.8, z=21.4)      # measured (peak3_final), at Delta 41.4, r 42.05 au
def place(jd, site):
    a, d, D, r = eph.sky(F, [jd], site, True); r0, d0, c = eph.cov(a[:, 0], d[:, 0]); return a[0, 0], d[0, 0], c, 5 * np.log10(D[0, 0] * r[0, 0] / 42.05 / 41.4)
E = []
def add(night, tel, img, jm, ex, b, site, s5, note):
    a, d, c, dm = place(jm, site); E.append(dict(night=night, camera=tel, image=img, utc_mid=Time(jm, format='jd').isot[:19], jd_mid=jm, exptime=ex, filter=b, site=site, ra=a, dec=d, sE=float(c[0, 0] ** .5), sN=float(c[1, 1] ** .5), rho=float(c[0, 1] / (c[0, 0] * c[1, 1]) ** .5), sn_expected=float(5 * 10 ** (.4 * (s5 - MAG[b] - dm))), note=note))
for q in json.load(open(P + 'sdss_fields.json')):
    for b, s5 in dict(g=23.1, r=22.7, i=22.2, z=20.7).items(): add('2004-12-15', 'SDSS', f"run {q['run']} camcol {q['camcol']} field {q['field']} {b}", q['mjd_' + b] + 2400000.5, 54, b, '645', s5, 'frames: data.sdss.org resets the connection; catalogue open at SkyServer; viewer cutouts')
D5 = dict(g=22.0, r=21.8, i=21.5, z=20.9)
for d in sorted(json.load(open(P + 'ps1_hits.json')), key=lambda d: float(d['mjd'])):
    if d['filter'] == 'y': continue
    m = float(d['mjd']); ex = dict(g=43, r=40, i=45, z=30)[d['filter']]; jm = m + 2400000.5 + ex / 172800; add(Time(m, format='mjd').iso[:10], 'PS1', d['shortname'], jm, ex, d['filter'], 'F51', D5[d['filter']], 'warp, open at ps1images.stsci.edu')
for fn in ('2016-04-07T04:10:27.348', '2016-04-07T04:12:12.589', '2016-04-07T04:13:57.261'):
    h = fits.getheader(P + 'wfi/' + fn + '.fits', 0); add('2016-04-07', 'WFI 2.2m', 'WFI.' + fn, h['MJD-OBS'] + 2400000.5 + h['EXPTIME'] / 172800, h['EXPTIME'], 'r', '809', 21.8, {'10': 'chip 5', '12': 'at the edge between chips 1 and 2', '13': 'chip 2'}[fn[14:16]] + ', Rc filter, open at dataportal.eso.org')
for q in json.load(open(P + 'hsc_places.json')):
    if q['r_deg'] > .8: continue
    add(q['date'], 'HSC', q['exp'] + ('%02d' % q['suffix'] if q['suffix'] is not None else 'xx') + f" CCD {q['det']}", Time(q['mid']).jd, q['exptime'], 'g', 'T09', {30: 24.2, 120: 25.0, 60: 24.3}[int(q['exptime'])], f"{q['edge_px'] * .168:.0f}\" from the chip edge" + (' (OFF the chip)' if q['edge_px'] < 0 else '') + '; SMOKA, account needed')
for fn in sorted(glob.glob(P + 'lco/*.fz')):
    h = fits.getheader(fn, 1); add('2020-06-12', 'LCO 1m0-11 fa12', fn.split('/')[-1][:-8], Time(h['DATE-OBS']).jd + h['EXPTIME'] / 172800, h['EXPTIME'], 'i', 'Q63', 20.85, '17" from the east edge; open at archive.lco.global')
json.dump(E, open(eph.ROOT + '/results/archive/peak3/places.json', 'w'), indent=0)
N = {}
for e in E: N.setdefault((e['night'], e['camera']), []).append(e)
L = []
for (n, c), v in sorted(N.items()):
    L.append(f"{n} {c:16s} {len(v):2d} images {''.join(sorted({e['filter'] for e in v})):4s} night S/N expected {np.sqrt(sum(e['sn_expected'] ** 2 for e in v)):.1f}")
open(eph.ROOT + '/results/archive/peak3/nights.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
