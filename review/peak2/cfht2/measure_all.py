"""Measure the object in the 13 CFHT exposures (rules.txt). Writes /home/user/work-r/cfht2/out/meas.json.
Steps per exposure: fixed stars from a reference night; peaks near the rounded place; cosmic rays thrown out by width;
object = brightest star-like, non-fixed source within 3 arcsec; if none stands alone, the fixed stars are fitted and removed
and the residual is searched; final joint fit of the object with every fixed star within 3.5 arcsec; quadratic tie to Gaia."""
import json, sys, numpy as np
from scipy.ndimage import gaussian_filter, maximum_filter
import cfmeas as c
import measure as s13
IM = json.load(open(c.HERE + 'images.json'))
REF = {'10383': ['1038243'], '111897': ['1119093'], '11190': ['1118978'], '11191': ['1118978'], '11194': ['1119093']}
PLACE = {r['obs']: (r['ra'], r['dec']) for r in IM}; PLACE['1038243'] = (14.09, 41.84)
def refs_of(obs): return [v for k, v in REF.items() if obs.startswith(k)][0]
def sep_as(a, b): return float(np.hypot(a[0] - b[0], a[1] - b[1]) * c.PX)

def fixed_stars(E, ra, de):
    """sources with S/N >= 5 in the reference night within 7 arcsec of the place, as pixel places in E"""
    out = []
    for ro in refs_of(E.obs):
        R = c.exposure(ro, *PLACE[ro]); x, y = R.sky2pix(ra, de)
        if not (15 < x < R.shape[1] - 15 and 15 < y < R.shape[0] - 15): continue
        for p in R.peaks(x, y, 7.0, 5.0):
            f = R.mfit([dict(x=p[1], y=p[2])])
            if f is None: continue
            q = f['comps'][0]
            if q['amp'] < 5 * q['eamp']: continue
            w = width_ratio(R, q['x'], q['y'])
            if w is not None and w < 0.6: continue                     # a cosmic ray in the reference image
            r_, d_, _ = R.pix2sky(q['x'], q['y']); tx, ty = E.sky2pix(r_[0], d_[0])
            out.append(dict(x=tx, y=ty, ref=ro, ref_sn=q['amp'] / q['eamp'], ra=float(r_[0]), dec=float(d_[0])))
    return out

def width_ratio(E, x, y):
    f = s13.gfit(E.sub, E.bad, x, y, E.sig, E.local_rms(x, y), E.gain, half=int(np.ceil(3.5 * E.sig)), free_sig=True, lock=2.5)
    return None if f is None else float(f['sig'] / E.sig)

