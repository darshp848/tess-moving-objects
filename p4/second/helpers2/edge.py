"""Regions whose centre is within 30 px of the chip edge: run once from a point further in, with a wider radius that covers the whole region, and keep sources within the region.
R07 of the first list is run again too: its first edge run used 10 arcsec from the shifted point and so missed part of the region."""
import sys, os, json, numpy as np, measure2_wide as M
B = os.path.dirname(os.path.abspath(__file__)); M.S = B; M.RAD = 24.0; out = {}
for f, i, c in (('/list.json', 'R48', (50, 4040)), ('/../list.json', 'R07', (45, 2761))):
    e = [e for e in json.load(open(B + f)) if e['id'] == i][0]; w = M.WCS(M.fits.open(B + '/img/%s.image.fits' % e['name'])[1].header); ra, dec = w.all_pix2world(*c, 0)
    r = M.run(dict(e, ra=float(ra), dec=float(dec), keep_map=True)); 
    for s in r['sources']: s['dist_from_place_arcsec'] = round(float(np.hypot((s['ra'] - e['ra']) * np.cos(np.radians(e['dec'])), s['dec'] - e['dec']) * 3600), 2)
    q = M.run(dict(e, ra=float(ra), dec=float(dec), keep_map=True, probe_only=True)); m = q.pop('_map'); px, py = q['place_pixel_xy_0based']; x0, y0 = int(round(px)), int(round(py)); X0, Y0 = max(0, x0 - 100), max(0, y0 - 100)
    yy, xx = np.mgrid[Y0:Y0 + m['sn'].shape[0], X0:X0 + m['sn'].shape[1]]; tx, ty = w.all_world2pix(e['ra'], e['dec'], 0); ins = np.hypot(xx - tx, yy - ty) * .263 <= 10; pk = (m['sn'] == M.maximum_filter(m['sn'], 5)) & ins & ~m['bad']
    r['region_fraction_on_chip'] = round(float(ins.sum() * .263 ** 2 / (np.pi * 100)), 2); r['bad_fraction'] = round(float(m['bad'][ins].mean()), 2); r['highest_true_peak_sn'] = round(float(m['sn'][pk].max()), 2)
    r['sources'] = [s for s in r['sources'] if s['dist_from_place_arcsec'] <= 10.5]; out[i] = r
    print(i, r['region_fraction_on_chip'], r['bad_fraction'], 'top peak', r['highest_true_peak_sn'], 'limit', r['limit_3p5_mag'], 'fwhm', r['star_fwhm_arcsec'], r['gaia_n'], r['sources'])
json.dump(out, open(B + '/edge.json', 'w'), indent=1)
