"""Full measurement (same code as the six images) of the two 2022-09-10 z images at the places my orbit predicts. Not blind; see rules.txt addendum."""
import json, numpy as np
from astropy.time import Time
import common
from common import fetch, measure
import fit_orbit as fo
fetch.IMAGES = [('p3sep', 'c4d_220910_041234', 'z', 1132570, 'S8', 'ls-dr11', 300.061648, -40.168213), ('p3sep', 'c4d_220910_044242', 'z', 1132585, 'S17', 'ls-dr11', 300.061265, -40.168097)]
O = json.load(open(common.HERE + 'my_orbit_p3.json')); x = np.array(O['state']); cov = np.array(O['cov']); out = []
for i in range(2):
    try: o = measure.main(i)
    except Exception as e: print(fetch.IMAGES[i][1], 'FAILED', repr(e)[:200]); continue
    rec = dict(exposure=o['exposure'], mid_utc=o['mid_utc'], exptime_s=o['exptime_s'], fwhm_arcsec=o['psf_fwhm_arcsec'], peaks=o['peaks_in_5arcsec'], found=o.get('found'), why=o.get('why'))
    if o.get('found'):
        b = o['ties']['B6']; f = o['fit']; pr, pd, sa, sd = fo.predict_cov(x, cov, np.array([Time(o['mid_utc'], scale='utc').jd]))
        J = np.array(o['pix_to_sky']); inj = o['injection']; ex = max(f['ex'], inj['sx']) if inj else f['ex']; ey = max(f['ey'], inj['sy']) if inj else f['ey']; cen = np.sqrt(np.diag(J @ np.diag([ex ** 2, ey ** 2]) @ J.T))
        da = (b['ra'] - pr) * np.cos(np.radians(pd)) * 3600; dd = (b['dec'] - pd) * 3600
        rec.update(sn=o['sn'], ra=b['ra'], dec=b['dec'], err=[float(cen[0]), float(cen[1])], pred=[float(pr), float(pd)], pred_err=[sa, sd], miss_arcsec=[float(da), float(dd)], sigma=[float(da / np.hypot(sa, cen[0])), float(dd / np.hypot(sd, cen[1]))], edge_px=o['edge_dist_px'])
    out.append(rec); print({k: v for k, v in rec.items() if k != 'peaks'}, [(round(p['sn_smoothed'], 1), round(p['dist_arcsec'], 2)) for p in rec['peaks']], flush=True)
    json.dump(out, open(common.HERE + 'sept_measure.json', 'w'), indent=1)