def measure(r):
    E = c.exposure(r['obs'], r['ra'], r['dec']); xr, yr = E.sky2pix(r['ra'], r['dec']); F = fixed_stars(E, r['ra'], r['dec'])
    res = dict(obs=r['obs'], chip=E.chip, band=E.band, mjd_start=E.mjd_start, exptime_s=E.exptime, mid_mjd_utc=E.mid_mjd, time_keywords='MJD-OBS + EXPTIME/2 (chip extension header)',
               mjdobs_minus_dateobs_utcobs_s=E.time_check_s, fwhm_arcsec=E.sig * 2.355 * c.PX, n_psf_stars=E.n_psf, hdr_wcs_offset_arcsec=float(np.hypot(*E.hdr_offset_px) * c.PX),
               rounded_place=[r['ra'], r['dec']], rounded_place_px=[xr, yr], tie={k: dict(n=E.fits[k]['n'], rms=[E.fits[k]['rmsx'], E.fits[k]['rmsy']], err_at_centre=E.fits[k]['err0'], floor=E.fits[k]['floor']) for k in (2, 3)},
               tie_radius_arcmin=E.tie_radius_as / 60, gaia_dt_yr=E.gaia_dt)
    pk = E.peaks(xr, yr, 4.5, 3.5); cl = []
    for p in pk:
        st = [f for f in F if sep_as((p[1], p[2]), (f['x'], f['y'])) < 0.6]
        w = width_ratio(E, p[1], p[2])
        kind = 'fixed star' if st else ('not star-like' if (w is None or w < 0.65 or w > 1.5) else 'candidate')
        cl.append(dict(sn_smoothed=p[0], x=p[1], y=p[2], dist_arcsec=p[3], width_ratio=w, kind=kind))
    res['peaks_within_4p5_arcsec'] = cl; res['fixed_stars'] = [dict(dist_from_rounded_arcsec=sep_as((f['x'], f['y']), (xr, yr)), ref=f['ref'], ref_sn=f['ref_sn']) for f in F]
    cand = [p for p in cl if p['kind'] == 'candidate' and p['dist_arcsec'] <= 3.0]
    how = 'stands alone in the smoothed image'
    if not cand:
        # remove the fixed stars near the place (joint Gaussian fit) and search the residual
        near = [f for f in F if sep_as((f['x'], f['y']), (xr, yr)) < 5.0]
        if near:
            f0 = E.mfit([dict(x=f['x'], y=f['y']) for f in near])
            if f0:
                x0, x1, y0, y1 = f0['box']; yy, xx = np.mgrid[y0:y1, x0:x1]; resid = E.sub[y0:y1, x0:x1].astype(float).copy()
                for q in f0['comps']: resid -= q['amp'] * np.exp(-((xx - q['x']) ** 2 + (yy - q['y']) ** 2) / (2 * E.sig ** 2))
                sm = gaussian_filter(resid, E.sig); sn = (sm - np.median(sm)) / (f0['noise'] / (2 * np.sqrt(np.pi) * E.sig)); rr = np.hypot(xx - xr, yy - yr) * c.PX
                m = (sn == maximum_filter(sn, 5)) & (sn > 3.5) & (rr <= 3.0)
                rp = sorted([(float(sn[a, b]), int(xx[a, b]), int(yy[a, b]), float(rr[a, b])) for a, b in zip(*np.where(m))], reverse=True)
                res['residual_peaks_after_star_removal'] = [dict(sn=p[0], x=p[1], y=p[2], dist_arcsec=p[3]) for p in rp]
                if rp: cand = [dict(x=rp[0][1], y=rp[0][2], sn_smoothed=rp[0][0], dist_arcsec=rp[0][3])]; how = 'found in the residual after the fixed stars were fitted and removed'
    if not cand: res['found'] = False; res['why'] = 'no star-like, non-fixed source with smoothed S/N > 3.5 within 3 arcsec'; return res, E
    o = sorted(cand, key=lambda p: -p['sn_smoothed'])[0]; res['other_candidates'] = [p for p in cand if p is not o]
    nb = [f for f in F if sep_as((f['x'], f['y']), (o['x'], o['y'])) < 3.5 + 0.5]
    comps = [dict(x=o['x'], y=o['y'])] + [dict(x=f['x'], y=f['y']) for f in nb]
    f = E.mfit(comps)
    if f is None: res['found'] = False; res['why'] = 'joint fit failed'; return res, E
    q = f['comps'][0]; nbs = [dict(sep_arcsec=sep_as((q['x'], q['y']), (s['x'], s['y'])), amp_ratio_star_over_object=s['amp'] / q['amp'], sn=s['amp'] / s['eamp']) for s in f['comps'][1:]]
    nbs = [n for n in nbs if n['sep_arcsec'] < 3.5]
    ra2, de2, e2 = E.pix2sky(q['x'], q['y'], 2); ra3, de3, _ = E.pix2sky(q['x'], q['y'], 3); cd = np.cos(np.radians(de2[0])); J = E.jac(q['x'], q['y'])
    cen = np.sqrt(np.diag(J @ np.diag([q['ex'] ** 2, q['ey'] ** 2]) @ J.T)); d32 = [float((ra3[0] - ra2[0]) * cd * 3600), float((de3[0] - de2[0]) * 3600)]
    COL = 0.4      # mag: allowed difference between the object's BP-RP and the median tie star (colour of the object not measured)
    ecol = [abs(E.colour_slope[0]) * COL, abs(E.colour_slope[1]) * COL]
    tie = [float(np.sqrt(e2[0] ** 2 + d32[0] ** 2 + ecol[0] ** 2)), float(np.sqrt(e2[0] ** 2 + d32[1] ** 2 + ecol[1] ** 2))]
    # single-source fit of the same peak, for the size of the blend correction
    f1 = E.mfit([dict(x=o['x'], y=o['y'])]); single = None
    if f1: r1, d1, _ = E.pix2sky(f1['comps'][0]['x'], f1['comps'][0]['y'], 2); single = [float((r1[0] - ra2[0]) * cd * 3600), float((d1[0] - de2[0]) * 3600)]
    res.update(found=True, how=how, blended=bool(nbs), neighbours=nbs, x=q['x'], y=q['y'], sn=q['amp'] / q['eamp'], amp=q['amp'], fit_chi2r=f['chi2r'], width_ratio=width_ratio(E, q['x'], q['y']) if not nbs else None,
               ra_deg=float(ra2[0]), dec_deg=float(de2[0]), err_centroid_arcsec=[float(cen[0]), float(cen[1])], err_tie_arcsec=tie, colour_slope_arcsec_per_mag=E.colour_slope, err_colour_arcsec=ecol, airmass=E.airmass, tie_star_median_bprp=E.star_colour_median, cubic_minus_quadratic_arcsec=d32,
               err_ra_cosdec_arcsec=float(np.hypot(cen[0], tie[0])), err_dec_arcsec=float(np.hypot(cen[1], tie[1])), single_fit_minus_joint_arcsec=single,
               offset_from_rounded_place_arcsec=[float((ra2[0] - r['ra']) * cd * 3600), float((de2[0] - r['dec']) * 3600)], edge_px=float(min(q['x'], q['y'], E.shape[1] - q['x'], E.shape[0] - q['y'])))
    return res, E

