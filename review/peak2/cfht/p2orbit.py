"""Peak 2: prediction for the CFHT images with my own n-body code (orbit.py), any observing site.
Orbit used: the frozen ZTF orbit of the other reviewer (review/peak2/orbit_fit2_full.json: 731 ZTF images up to 2023-04-28,
state and 6x6 covariance) as a prior, combined with the seven unlinked MPC positions of 2025-12-21 (G37) and 2026-01-17 (V00)
from review/peak2/itf_from_methods.json (0.3 arcsec assumed each). Also reported: the ZTF orbit alone and orbit_ztf_all.json."""
import sys, os, json, numpy as np
from scipy.optimize import least_squares
from astropy.time import Time
from astropy.coordinates import EarthLocation, get_body_barycentric, SkyCoord
import astropy.units as u
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'; sys.path.insert(0, HERE)
import orbit
P2 = HERE + '../'
SITES = {'568': EarthLocation.from_geodetic(-155.4688 * u.deg, 19.8253 * u.deg, 4204 * u.m),      # CFHT, Mauna Kea
         'G37': EarthLocation.from_geodetic(-111.4223 * u.deg, 34.7444 * u.deg, 2360 * u.m),      # Lowell Discovery Telescope
         'V00': EarthLocation.from_geodetic(-111.6004 * u.deg, 31.9629 * u.deg, 2071 * u.m)}      # Kitt Peak, Bok
def obs_bary(utc_jd, site):
    t = Time(np.atleast_1d(utc_jd), format='jd', scale='utc'); e = get_body_barycentric('earth', t).xyz.to_value(u.au).T
    g, _ = SITES[site].get_gcrs_posvel(t); return e + g.xyz.to_value(u.au).T, t.tdb.jd
def predict(utc_jd, sites, x, t0):
    utc_jd = np.atleast_1d(np.asarray(utc_jd, float)); sites = [sites] * len(utc_jd) if isinstance(sites, str) else sites
    o = np.zeros((len(utc_jd), 3)); tdb = np.zeros(len(utc_jd))
    for s in set(sites):
        m = np.array([q == s for q in sites]); o[m], tdb[m] = obs_bary(utc_jd[m], s)
    pos = orbit.propagate(x, t0, tdb); lt = np.zeros(len(tdb))
    for _ in range(4): d = pos(tdb - lt) - o; r = np.linalg.norm(d, axis=1); lt = r / orbit.C_AUD
    return np.degrees(np.arctan2(d[:, 1], d[:, 0])) % 360, np.degrees(np.arcsin(d[:, 2] / r)), r
def mpc():
    O = json.load(open(P2 + 'itf_from_methods.json'))['observations']; t = []; ra = []; de = []; st = []
    for o in O:
        y, m, d = o['utc'].split(); t.append(Time(f'{y}-{m}-{int(float(d)):02d}', scale='utc').jd + float(d) % 1)
        c = SkyCoord(o['ra'], o['dec'], unit=(u.hourangle, u.deg)); ra.append(c.ra.deg); de.append(c.dec.deg); st.append(o['site'])
    return np.array(t), np.array(ra), np.array(de), st
def load_prior(name='orbit_fit2_full.json'):
    d = json.load(open(P2 + name)); return np.array(d['state']), d['epoch_jd_tdb'], (np.array(d['cov_state']) if 'cov_state' in d else None)
def resid_sky(x, t0, t, ra, de, st):
    pr, pd, _ = predict(t, st, x, t0); return (ra - pr) * np.cos(np.radians(de)) * 3600, (de - pd) * 3600
def combine(extra=None, sig_mpc=0.3):
    """prior (ZTF orbit + covariance) + MPC positions (+ extra positions: t, ra, de, site, era, ede) -> state, covariance, chi2 parts"""
    x0, t0, C0 = load_prior(); w, V = np.linalg.eigh(C0); Wh = (V / np.sqrt(w)).T          # whitening of the prior
    t, ra, de, st = mpc(); era = np.full(len(t), sig_mpc); ede = np.full(len(t), sig_mpc)
    if extra is not None:
        t = np.r_[t, extra[0]]; ra = np.r_[ra, extra[1]]; de = np.r_[de, extra[2]]; st = st + list(extra[3]); era = np.r_[era, extra[4]]; ede = np.r_[ede, extra[5]]
    S = V * np.sqrt(w)                                                                      # x = x0 + S q, q ~ N(0, 1)
    def f(q):
        a, b = resid_sky(x0 + S @ q, t0, t, ra, de, st); return np.r_[q, a / era, b / ede]
    q = np.zeros(6)
    for _ in range(8):
        r = f(q); J = np.zeros((len(r), 6)); h = 0.05
        for i in range(6): dq = np.zeros(6); dq[i] = h; J[:, i] = (f(q + dq) - f(q - dq)) / (2 * h)
        step = np.linalg.lstsq(J, -r, rcond=1e-12)[0]; q = q + step
        if abs(step).max() < 1e-4: break
    r = f(q); Cq = np.linalg.inv(J.T @ J); x = x0 + S @ q; C = S @ Cq @ S.T
    return dict(x=x, t0=t0, C=C, chi2_prior=float((r[:6] ** 2).sum()), chi2_obs=float((r[6:] ** 2).sum()), n_obs=2 * len(t), resid=resid_sky(x, t0, t, ra, de, st), t=t, st=st, era=era, ede=ede, q=q)
