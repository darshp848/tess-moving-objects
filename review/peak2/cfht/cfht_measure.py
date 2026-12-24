"""Peak 2 on CFHT MegaPrime chips: own Gaia DR3 tie (quadratic per chip), all sources near the predicted place.
Pieces reused from measure.py (Gaussian fit, robust weighted fit, Gaia at the date, injections)."""
import sys, os, json, numpy as np, sep, warnings
from astropy.io import fits
from astropy.wcs import WCS
from astropy.time import Time
from scipy.ndimage import gaussian_filter, maximum_filter
warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'; sys.path.insert(0, HERE)
import measure as M, fetch, p2orbit
OUT = '/home/user/work-r/peak2cfht/out/'; SC = 0.1860
PRED = json.load(open(HERE + 'predictions.json')); XO = np.array(PRED['orbit']['state']); TO = PRED['orbit']['epoch_jd_tdb']; CO = np.array(PRED['orbit']['cov'])

def run(obs, ext, f):
    H = fits.open(f); P = H[0].header; E = H[-1].header; raw = H[-1].data.astype(np.float32); ny, nx = raw.shape
    hd = lambda k, d=None: E.get(k, P.get(k, d))
    mjd0 = float(hd('MJD-OBS')); exptime = float(hd('EXPTIME')); t_mid = Time(mjd0 + exptime / 2 / 86400, format='mjd', scale='utc'); filt = hd('FILTER')[:1]
    ds = [int(v) for v in E['DATASEC'].strip('[]').replace(':', ',').split(',')]
    bad = ~np.isfinite(raw) | (raw > 0.9 * float(E.get('SATURATE', 65000))); bad[:, :ds[0] - 1] = True; bad[:, ds[1]:] = True; bad[ds[3]:, :] = True; bad |= (raw <= 0)
    pra, pde, pr, Pcov = p2orbit.sky_cov(XO, TO, CO, t_mid.jd, '568')
    w, V = np.linalg.eigh(Pcov); major = V[:, 1]; minor = V[:, 0]                       # unit vectors (E, N)
    wcs = WCS(E)
    data = np.where(bad, np.nanmedian(raw[~bad]), raw).astype(np.float32)
    bkg = sep.Background(data, mask=bad, bw=128, bh=128); sub = data - bkg.back(); sky = float(np.median(bkg.back())); grms = float(bkg.globalrms)
    gain = float(np.clip(sky / grms ** 2, 0.3, 10))
    obj = sep.extract(sub, 6.0, err=grms, mask=bad, minarea=6)
    rc, dc = map(float, wcs.all_pix2world(nx / 2, ny / 2, 0))
    g = fetch.gaia(rc, dc, 0.15, f'{obs}_{ext}'); g = g[np.isfinite(g['pmra'])]
    gra, gde, gera, gede, dt = M.gaia_at_epoch(g, t_mid.jd)
    gx, gy = wcs.all_world2pix(gra, gde, 0)
    ins = (gx > -250) & (gx < nx + 250) & (gy > -250) & (gy < ny + 250); g, gra, gde, gera, gede, gx, gy = g[ins], gra[ins], gde[ins], gera[ins], gede[ins], gx[ins], gy[ins]
    # global offset of the header WCS (can be 100 px): histogram of all pair differences
    br = (g['phot_g_mean_mag'] < 20.0); br_all = br.copy(); dx = obj['x'][None, :] - gx[br][:, None]; dy = obj['y'][None, :] - gy[br][:, None]; m = (abs(dx) < 250) & (abs(dy) < 250)
    Hh, xe, ye = np.histogram2d(dx[m], dy[m], bins=125, range=[[-250, 250], [-250, 250]]); i, j = np.unravel_index(Hh.argmax(), Hh.shape); ox, oy = xe[i] + 2, ye[j] + 2
    mm = m & (abs(dx - ox) < 6) & (abs(dy - oy) < 6); ox, oy = float(np.median(dx[mm])), float(np.median(dy[mm])); npair = int(mm.sum())
    # first pass: linear correction from matches within 8 px, then rematch within 3 px of the corrected place (scale/rotation errors of the header)
    def match(tol, px, py):
        K = []
        for k in range(len(g)):
            d2 = np.hypot(obj['x'] - px[k], obj['y'] - py[k]); q = d2.argmin()
            if d2[q] < tol: K.append((k, q))
        return K
    # seed matches band by band along the chip (the header WCS has scale and rotation errors, so one offset does not hold everywhere)
    K = []
    for b0 in range(0, 4644, 774):
        inb = np.where((gy + oy > b0 - 100) & (gy + oy < b0 + 874) & br_all)[0]
        if len(inb) < 5: continue
        dxb = obj['x'][None, :] - gx[inb][:, None]; dyb = obj['y'][None, :] - gy[inb][:, None]; mb = (abs(dxb - ox) < 60) & (abs(dyb - oy) < 60)
        if mb.sum() < 5: continue
        Hb, xb, yb = np.histogram2d(dxb[mb], dyb[mb], bins=40, range=[[ox - 60, ox + 60], [oy - 60, oy + 60]]); ib, jb = np.unravel_index(Hb.argmax(), Hb.shape)
        if Hb[ib, jb] < 4: continue
        obx, oby = xb[ib] + 1.5, yb[jb] + 1.5
        for k in inb:
            d2 = np.hypot(obj['x'] - gx[k] - obx, obj['y'] - gy[k] - oby); q = d2.argmin()
            if d2[q] < 4: K.append((k, q))
    if len(K) < 15: K = match(10, gx + ox, gy + oy)
    for it in range(12):
        des = (lambda X, Y: np.array([np.ones_like(X), X, Y]).T) if it < 8 else (lambda X, Y: np.array([np.ones_like(X), X, Y, X * X / 1e3, X * Y / 1e3, Y * Y / 1e3]).T)
        a = des(np.array([gx[k] for k, q in K]), np.array([gy[k] for k, q in K])); tx = np.array([obj['x'][q] for k, q in K]); ty = np.array([obj['y'][q] for k, q in K])
        cx_ = np.linalg.lstsq(a, tx, rcond=None)[0]; cy_ = np.linalg.lstsq(a, ty, rcond=None)[0]
        r_ = np.hypot(a @ cx_ - tx, a @ cy_ - ty); good = r_ < max(1.5, 3 * 1.48 * np.median(r_))        # drop mismatches, refit
        cx_ = np.linalg.lstsq(a[good], tx[good], rcond=None)[0]; cy_ = np.linalg.lstsq(a[good], ty[good], rcond=None)[0]
        A_ = des(gx, gy); px = A_ @ cx_; py = A_ @ cy_; K = match(10 if it < 4 else (6 if it < 8 else 4), px, py)
    sat = float(E.get('SATURATE', 65000)); cand = []
    for k, q in K:
        if not (ds[0] + 12 < obj['x'][q] < ds[1] - 12 and 12 < obj['y'][q] < ds[3] - 12): continue
        if (np.hypot(obj['x'] - obj['x'][q], obj['y'] - obj['y'][q]) < 10).sum() > 1: continue
        if obj['peak'][q] + sky > 0.6 * sat: continue
        cand.append((k, q))
    sig0 = 0.8 / SC / 2.355; sigs = []
    for k, q in cand:
        if obj['peak'][q] > 40 * grms:
            ff = M.gfit(sub, bad, obj['x'][q], obj['y'][q], sig0, grms, gain, half=int(np.ceil(4 * sig0)), free_sig=True)
            if ff: sigs.append(ff['sig'])
    sig = float(np.median(sigs)) if len(sigs) >= 5 else sig0
    S = []
    for k, q in cand:
        ff = M.gfit(sub, bad, obj['x'][q], obj['y'][q], sig, grms, gain, lock=3.0)
        if ff is None or ff['amp'] < 6 * ff['eamp']: continue
        S.append((k, ff['x'], ff['y'], ff['ex'], ff['ey'], ff['amp']))
    S = np.array(S); k = S[:, 0].astype(int); sx, sy, sex, sey, samp = S[:, 1], S[:, 2], S[:, 3], S[:, 4], S[:, 5]
    xi, eta = M.tan_fwd(gra[k], gde[k], pra, pde); egx = np.hypot(sex * SC, gera[k]); egy = np.hypot(sey * SC, gede[k])
    return dict(locals())

