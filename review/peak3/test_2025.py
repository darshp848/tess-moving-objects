"""Test of the 1 June 2025 DECam image (exposure 1392531, r) with the reviewer's own code and rule (rule_2025.txt).
The image could not be fetched over the network from this machine (see README); the copy used is the single-chip
file the lead committed on origin/lead (results/followup/peak3_2025/..._ext18.fits.fz), extracted with git show.
It has no data-quality mask, so only non-finite pixels are treated as bad."""
import sys, os, json, numpy as np
from astropy.io import fits
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'
sys.path.insert(0, HERE)
import fetch, measure, orbit, empty_check
F = '/home/user/work-r/peak3/dl2025/ext18.fits.fz'; DQ = '/home/user/work-r/peak3/dl2025/dq_zero.fits'
h = fits.open(F); fits.PrimaryHDU(np.zeros(h[1].data.shape, np.int16)).writeto(DQ, overwrite=True)
fetch.IMAGES.append(('c4d_250601_032153', 'r', 1392531, h[1].header['DETPOS'], 'local'))
fetch.ccd_file = lambda expnum, ccd, layer='x': F
measure.dq_file = lambda expnum, ccd, layer: DQ
# use my own orbit for the prediction inside measure (search centre); the rule place is from pred2025.json
my = json.load(open(HERE + 'my_orbit.json')); orbit.X0 = np.array(my['state'])
_p = orbit.predict; measure.orbit.predict = lambda t, **k: _p(t, x0=np.array(my['state']))
o = measure.main(len(fetch.IMAGES) - 1)
L = measure.run(len(fetch.IMAGES) - 1)
pred = json.load(open('/home/user/work-r/peak3/out/pred2025.json')); P = np.array(pred['cov_arcsec2'])
from astropy.time import Time
dt = (Time(o['mid_utc'], scale='utc') - Time(pred['utc'], scale='utc')).sec
c = np.cos(np.radians(pred['dec'])); pra = pred['ra'] + (-0.00053 * dt) / 3600 / c; pde = pred['dec'] + (-0.00020 * dt) / 3600
res = dict(image='c4d_250601_032153', expnum=1392531, ccd=o['ccd'], mid_utc=o['mid_utc'], dt_vs_rule_time_s=dt, my_pred=[pra, pde], pred_sigma=[float(np.sqrt(P[0, 0])), float(np.sqrt(P[1, 1]))],
           psf_fwhm_arcsec=o['psf_fwhm_arcsec'], n_gaia_on_ccd=o['n_gaia_matched'], peaks=o['peaks_in_5arcsec'], found=o.get('found'))
if o.get('found'):
    f = o['fit']; inj = o['injection']; T = o['ties']; b = T['B6']; J = np.array(o['pix_to_sky'])
    ex, ey = max(f['ex'], inj['sx']), max(f['ey'], inj['sy']); cen = np.sqrt(np.diag(J @ np.diag([ex ** 2, ey ** 2]) @ J.T))
    alt = ['Ball_quad', 'A4', 'Aall_quad']
    sy = [float(np.sqrt(np.mean([((T[k]['ra'] - b['ra']) * c * 3600) ** 2 for k in alt]))), float(np.sqrt(np.mean([((T[k]['dec'] - b['dec']) * 3600) ** 2 for k in alt])))]
    tie = [float(np.hypot(b['tie_err'], sy[0])), float(np.hypot(b['tie_err'], sy[1]))]
    era, ede = float(np.hypot(cen[0], tie[0])), float(np.hypot(cen[1], tie[1]))
    d = np.array([(b['ra'] - pra) * c * 3600, (b['dec'] - pde) * 3600]); comb = np.array([np.hypot(era, np.sqrt(P[0, 0])), np.hypot(ede, np.sqrt(P[1, 1]))])
    Cm = P + np.diag([era ** 2, ede ** 2])
    res.update(ra=b['ra'], dec=b['dec'], err=[era, ede], err_centroid=cen.tolist(), err_tie=tie, sn=o['sn'], n_tie=b['n'], tie_rms=[b['rms_xi'], b['rms_eta']],
               offset_from_my_pred_arcsec=d.tolist(), offset_sigma=(d / comb).tolist(), offset_total_arcsec=float(np.hypot(*d)), chi2_2d=float(d @ np.linalg.solve(Cm, d)),
               mag=o['phot'].get('mag'), mag_err=o['phot'].get('mag_err'), mag_tied_to=o['phot'].get('tied_to', o['phot'].get('error')),
               edge_dist_px=o['edge_dist_px'], pixel_xy=[f['x'], f['y']], injection=inj, peak_dist_from_pred_arcsec=o['peaks_in_5arcsec'][0]['dist_arcsec'],
               offset_from_lead_note_pred_arcsec=[(b['ra'] - 204.161369) * c * 3600, (b['dec'] - 20.273472) * 3600],
               offset_from_lead_final_pred_arcsec=[(b['ra'] - 204.16134) * c * 3600, (b['dec'] - 20.27345) * 3600],
               alt_ties={k: [(T[k]['ra'] - b['ra']) * c * 3600, (T[k]['dec'] - b['dec']) * 3600] for k in T})
    # other nights at the measured place
    rows = []
    for layer in ('ls-dr11', 'ls-dr10'):
        try: rows += [r + (layer,) for r in empty_check.listing(b['ra'], b['dec'], layer)]
        except Exception as e: print('listing failed', layer, e)
    seen = set(); cand = []
    for r in sorted(rows, key=lambda r: (-(r[2] in 'riz'), -float(r[3]))):
        if r[0] in seen: continue
        seen.add(r[0]); cand.append(r)
    _orig = fetch.ccd_file
    import gzip
    def real(expnum, ccd, layer):
        fn = fetch.D + f'decam-{expnum}-{ccd}.fits'
        if not os.path.exists(fn):
            bb = fetch.get(f'https://www.legacysurvey.org/viewer/image-data/{layer}/decam-{expnum}-{ccd}').content
            open(fn, 'wb').write(gzip.decompress(bb) if bb[:2] == b'\x1f\x8b' else bb)
        return fn
    fetch.ccd_file = real
    res['other_nights'] = [empty_check.forced(r[0], r[1], r[5], b['ra'], b['dec']) for r in cand[:4]]; res['n_other_listed'] = len(seen)
json.dump(res, open(HERE + 'result_2025.json', 'w'), indent=1, default=float)
np.savez_compressed('/home/user/work-r/peak3/out/L2025.npz', sub=L['sub'][max(0, int(o['pred_xy'][1]) - 40):int(o['pred_xy'][1]) + 41, max(0, int(o['pred_xy'][0]) - 40):int(o['pred_xy'][0]) + 41])
print(json.dumps({k: v for k, v in res.items() if k not in ('injection',)}, indent=1, default=float))
