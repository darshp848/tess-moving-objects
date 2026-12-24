"""Extra: identity test for S7 1-3 peaks claimed as 2026 ES136 (921.4, 1774.2) and 2026 EH139 (1910.4, 1125.2). Own code.
(a) My fit to the MPC positions alone (site X05, dynamics by Horizons), epoch in 2026; its prediction for TESS at a mid-Sector-7 frame, with the
    error ellipse from the fit covariance (linear; a short arc run back 7.2 years is not linear, so the ellipse is a guide only).
(b) Joint fit of the MPC positions and the one TESS place (error 30 arcsec, see below): does one orbit hold both? MPC rms before and after.
(c) Control: the TESS place moved by 21 arcmin north: the joint fit must get clearly worse.
The TESS place is the peak pixel through the SPOC WCS of that frame (in Sector 3 this was the object's place at mid-sector to 0.1 px)."""
import numpy as np, json, re, requests, warnings, sys
import orbit as O, hz
from astropy.io import fits; from astropy.wcs import WCS; from astropy.time import Time
warnings.simplefilter('ignore'); UA = {'User-Agent': 'research-client/1.0'}; B = 'https://stpubdata.s3.amazonaws.com/'
t = requests.get(B, params={'list-type': '2', 'prefix': 'tess/public/ffi/s0007/2019/019/1-3/', 'max-keys': '1000'}, headers=UA, timeout=60).text
ks = [k for k in re.findall(r'<Key>([^<]*)</Key>', t) if k.endswith('ffic.fits')]; key = ks[-1]
raw = requests.get(B + key, headers=dict(UA, Range='bytes=0-34559'), timeout=90).content; cards = [raw[i:i + 80].decode('ascii', 'replace') for i in range(0, len(raw), 80)]
ends = [i for i, c in enumerate(cards) if c.strip() == 'END']; st = ((ends[0] + 1 + 35) // 36) * 36; h1 = fits.Header.fromstring(''.join(cards[st:ends[1] + 1])); w = WCS(h1)
jd_frame = (h1['TSTART'] + h1['TSTOP']) / 2 + 2457000.0 - h1['BARYCORR']
# The peak pixel belongs to the middle of the sector's bins. Frames run from 2019-01-08 03:00 to 2019-02-01 13:30 (middle JD 2458503.86); worker E quotes 2458503.648
# for the same sector. I take 2458503.75 +- 0.2 day: +- 0.7 px along the track at 3.6 px/day. The TESS error in the joint fit is therefore 30 arcsec. No frames exist on day 020 (orbit gap).
jd_sc = 2458503.75; jd_ut = jd_sc - 69.184 / 86400; SIGT = 30.0; out = dict(frame=key, jd_frame=jd_frame, jd_tdb_spacecraft_used=jd_sc, date_read_utc=Time.now().utc.iso)
def mpc(des):
    rows = []
    for l in json.load(open('/home/user/work-r/s3/mpc_%s.json' % des.replace(' ', '')))[0]['OBS80'].split('\n'):
        if len(l) < 80: continue
        d = float(l[23:32]); jd = Time(f'{l[15:19]}-{l[20:22]}-{int(d):02d}', scale='utc').jd + d % 1; ra = 15 * (float(l[32:34]) + float(l[35:37]) / 60 + float(l[38:44]) / 3600)
        de = (float(l[45:47]) + float(l[48:50]) / 60 + float(l[51:56]) / 3600) * (-1 if l[44] == '-' else 1); rows.append((jd, ra, de))
    return np.array(sorted(rows))
for des, (x, y) in (('2026 ES136', (921.4, 1774.2)), ('2026 EH139', (1910.4, 1125.2))):
    M = mpc(des); O.EPOCH = float(np.round(M[:, 0].mean())) + 0.5; O.SUN = np.array(hz.vectors('10', '500@0', [O.EPOCH])[0])
    s0 = np.array(hz.vectors(f'DES={des};', '500@0', [O.EPOCH])[0]); ra, dec = [float(v) for v in w.all_pix2world([[x + 44, y]], 0)[0]]
    Jw = np.array([[(a - ra) * np.cos(np.radians(dec)) * 3600, (b - dec) * 3600] for a, b in (w.all_pix2world([[x + 45, y]], 0)[0], w.all_pix2world([[x + 44, y + 1]], 0)[0])]).T; Ji = np.linalg.inv(Jw)
    R = dict(n_mpc=len(M), mpc_span_days=round(float(np.ptp(M[:, 0])), 1), peak_px=[x, y], peak_sky=[ra, dec])
    # published JPL orbit straight from Horizons at TESS: place and rate
    pj = np.array([(r[1], r[2]) for r in hz.obs(f'DES={des};', '500@-95', [jd_ut - 1, jd_ut, jd_ut + 1])]); d = O.resid(pj[1:2], np.array([[ra, dec]]))[0]
    rate = O.resid(pj[0:1], pj[2:3])[0] / 2; R['jpl_orbit'] = dict(peak_minus_orbit_E_N_arcsec=d.round(1).tolist(), px=(Ji @ d).round(2).tolist(), orbit_rate_px_day=(Ji @ rate).round(3).tolist(), orbit_speed_px_day=round(float(np.hypot(*(Ji @ rate))), 3))
    sig = np.full(len(M), 0.2); sets = [('X05', list(M[:, 0]))]
    sa, cov, rr, chi2 = O.fit(s0, sets, M[:, 1:], sig, iters=3, log=lambda *a: None); p0, J = O.jac(sa, [('500@-95', [jd_ut])]); d = O.resid(p0, np.array([[ra, dec]]))[0]; cv = J @ cov @ J.T; ev = np.sqrt(np.linalg.eigvalsh(cv))
    R['a_mpc_only'] = dict(mpc_rms_arcsec=round(float(np.sqrt((rr**2).mean())), 3), a=O.elements(sa)['a'], peak_minus_orbit_E_N_arcsec=d.round(1).tolist(), px=(Ji @ d).round(2).tolist(), dist_px=round(float(np.hypot(*(Ji @ d))), 2),
                           pred_sd_major_minor_arcsec=[round(float(ev[1]), 1), round(float(ev[0]), 1)], chi2_2dof=round(float(d @ np.linalg.inv(cv + np.eye(2) * SIGT**2) @ d), 2))
    for lab, (r2, d2) in (('b_joint', (ra, dec)), ('c_control_21arcmin_north', (ra, dec + 0.35)), ('c_control_21arcmin_east', (ra + 0.35 / np.cos(np.radians(dec)), dec))):
        sj, covj, rj, c2 = O.fit(sa, sets + [('500@-95', [jd_ut])], np.vstack([M[:, 1:], [[r2, d2]]]), np.r_[sig, SIGT], iters=6, log=lambda *a: None)
        R[lab] = dict(mpc_rms_arcsec=round(float(np.sqrt((rj[:-1]**2).mean())), 3), tess_resid_E_N_arcsec=rj[-1].round(1).tolist(), chi2=round(c2, 1), n_numbers=2 * len(M) + 2, a=round(float(O.elements(sj)['a']), 2), e=round(float(O.elements(sj)['EC']), 3))
    out[des] = R; print(des, json.dumps(R, indent=1), flush=True)
json.dump(out, open('t5_s7.json', 'w'), indent=1)
