"""Reviewer's orbit checks. Usage: python review_orbits.py DE440S.bsp
Reads ../positions.json, ../orbits.json (start values only) and measured.json, writes review_orbits.json.
1 full fit per object; 2 leave-one-date-out with the predicted place and its error; 3 residuals of every second
measurement (also of images that were not counted) against the full fit."""
import sys, json, os, numpy as np
bsp = sys.argv[1]; sys.argv = [sys.argv[0], bsp]
import orbit2 as O
from astropy.time import Time
HERE = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(HERE + '/../positions.json')); OB = json.load(open(HERE + '/../orbits.json'))['objects']; M = json.load(open(HERE + '/measured.json'))
def pred_cov(f, pos):
    """predicted place and covariance (arcsec, E N) at the dates of pos, from fit f"""
    jd, obs = O.prep(pos); p0, dist = O.predict(f['state'], f['jd0'], jd, obs)
    J = np.zeros((len(pos), 2, 6))
    for k in range(6):
        h = 1e-6 if k < 3 else 1e-9; s = f['state'].copy(); s[k] += h
        p1, _ = O.predict(s, f['jd0'], jd, obs)
        J[:, 0, k] = (p1[:, 0] - p0[:, 0]) * np.cos(np.radians(p0[:, 1])) * 3600 / h; J[:, 1, k] = (p1[:, 1] - p0[:, 1]) * 3600 / h
    return p0, [J[i] @ f['cov'] @ J[i].T for i in range(len(pos))], dist
def night(p): return p['utc_mid'][:10]
out = {}
for o in P:
    pos = P[o]['positions']; ob = OB[o]
    full = O.fit(pos, np.array(ob['barycentric_state_icrf']), ob['epoch_jd_tdb'])
    el = O.elements(full['state'], full['jd0'])
    sig = np.sqrt(np.diag(full['cov']))
    R = dict(n=len(pos), chi2=round(full['chi2'], 2), dof=full['dof'], p=round(full['p'], 4), elements={k: round(float(v), 5) for k, v in el.items()},
             their_layup={k: ob['layup'].get(k) for k in ('a_au', 'e', 'i_deg', 'q_au', 'node_deg', 'peri_deg', 'chi2', 'dof', 'chance')}, their_splits={k: ob['splits'].get(k) for k in ('a_au', 'e', 'i_deg', 'q_au', 'chi2', 'dof', 'chance')}, max_abs_z=round(float(max(abs(full['z_ra']).max(), abs(full['z_dec']).max())), 2),
             residuals=[dict(image=p['image'], utc=p['utc_mid'][:19], z=[round(float(a), 2), round(float(b), 2)]) for p, a, b in zip(pos, full['z_ra'], full['z_dec'])])
    print(o, json.dumps({k: R[k] for k in ('n', 'chi2', 'dof', 'p', 'elements', 'max_abs_z')}), flush=True)
    # leave one date out, for new dates (those with a 'step' or session three-1) and for all nights
    R['leave_out'] = []
    new_nights = sorted({night(p) for p in pos if p.get('session') == 'three-1' or p.get('step')})
    for nt in new_nights:
        keep = [p for p in pos if night(p) != nt]; drop = [p for p in pos if night(p) == nt]
        if len(keep) < 4: continue
        f = O.fit(keep, full['state'], full['jd0'])
        p0, covs, dist = pred_cov(f, drop)
        for p, pr, c in zip(drop, p0, covs):
            dE = (p['ra_deg'] - pr[0]) * np.cos(np.radians(p['dec_deg'])) * 3600; dN = (p['dec_deg'] - pr[1]) * 3600
            w, v = np.linalg.eigh(c); ct = c + np.diag([p['rms_ra'] ** 2, p['rms_dec'] ** 2]); d = np.array([dE, dN])
            row = dict(dropped_night=nt, image=p['image'], fit_without=dict(chi2=round(f['chi2'], 2), dof=f['dof'], p=round(f['p'], 4)), miss_arcsec_E_N=[round(float(dE), 3), round(float(dN), 3)],
                       predicted_1sigma_long_short=[round(float(np.sqrt(w[1])), 3), round(float(np.sqrt(w[0])), 3)], chi2_2dof=round(float(d @ np.linalg.solve(ct, d)), 2),
                       ellipse_area_3sigma_arcsec2=round(float(np.pi * 9 * np.sqrt(np.linalg.det(ct))), 2))
            R['leave_out'].append(row); print('  leave out', json.dumps(row), flush=True)
    # residuals of all second measurements in this object's sky regions
    R['second'] = []
    centres = [(p['ra_deg'], p['dec_deg'], Time(p['utc_mid'].rstrip('Z')).mjd) for p in pos]
    for m in M:
        if 'utc_mid' not in m: continue
        ra0, de0 = m['place']; t = Time(m['utc_mid']).mjd
        stn = 'X11' if m['kind'] == 'eso raw' else 'W84'
        q = [dict(utc_mid=m['utc_mid'], stn=stn)]
        pr, covs, dist = pred_cov(full, q); pr = pr[0]
        if np.hypot((pr[0] - ra0) * np.cos(np.radians(de0)), pr[1] - de0) > 0.01: continue   # not this object
        rows = []
        for s in m.get('sources', []):
            for lab, ra, de in [('fit', s['ra'], s['dec'])] + ([('blend corrected', s['blend_corrected']['ra'], s['blend_corrected']['dec'])] if 'blend_corrected' in s else []):
                dE = (ra - pr[0]) * np.cos(np.radians(de)) * 3600; dN = (de - pr[1]) * 3600
                rows.append(dict(kind=lab, sn=s['sn'], off_E_N=[round(float(dE), 3), round(float(dN), 3)], err=s['err_total_arcsec'], width=s['width_rel_stars'], other_night=s.get('other_night_detected')))
        w = np.linalg.eigvalsh(covs[0])
        row = dict(image=m['name'], utc=m['utc_mid'][:19], predicted=[round(float(pr[0]), 7), round(float(pr[1]), 7)], orbit_1sigma_long=round(float(np.sqrt(w[1])), 3), dist_au=round(float(dist[0]), 3), sources=rows,
                   max_sn_within_4arcsec=m.get('max_sn_within_4arcsec'))
        R['second'].append(row); print('  second', json.dumps(row), flush=True)
    out[o] = R
    json.dump(out, open(HERE + '/review_orbits.json', 'w'), indent=1)
