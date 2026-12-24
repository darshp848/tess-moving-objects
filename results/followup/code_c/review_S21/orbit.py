"""Step 3: reviewer's orbit from the reviewer's own Bok/Mosaic-3 places plus the four positions of MPC isolated tracklet C1M26KP. TESS is NOT used in the fit;
the fitted orbit is then asked where TESS should have seen it. Usage: orbit.py [set]   set = all | no_tracklet | only_claim3 | only_new4"""
import json, sys, gzip, numpy as np, eph
from scipy.optimize import least_squares
AS = 180 / np.pi * 3600
def unit(ra, de): ra, de = np.radians(ra), np.radians(de); return np.array([np.cos(de) * np.cos(ra), np.cos(de) * np.sin(ra), np.sin(de)])
def tracklet():
    out = []
    for l in gzip.open('/home/user/work/kd/mpc/itf.txt.gz', 'rt'):
        if l[5:12] != 'C1M26KP': continue
        y, m, d = int(l[15:19]), int(l[20:22]), float(l[23:32]); from astropy.time import Time
        mjd = Time(f'{y}-{m:02d}-{int(d):02d}', scale='utc').mjd + d % 1
        ra = (int(l[32:34]) + int(l[35:37]) / 60 + float(l[38:44]) / 3600) * 15; de = (1 if l[44] == '+' else -1) * (int(l[45:47]) + int(l[48:50]) / 60 + float(l[51:56]) / 3600)
        out.append(('C1M26KP', mjd, ra, de, 0.2, l[65:71].strip()))
    return out
def obs(which):
    M = json.load(open('/home/user/work/fu_review2/measured.json')); O = []
    claim3 = ('ksb_180221_090025', 'ksb_170302_080645', 'ksb_160313_052110')
    for n, m in M.items():
        if 'ra' not in m: continue
        if which == 'only_claim3' and n not in claim3: continue
        if which == 'only_new4' and n in claim3: continue
        if which in ('all', 'clean5') and n in ('ksb_160216_055141', 'k4m_160225_070537'): continue   # blended with fixed sources (step 2)
        O.append((n, m['mjd_mid_header'], m['ra'], m['dec'], float(np.hypot(np.hypot(m['pos_err_arcsec'], m['gaia_rms_arcsec']), 0.05)), ''))
    if which in ('all', 'only_tracklet'): O += tracklet()
    if which == 'only_tracklet': O = [o for o in O if o[0] == 'C1M26KP']
    return O
def resid(s, O, epoch):
    o = eph.Orbit(s, epoch, 2457380., 2461200.); r = []
    for n, mjd, ra, de, sg, _ in O:
        a, d, _ = eph.place(o, mjd); r += [(a - ra) * np.cos(np.radians(de)) * 3600 / sg, (d - de) * 3600 / sg]
    return np.array(r)
def elements(s):
    eps = np.radians(84381.448 / 3600); R = np.array([[1, 0, 0], [0, np.cos(eps), np.sin(eps)], [0, -np.sin(eps), np.cos(eps)]])
    x, v = R @ s[:3], R @ s[3:]; mu = eph.GMS * sum(m for _, m in eph.BOD); r = np.linalg.norm(x); h = np.cross(x, v)
    a = 1 / (2 / r - v @ v / mu); e = np.linalg.norm(np.cross(v, h) / mu - x / r); return dict(a=a, e=e, i=float(np.degrees(np.arccos(h[2] / np.linalg.norm(h)))), q=a * (1 - e), r=r)
