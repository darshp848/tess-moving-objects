"""Test 1 (identity) and test 2 (DECam positions against the orbit). Review R, own code.
A: published JPL/MPC orbit of 2026 XB1 (2-day arc) at TESS: what it can say.
B: my own fit to the 7 DECam positions of 2015-2018 only (worker C's measured values), dynamics by JPL Horizons.
   Predictions, with errors from the fit covariance, for: Cerati's DECam positions 2023-24 labelled 2026 XB1, the MPC positions of Dec 2026,
   and both TESS tracks (line fitted to the ephemeris seen from TESS, as the track is a line fit)."""
import numpy as np, json, orbit as O, data as D, hz
from astropy.time import Time
out = {'date_read_utc': Time.now().utc.iso}
sC = np.array([27.856580728082655, 13.04383830806777, -3.2667073244810663, -0.0018391003849504621, 0.002467333678144181, 0.0014750100308238655])
TR = {3: dict(start=2458382.1049412256, stop=2458409.333925614, ra=25.5771416104926, dec=-6.398918568956672, rate=(-84.30791250107478, -38.21906365190655), sp=4.0, sr=0.5),
      30: dict(start=2459115.96144994, stop=2459142.4777390664, ra=29.806185448435954, dec=-4.424673319334445, rate=(-85.64497221101226, -37.18081723196239), sp=5.0, sr=0.8)}
W = json.load(open('t1_wcs.json')); NL = 28; DT = 69.184 / 86400
tl = {s: np.linspace(t['start'], t['stop'], NL) for s, t in TR.items()}
jdC = [c[1] + 2400000.5 for c in D.C]; obsC = np.array([c[2:4] for c in D.C]); sigC = np.array([max(c[4], 0.1) for c in D.C])
G = D.cerati(); M = D.mpc(); M587 = [m for m in M if m[3] == '587']; MZ = [m for m in M if m[3] == 'Z10']
pred_sets = [('W84', [g[0] for g in G]), ('587', [m[0] for m in M587]), ('Z10', [m[0] for m in MZ]), ('500@-95', list(tl[3] - DT)), ('500@-95', list(tl[30] - DT)),
             ('500@-95', [W['3']['jd_tdb_spacecraft_mid'] - DT]), ('500@-95', [W['30']['jd_tdb_spacecraft_mid'] - DT])]
obsP = [np.array([g[1:3] for g in G]), np.array([m[1:3] for m in M587]), np.array([m[1:3] for m in MZ])]

def line(t, p, tr):
    """line fit in the tangent plane at the track's own centre: returns E, N offset (arcsec) of the fitted line centre from it, and rates arcsec/day"""
    a0, d0 = np.radians(tr['ra']), np.radians(tr['dec']); a, d = np.radians(p[:, 0]), np.radians(p[:, 1])
    cc = np.sin(d0) * np.sin(d) + np.cos(d0) * np.cos(d) * np.cos(a - a0); xi = np.cos(d) * np.sin(a - a0) / cc; eta = (np.cos(d0) * np.sin(d) - np.sin(d0) * np.cos(d) * np.cos(a - a0)) / cc
    k = np.polyfit(t - t.mean(), np.c_[xi, eta] * 206264.806, 1); return np.r_[k[1], k[0]]     # E0, N0, rateE, rateN
def track_numbers(P, s):
    i = 3 if s == 3 else 4; return line(tl[s], P[i], TR[s])

# ---------- A: published orbit
A = {}
for s in (3, 30):
    p = np.array([(r[1], r[2]) for r in hz.obs('DES=2026 XB1;', '500@-95', list(tl[s] - DT))]); q = line(tl[s], p, TR[s])
    A[s] = dict(offset_E_N_arcsec=q[:2].round(1).tolist(), offset_deg=float(np.hypot(*q[:2]) / 3600), rate_E_N=q[2:].round(2).tolist(), track_rate=TR[s]['rate'])
out['A_published_orbit_at_TESS'] = A; print('A', json.dumps(A))