def ties_at(L, x, y):
    """sky place of pixel (x, y) with several tie models; coordinates scaled to the chip for conditioning"""
    sx, sy, xi, eta, egx, egy = (L[n] for n in 'sx sy xi eta egx egy'.split()); out = {}
    u = (sx - x) * SC; v = (sy - y) * SC; rad = np.hypot(u, v) / 60
    for name, sel, order in (('quad_chip', rad < 99, 2), ('quad_5arcmin', rad < 5, 2), ('lin_2.5arcmin', rad < 2.5, 1), ('cubicish_quad_3.5arcmin', rad < 3.5, 2)):
        if sel.sum() < 12: continue
        T = M.robust_tie(u[sel] / 100, v[sel] / 100, xi[sel], eta[sel], egx[sel], egy[sel], (0.0, 0.0), order)
        ra, de = M.tan_inv(T['xi'], T['eta'], L['pra'], L['pde'])
        out[name] = dict(ra=float(ra), dec=float(de), xi=T['xi'], eta=T['eta'], n=T['n'], rms=[T['rmsx'], T['rmsy']], tie_err=float(T['etie']), floor=T['floor'], cx=T['cx'].tolist(), cy=T['cy'].tolist())
    return out

def main(obs, ext, f):
    L = run(obs, ext, f); sub, bad, sig, grms, gain = L['sub'], L['bad'], L['sig'], L['grms'], L['gain']
    # predicted pixel: invert the chip quadratic tie numerically, starting at the header place plus offset
    x, y = [float(v) for v in L['wcs'].all_world2pix(L['pra'], L['pde'], 0)]; x += L['ox']; y += L['oy']
    for _ in range(6):
        if not (-300 < x < L['nx'] + 300 and -300 < y < L['ny'] + 300): break
        T = ties_at(L, x, y); T = T.get('quad_5arcmin', T['quad_chip']); cx, cy = np.array(T['cx']), np.array(T['cy'])
        Jm = np.array([[cx[1], cx[2]], [cy[1], cy[2]]]) / 100 * SC            # d(xi,eta)/d(pixel)
        d = np.linalg.solve(Jm, [-T['xi'], -T['eta']]); x, y = x + d[0], y + d[1]
        if np.hypot(*d) < 0.01: break
    ds = L['ds']; edge = float(min(x - (ds[0] - 1), ds[1] - 1 - x, y, ds[3] - 1 - y))
    T0 = ties_at(L, min(max(x, ds[0]), ds[1]), min(max(y, 0), ds[3]))
    res = dict(obs=obs, ext=ext, extname=L['E'].get('EXTNAME'), filter=L['filt'], mjd_obs_start=L['mjd0'], exptime_s=L['exptime'], mid_utc=L['t_mid'].isot, mid_mjd_utc=float(L['t_mid'].mjd),
               time_source='header MJD-OBS (start of exposure, UTC) + EXPTIME/2', date_obs=str(L['hd']('DATE-OBS')), utc_obs=str(L['hd']('UTC-OBS')), airmass=float(L['hd']('AIRMASS', np.nan)),
               pred_radec=[float(L['pra']), float(L['pde'])], pred_cov=L['Pcov'].tolist(), pred_major_unit_EN=L['major'].tolist(), pred_sigma_major_minor=[float(np.sqrt(L['w'][1])), float(np.sqrt(L['w'][0]))],
               pred_xy=[x, y], edge_dist_px=edge, header_wcs_offset_px=[L['ox'], L['oy']], n_offset_pairs=L['npair'], n_gaia_stars=int(len(L['sx'])), psf_sigma_px=sig, psf_fwhm_arcsec=sig * 2.355 * SC, n_psf_stars=len(L['sigs']),
               sky=L['sky'], sky_rms=grms, eff_gain=gain, gaia_source=fetch.GAIA_SOURCE.get(f'{obs}_{ext}'), ties_at_pred={k: {kk: vv for kk, vv in v.items() if kk not in ('cx', 'cy')} for k, v in T0.items()},
               zp_elixir=float(L['hd']('PHOT_C', np.nan)) + float(L['hd']('PHOT_K', 0)) * (float(L['hd']('AIRMASS', 1)) - 1), sources=[])
    if edge < 20: res['note'] = 'predicted place is off the chip or closer than 20 px to its edge'; json.dump(res, open(OUT + f'cfht_{obs}.json', 'w'), indent=1, default=float); return res
    half = 75; xi0, yi0 = int(round(x)), int(round(y)); y0, y1, x0, x1 = max(0, yi0 - half), min(sub.shape[0], yi0 + half + 1), max(0, xi0 - half), min(sub.shape[1], xi0 + half + 1)
    st = np.where(bad[y0:y1, x0:x1], 0, sub[y0:y1, x0:x1]).astype(float); sm = gaussian_filter(st, sig); nsm = 1.48 * np.median(abs(sm - np.median(sm))); snm = (sm - np.median(sm)) / nsm
    yy, xx = np.mgrid[y0:y1, x0:x1]; rr = np.hypot(xx - x, yy - y) * SC; pk = (snm == maximum_filter(snm, 5)) & (snm > 4.0) & (rr < 9.5)
    lrms = float(1.48 * np.median(abs(st - np.median(st)))); res['local_rms'] = lrms; res['n_masked_in_box'] = int(bad[y0:y1, x0:x1].sum())
    c = np.cos(np.radians(L['pde']))
    for a, b in zip(*np.where(pk)):
        ff = M.gfit(sub, bad, int(xx[a, b]), int(yy[a, b]), sig, lrms, gain, lock=3.0)
        if ff is None: res['sources'].append(dict(x=int(xx[a, b]), y=int(yy[a, b]), sn_smoothed=float(snm[a, b]), note='fit failed (masked or edge)')); continue
        fw = M.gfit(sub, bad, ff['x'], ff['y'], sig, lrms, gain, half=int(np.ceil(4 * sig)), free_sig=True, lock=3.0)
        T = ties_at(L, ff['x'], ff['y']); PRIM = 'quad_5arcmin' if 'quad_5arcmin' in T else 'quad_chip'; q = T[PRIM]; d = np.array([(q['ra'] - L['pra']) * c * 3600, (q['dec'] - L['pde']) * 3600])
        Jm = np.array([[q['cx'][1], q['cx'][2]], [q['cy'][1], q['cy'][2]]]) / 100 * SC
        inj = M.inject_test(dict(sub=sub, bad=bad, sig=sig, gain=gain, obj=L['obj']), ff, lrms, n=60) if ff['amp'] / ff['eamp'] >= 4 else None
        ex = max(ff['ex'], inj['sx']) if inj else ff['ex']; ey = max(ff['ey'], inj['sy']) if inj else ff['ey']; cen = np.sqrt(np.diag(Jm @ np.diag([ex ** 2, ey ** 2]) @ Jm.T))
        alt = [k_ for k_ in T if k_ not in (PRIM, 'quad_chip')]; spread = [float(np.sqrt(np.mean([((T[k_]['ra'] - q['ra']) * c * 3600) ** 2 for k_ in alt]))), float(np.sqrt(np.mean([((T[k_]['dec'] - q['dec']) * 3600) ** 2 for k_ in alt])))]
        tie = [float(np.hypot(q['tie_err'], spread[0])), float(np.hypot(q['tie_err'], spread[1]))]
        flux = 2 * np.pi * sig ** 2 * ff['amp']; mag = res['zp_elixir'] - 2.5 * np.log10(flux / L['exptime']) if flux > 0 else None
        res['sources'].append(dict(x=ff['x'], y=ff['y'], sn=float(ff['amp'] / ff['eamp']), sn_smoothed=float(snm[a, b]), width_ratio=(fw['sig'] / sig) if fw else None, ra=q['ra'], dec=q['dec'],
                                   offset_EN=d.tolist(), along=float(d @ L['major']), across=float(d @ L['minor']), err_centroid=cen.tolist(), err_tie=tie, err=[float(np.hypot(cen[0], tie[0])), float(np.hypot(cen[1], tie[1]))],
                                   tie_n=q['n'], tie_rms=q['rms'], tie_model=PRIM, alt_ties={k_: [float((T[k_]['ra'] - q['ra']) * c * 3600), float((T[k_]['dec'] - q['dec']) * 3600)] for k_ in T if k_ != PRIM}, injection=inj, mag_elixir_gaussian=mag, amp=ff['amp'], eamp=ff['eamp'],
                                   gaia_within_1p5=int((np.hypot((L['gra'] - q['ra']) * c, L['gde'] - q['dec']) * 3600 < 1.5).sum())))
    np.savez_compressed(OUT + f'cfht_stamp_{obs}.npz', st=st.astype(np.float32), x0=x0, y0=y0, px=x, py=y, sig=sig)
    json.dump(res, open(OUT + f'cfht_{obs}.json', 'w'), indent=1, default=float)
    return res