def tess_line(s, epoch, t0=2458870.5002, t1=2458897.7295):
    T = np.load('/home/user/tess-moving-objects/work/linkcache/tess_geo.npy'); o = eph.Orbit(s, epoch, epoch - 30, epoch + 30); ts = np.linspace(t0, t1, 200); tm = (t0 + t1) / 2
    P = []
    for t in ts:
        g = np.array([np.interp(t, T[:, 0], T[:, k]) for k in (1, 2, 3)])       # TESS from Earth's centre, au (2 h grid; linear interpolation, error < 1e-6 au)
        P.append(eph.place_from(o, t, eph.earth(t) + g)[:2])
    P = np.array(P); d0 = P[:, 1].mean(); xi = (P[:, 0] - P[:, 0].mean()) * np.cos(np.radians(d0)) * 3600; et = (P[:, 1] - d0) * 3600
    cx = np.polyfit(ts - tm, xi, 1); cy = np.polyfit(ts - tm, et, 1)
    return dict(ra_mid=P[:, 0].mean() + cx[1] / 3600 / np.cos(np.radians(d0)), dec_mid=d0 + cy[1] / 3600, rate_ra_cosdec=cx[0], rate_dec=cy[0])
if __name__ == '__main__':
    which = sys.argv[1] if len(sys.argv) > 1 else 'all'
    J = json.load(open('/home/user/tess-moving-objects/results/followup/s0021_1334_1213_orbit.json')); ep = J['epoch']; s0 = np.array(J['state'])
    O = obs(which); out = dict(set=which, n_places=len(O))
    out['claim_state_resid_arcsec'] = {o[0] + f'_{i}': [round(float(v), 3) for v in resid(s0, [o], ep) * o[4]] for i, o in enumerate(O)}
    out['claim_state_chi2'] = float((resid(s0, O, ep) ** 2).sum())
    start = s0 * (1 + np.array([.004, -.004, .004, .01, -.01, .01]))                 # start away from the claim's state on purpose
    f = least_squares(resid, start, args=(O, ep), x_scale=[1, 1, 1, 1e-4, 1e-4, 1e-4], diff_step=1e-7, xtol=1e-14, ftol=1e-12)
    s = f.x; out.update(state=list(s), epoch=ep, chi2=float((f.fun ** 2).sum()), dof=2 * len(O) - 6, elements=elements(s), claim_elements=elements(s0),
                        dstate_vs_claim=list(s - s0), resid_arcsec={o[0] + f'_{i}': [round(float(a) * o[4], 3), round(float(b) * o[4], 3)] for i, (o, a, b) in enumerate(zip(O, f.fun[0::2], f.fun[1::2]))})
    cov = np.linalg.inv(f.jac.T @ f.jac); out['sigma_state'] = list(np.sqrt(np.diag(cov)))
    # element errors by sampling the covariance
    rng = np.random.default_rng(2); E = [elements(x) for x in rng.multivariate_normal(s, cov, 300)]; out['sigma_elements'] = {k: float(np.std([e[k] for e in E])) for k in 'aeiq'}
    tl = tess_line(s, ep); out['tess_line_pred'] = tl; out['tess_line_claimstate'] = tess_line(s0, ep)
    T = dict(ra_mid=151.13730, dec_mid=36.57590, rate_ra_cosdec=-87.72, rate_dec=40.87); out['tess_measured'] = T
    out['tess_minus_pred'] = dict(d_east_arcsec=(T['ra_mid'] - tl['ra_mid']) * np.cos(np.radians(36.576)) * 3600, d_north_arcsec=(T['dec_mid'] - tl['dec_mid']) * 3600,
                                  d_rate_ra=T['rate_ra_cosdec'] - tl['rate_ra_cosdec'], d_rate_dec=T['rate_dec'] - tl['rate_dec'])
    # spread of the TESS prediction from the fit covariance
    Q = np.array([[v for v in tess_line(x, ep).values()] for x in rng.multivariate_normal(s, cov, 40)]); out['tess_pred_sd'] = dict(east_arcsec=float(Q[:, 0].std() * np.cos(np.radians(36.576)) * 3600), north_arcsec=float(Q[:, 1].std() * 3600), rate_ra=float(Q[:, 2].std()), rate_dec=float(Q[:, 3].std()))
    json.dump(out, open(f'/home/user/work/fu_review2/orbit_{which}.json', 'w'), indent=1); print(json.dumps(out, indent=1))