if __name__ == '__main__':
    out = []
    for r in IM:
        res, E = measure(r); out.append(res)
        print('  peaks:', [(round(p['sn_smoothed'], 1), round(p['dist_arcsec'], 2), p['kind'], p['width_ratio'] and round(p['width_ratio'], 2)) for p in res['peaks_within_4p5_arcsec']], 'fixed stars at', [round(f['dist_from_rounded_arcsec'], 2) for f in res['fixed_stars']])
        if res['found']: print('  FOUND (%s) S/N %.1f  RA %.6f Dec %.6f  err %.3f %.3f (centroid %.3f %.3f)  blended %s %s  offset from rounded %+.2f %+.2f  single-joint %s' % (res['how'], res['sn'], res['ra_deg'], res['dec_deg'], res['err_ra_cosdec_arcsec'], res['err_dec_arcsec'], *res['err_centroid_arcsec'], res['blended'],
                    [(round(n['sep_arcsec'], 2), round(n['amp_ratio_star_over_object'], 1)) for n in res['neighbours']], *res['offset_from_rounded_place_arcsec'], res['single_fit_minus_joint_arcsec'] and np.round(res['single_fit_minus_joint_arcsec'], 3)), flush=True)
        else: print('  NOT FOUND:', res['why'], res.get('residual_peaks_after_star_removal'), flush=True)
        json.dump(out, open(c.OUT + 'meas.json', 'w'), indent=1, default=float)
    # ---- rule B: absence at my sky place in exposures >= 30 minutes away or of another night
    for res in out:
        if not res['found']: continue
        chk = []
        others = [o['obs'] for o in out if abs(o['mid_mjd_utc'] - res['mid_mjd_utc']) * 1440 >= 30] + [x for x in refs_of(res['obs'])]
        for ob in dict.fromkeys(others):
            E2 = c.exposure(ob, *PLACE[ob])
            try: f = E2.forced(res['ra_deg'], res['dec_deg'])
            except Exception as e: f = dict(obs=ob, note='failed: ' + str(e)[:60])
            if f.get('forced_sn') is not None: f['dt_min'] = float((E2.mid_mjd - res['mid_mjd_utc']) * 1440); chk.append(f)
        res['same_place_elsewhere'] = chk
        v = [x['forced_sn'] for x in chk]; res['absent'] = bool(v and max(v) < 3.5)
        print(res['obs'], 'same place in', len(chk), 'other exposures: forced S/N', [round(x, 1) for x in v], 'absent:', res['absent'], flush=True)
    json.dump(out, open(c.OUT + 'meas.json', 'w'), indent=1, default=float)