if __name__ == '__main__':
    CH = json.load(open(OUT + 'chips.json')); want = sys.argv[1:]
    for r in CH:
        if want and r['obs'] not in want: continue
        for ch in r['chips']:
            try: o = main(r['obs'], ch['ext'], ch['file'])
            except Exception as e:
                import traceback; print('==', r['obs'], 'FAILED', traceback.format_exc()[-600:], flush=True); continue
            print('== %s %s %s mid %s  hdr offset %.0f %.0f px (%d pairs)  stars %d  fwhm %.2f"  pred xy %.0f %.0f edge %.0f px  ties at pred: %s' % (o['obs'], o['extname'], o['filter'], o['mid_utc'], *o['header_wcs_offset_px'], o['n_offset_pairs'], o['n_gaia_stars'], o['psf_fwhm_arcsec'], *o['pred_xy'], o['edge_dist_px'],
                  {k: (v['n'], round(v['rms'][0], 3), round(v['rms'][1], 3)) for k, v in o['ties_at_pred'].items()}), flush=True)
            for s in o['sources']:
                if 'sn' in s: print('   src S/N %.1f (smoothed %.1f) width %.2f  offset E %+.2f N %+.2f  along %+.2f across %+.2f  err %.3f %.3f  alt ties %s gaia<1.5": %d  mag %.2f' % (s['sn'], s['sn_smoothed'], s['width_ratio'] or np.nan, *s['offset_EN'], s['along'], s['across'], *s['err'], {k: np.round(v, 3).tolist() for k, v in s['alt_ties'].items()}, s['gaia_within_1p5'], s['mag_elixir_gaussian'] or np.nan), flush=True)
                else: print('   src', s)