# ---------- B: own fit
def run(name, use, sig=None, start=sC):
    use = list(use); sets = [('W84', [jdC[i] for i in use])]
    st, cov, r, chi2 = O.fit(start + np.array([3e-3, -2e-3, 1e-3, 2e-6, -1e-6, 1e-6]), sets, obsC[use], (sigC if sig is None else sig)[use], iters=4)
    el = O.elements(st); p0, J = O.jac(st, pred_sets); n = [len(G), len(M587), len(MZ), NL, NL, 1, 1]; idx = np.cumsum([0] + n)
    P = [p0[idx[i]:idx[i + 1]] for i in range(7)]; res = dict(name=name, images=[D.C[i][0] for i in use], chi2=chi2, n_numbers=2 * len(use), state=st.tolist(), cov=cov.tolist(),
        elements={k: float(v) for k, v in el.items()}, fit_resid_E_N=r.round(3).tolist())
    # sigma of a from covariance, numerically
    da = np.array([(O.elements(st + np.eye(6)[k] * O.STEP[k])['a'] - el['a']) / O.STEP[k] for k in range(6)]); res['a_sigma'] = float(np.sqrt(da @ cov @ da))
    for i, lab in enumerate(('cerati_W84_2023_24', 'mpc_587_dec2026', 'mpc_Z10_dec2026')):
        rr = O.resid(P[i], obsP[i]); Ji = J[2 * idx[i]:2 * idx[i + 1]]; rows = []
        for j in range(len(rr)):
            cv = Ji[2 * j:2 * j + 2] @ cov @ Ji[2 * j:2 * j + 2].T; ev = np.sqrt(np.linalg.eigvalsh(cv)); so = {'cerati_W84_2023_24': 0.15, 'mpc_587_dec2026': 0.5, 'mpc_Z10_dec2026': 0.5}[lab]
            rows.append(dict(obs_minus_pred_E=round(float(rr[j, 0]), 2), obs_minus_pred_N=round(float(rr[j, 1]), 2), pred_sd_major=round(float(ev[1]), 2), pred_sd_minor=round(float(ev[0]), 2),
                             chi2=round(float(rr[j] @ np.linalg.inv(cv + np.eye(2) * so**2) @ rr[j]), 2)))
        res[lab] = rows; print(' ', lab, 'max |offset| %.2f arcsec, predicted sd about %.1f x %.1f, worst chi2 (2 dof) %.2f' % (np.abs(rr).max(), rows[0]['pred_sd_major'], rows[0]['pred_sd_minor'], max(x['chi2'] for x in rows)))
    for s, i in ((3, 3), (30, 4)):
        q = line(tl[s], P[i], TR[s])            # orbit's line minus the track's line (centre offset), and orbit rates
        # error of these four numbers from the orbit
        Jq = np.zeros((4, 6))
        for k in range(6):
            dp = (J[2 * idx[i]:2 * idx[i + 1], k] * O.STEP[k]).reshape(-1, 2); pk = P[i].copy(); pk[:, 0] += dp[:, 0] / 3600 / np.cos(np.radians(pk[:, 1])); pk[:, 1] += dp[:, 1] / 3600; Jq[:, k] = (line(tl[s], pk, TR[s]) - q) / O.STEP[k]
        sq = np.sqrt(np.diag(Jq @ cov @ Jq.T)); tr = TR[s]; d = np.r_[-q[:2], np.array(tr['rate']) - q[2:]]; sg = np.r_[tr['sp'], tr['sp'], tr['sr'], tr['sr']]
        Jw = np.array(W[str(s)]['jac_EN_per_px']); Ji = np.linalg.inv(Jw)
        res[f'tess_s{s}'] = dict(track_minus_orbit_E_N_arcsec=d[:2].round(2).tolist(), track_minus_orbit_rate_E_N_arcsec_day=d[2:].round(3).tolist(), orbit_sd=sq.round(3).tolist(),
            in_track_sigma=(d / np.sqrt(sg**2 + sq**2)).round(2).tolist(), track_minus_orbit_px=(Ji @ d[:2]).round(3).tolist(), track_minus_orbit_rate_px_day=(Ji @ d[2:]).round(4).tolist(),
            orbit_rate_px_day=(Ji @ q[2:]).round(3).tolist(), track_rate_px_day=(Ji @ np.array(tr['rate'])).round(3).tolist())
        pm = P[5 if s == 3 else 6][0]; w = W[str(s)]; dd = O.resid(np.array([pm]), np.array([[w['ra'], w['dec']]]))[0]
        res[f'tess_s{s}']['my_wcs_pixel_place_minus_orbit_at_frame_time_E_N_arcsec'] = dd.round(1).tolist(); res[f'tess_s{s}']['same_in_px'] = (Ji @ dd).round(2).tolist()
        print('  S%d' % s, json.dumps(res[f'tess_s{s}']))
    print(name, 'chi2 %.2f for %d numbers; a %.4f +- %.4f e %.5f i %.4f node %.3f peri %.3f' % (chi2, 2 * len(use), el['a'], res['a_sigma'], el['EC'], el['IN'], el['OM'], el['W']))
    return res
out['B_decam7'] = run('7 DECam positions 2015-2018 (C values)', range(7))
out['B_no_sep2017'] = run('without 18 Sep 2017 (failed C rule)', [0, 2, 3, 4, 5, 6])
out['B_only_2017_2018'] = run('2017 and 2018 only (no 2015)', [1, 2, 3, 4, 5, 6])
json.dump(out, open('t1_identity.json', 'w'), indent=1)