def sky_cov(x, t0, C, utc_jd, site):
    a, d, r = predict(utc_jd, site, x, t0); c = np.cos(np.radians(d[0])); w, V = np.linalg.eigh(C); S = V * np.sqrt(np.clip(w, 0, None)); J = np.zeros((2, 6))
    for i in range(6):
        a2, d2, _ = predict(utc_jd, site, x + S[:, i], t0); a1, d1, _ = predict(utc_jd, site, x - S[:, i], t0)
        J[:, i] = [(a2[0] - a1[0]) * c * 3600 / 2, (d2[0] - d1[0]) * 3600 / 2]
    return a[0], d[0], r[0], J @ J.T
if __name__ == '__main__':
    x0, t0, C0 = load_prior(); t, ra, de, st = mpc()
    a, b = resid_sky(x0, t0, t, ra, de, st); print('MPC minus frozen ZTF orbit (arcsec):', np.round(a, 2), np.round(b, 2))
    R = combine(); print('combined: chi2 prior %.2f (6), MPC %.2f (%d numbers)' % (R['chi2_prior'], R['chi2_obs'], R['n_obs'])); print('MPC residuals after:', np.round(R['resid'][0], 2), np.round(R['resid'][1], 2))
    xa, ta, _ = load_prior('orbit_ztf_all.json')
    H = [h for h in json.load(open(P2 + 'cadc_search.json'))['hits'] if 'Mega' in str(h.get('instrument')) and h['product'].endswith('p')]
    out = []
    for h in H:
        tj = h['mjd'] + 2400000.5 + float(h['exptime']) / 2 / 86400      # CAOM time_bounds_lower + half the exposure; replaced by header times later
        pa, pd, r, P = sky_cov(R['x'], R['t0'], R['C'], tj, '568'); w, V = np.linalg.eigh(P)
        pz, dz, _, Pz = sky_cov(x0, t0, C0, tj, '568'); c = np.cos(np.radians(pd)); a2, d2, _ = predict(tj, '568', xa, ta)
        a3, d3, _ = predict(tj + 1 / 24, '568', R['x'], R['t0'])
        out.append(dict(obs=h['obs'], band=h['band'], mjd_start=h['mjd'], exptime=float(h['exptime']), ra=pa, dec=pd, r_au=r, cov=P.tolist(), sig_major=float(np.sqrt(w[1])), sig_minor=float(np.sqrt(w[0])), pa_major_deg=float(np.degrees(np.arctan2(V[0, 1], V[1, 1])) % 180),
                        ztf_only_minus=[(pz - pa) * c * 3600, (dz - pd) * 3600], ztf_only_sig=np.sqrt(np.diag(Pz)).tolist(), ztf_all_minus=[(a2[0] - pa) * c * 3600, (d2[0] - pd) * 3600], rate_arcsec_per_hour=[(a3[0] - pa) * c * 3600, (d3[0] - pd) * 3600]))
        o = out[-1]; print('%s %-9s MJD %.4f  %.5f %+.5f  1-sigma major %.1f minor %.1f arcsec at PA %.0f; ZTF-only minus this %+.1f %+.1f (its sigma %.1f %.1f); orbit_ztf_all minus this %+.1f %+.1f; rate %+.2f %+.2f arcsec/h' % (o['obs'], o['band'], o['mjd_start'], pa, pd, o['sig_major'], o['sig_minor'], o['pa_major_deg'], *o['ztf_only_minus'], *o['ztf_only_sig'], *o['ztf_all_minus'], *o['rate_arcsec_per_hour']), flush=True)
    json.dump(dict(orbit=dict(state=R['x'].tolist(), epoch_jd_tdb=R['t0'], cov=R['C'].tolist(), chi2_prior=R['chi2_prior'], chi2_mpc=R['chi2_obs']), predictions=out), open(HERE + 'predictions.json', 'w'), indent=1)
