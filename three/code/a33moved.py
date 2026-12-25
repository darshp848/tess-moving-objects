"""A33, 20 February 2017, chip S6 of the first exposure: every star-like source of the chip, tested against the Pan-STARRS stack (1.0 arcsec) and DECam z images of other nights; how many moved regions hold one? And the joint orbit with the candidate."""
import os, sys, json, io, csv, requests, numpy as np, warnings; warnings.filterwarnings('ignore')
import dec16, dlraw, tie, imgs, ours, path, core; from astropy.time import Time; from scipy.ndimage import maximum_filter; from scipy.spatial import cKDTree
S = os.environ['S']; O = json.load(open(sys.argv[1])); J = json.load(open('../positions.json')); H, _ = path.H0('A33', O['A33'], J); G = tie.gaia(80.9, 9.04, .35); ref = 'c4d_170220_025053_ori'; d, b, w, h = dec16.read(ref, 43); mid = Time(h['DATE-OBS']).mjd + float(h['EXPTIME']) / 172800; C = tie.make(ref, d, b, w, 150., mid, 25., .2626, 1., 1, 60, G, 3); c = dec16.hot(d, b, C.sig); C = tie.make(ref, d, b | c, w, 150., mid, 25., .2626, 1., 1, 60, G, 3); C.zp = dec16.zero_g(C, -.05)[0]; ny, nx = C.a.shape; a0, d0 = C.sky(nx / 2, ny / 2); q = path.geom(O['A33'], [mid + 2400000.5], 'W84')[0]; m0 = H + q['dm']
def stack(ra, de, r):
    f = f'{S}/gaia/stack_{ra:.3f}_{de:.3f}_{r}.csv'
    if not os.path.exists(f):
        t = requests.get('https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/stack.csv', params={'ra': ra, 'dec': de, 'radius': r, 'pagesize': 50001, 'columns': '[raStack,decStack,gPSFMag,rPSFMag,iPSFMag]'}, headers=tie.UA, timeout=100).text; open(f, 'w').write(t)
    return np.array([[float(x['raStack']), float(x['decStack'])] for x in csv.DictReader(open(f)) if float(x['raStack']) > -900])
P = np.concatenate([stack(round(a0 + k * .13, 3), round(d0, 3), .1) for k in (-1, 0, 1)]); print('stack rows', len(P)); cd = np.cos(np.radians(d0)); tr = cKDTree(np.c_[P[:, 0] * cd, P[:, 1]] * 3600)
Z = np.nan_to_num(C.sn, nan=-9); p = np.argwhere((Z == maximum_filter(Z, 5)) & (Z >= 5)); R = []
for y, x in p:
    if not (12 < x < nx - 12 and 12 < y < ny - 12): continue
    m = tie.measure(C, x, y, 'V')
    if m and np.hypot(m['x'] - x, m['y'] - y) < 2.5 and .7 <= m['width'] <= 1.4 and m['ratio'] <= 1.6 and abs(m['mag'] - m0) <= 1: R.append((m['ra'], m['dec'], m['sn'], m['mag'], tr.query([m['ra'] * cd * 3600, m['dec'] * 3600])[0], m['x'], m['y']))
R = np.array(R); F = R[R[:, 4] > 1.0]; print('star-like sources within 1 mag of %.2f: %d; not in the stack within 1.0": %d; %.2f per region of %.0f sq arcsec' % (m0, len(R), len(F), len(F) * np.pi * 61.3 * 2.6 / (nx * ny * C.px**2), np.pi * 61.3 * 2.6)); print('lim5 %.2f' % (C.zp - 2.5 * np.log10(5 * C.sd / C.flux1 / C.exp)))
pa = np.radians(q['pa']); rng = np.random.default_rng(2); hit = n = 0; hl, hw = 6 * q['long'], max(1.5, 6 * q['short'])
def inside(ra, de, r0, dd0): e, k = (ra - r0) * cd * 3600, (de - dd0) * 3600; l, t = e * np.sin(pa) + k * np.cos(pa), e * np.cos(pa) - k * np.sin(pa); return (l / hl)**2 + (t / hw)**2 <= 1
print('in the true region:', F[inside(F[:, 0], F[:, 1], q['ra'], q['dec'])].round(6).tolist())
while n < 3000:
    x, y = rng.uniform(20, nx - 20), rng.uniform(240, ny - 240); r0, dd0 = C.sky(x, y)
    if np.hypot((r0 - q['ra']) * cd, dd0 - q['dec']) * 3600 < 15 and abs((dd0 - q['dec']) * 3600) < 6: continue
    n += 1; hit += inside(F[:, 0], F[:, 1], r0, dd0).any()
print('moved regions with a passing source: %d of %d' % (hit, n))
for l in ('decam-1139956-S25', 'decam-1164478-S28', 'decam-1164484-N1'):
    try: D = imgs.Chip(l, 25.); print(l, 'S/N at the candidate', [D.at(*z[:2], 1.) for z in F[inside(F[:, 0], F[:, 1], q['ra'], q['dec'])]])
    except Exception as x: print(l, repr(x)[:60])
for z in F[inside(F[:, 0], F[:, 1], q['ra'], q['dec'])]:
    pos = J['A33']['positions'] + [dict(utc_mid=Time(mid, format='mjd').isot + 'Z', stn='W84', ra_deg=z[0], dec_deg=z[1], rms_ra=.09, rms_dec=.095)]; g = ours.ground(pos); fr, p_, c_, ok, V = ours.solve(g); o = ours.pack('A33', g, fr, p_, c_, ok, V, len(pos)); print('joint orbit chi2 %.1f of %d chance %.3f' % (o['chi2'], o['dof'], o['chance']), {k: round(v, 4) for k, v in o['el'].items()}, 'worst %.2f sigma' % o['max_sigma'], 'new residual', o['res'][-1])
    o2 = O['A33']; print('before: chi2 %.1f of %d' % (o2['chi2'], o2['dof'])); json.dump(o, open(S + '/q/a33joint.json', 'w'))
