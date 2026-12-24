"""One orbit through my CFHT positions plus the seven MPC unlinked positions (../itf_from_methods.json).
Own n-body code (review/s13/orbit.py: Sun + 8 planets, DE440s, DOP853), topocentric per site, light time iterated.
Start: the frozen orbit of this session's earlier peak-2 review (../orbit_ztf_all.json); every element is refitted.
Usage: fit_orbit.py [--noblend] [--cfhtonly-check]"""
import sys, os, json, numpy as np
from scipy.optimize import least_squares
from scipy.stats import chi2 as chi2dist
from astropy.time import Time
from astropy.coordinates import EarthLocation, get_body_barycentric
import astropy.units as u
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'
sys.path.insert(0, '/home/user/tess-moving-objects/review/s13')
import orbit, fit_orbit as fo
SITES = {'568': EarthLocation.from_geodetic(-155.4689 * u.deg, 19.8253 * u.deg, 4204 * u.m),      # CFHT, Maunakea
         'G37': EarthLocation.from_geodetic(-111.4223 * u.deg, 34.7444 * u.deg, 2360 * u.m),      # Lowell Discovery Telescope
         'V00': EarthLocation.from_geodetic(-111.6004 * u.deg, 31.9629 * u.deg, 2071 * u.m)}      # Kitt Peak, Bok
S0 = json.load(open(HERE + '../orbit_ztf_all.json')); X0 = np.array(S0['state']); T0 = S0['epoch_jd_tdb']
SC = np.array([1e-4, 1e-4, 1e-4, 1e-8, 1e-8, 1e-8])

def obs_pos(jd_utc, sites):
    t = Time(jd_utc, format='jd', scale='utc'); e = get_body_barycentric('earth', t).xyz.to_value(u.au).T; out = np.empty((len(jd_utc), 3))
    for s in set(sites):
        m = np.array([x == s for x in sites]); g, _ = SITES[s].get_gcrs_posvel(t[m]); out[m] = e[m] + g.xyz.to_value(u.au).T
    return out, t.tdb.jd

def predict(x, jd_utc, sites, cache={}):
    key = (tuple(jd_utc), tuple(sites))
    if key not in cache: cache[key] = obs_pos(np.asarray(jd_utc), sites)
    o, tdb = cache[key]; pos = orbit.propagate(x, T0, tdb); lt = np.zeros(len(tdb))
    for _ in range(4):
        d = pos(tdb - lt) - o; r = np.linalg.norm(d, axis=1); lt = r / orbit.C_AUD
    return np.degrees(np.arctan2(d[:, 1], d[:, 0])) % 360, np.degrees(np.arcsin(d[:, 2] / r)), r

def load(noblend=False):
    rows = []
    for r in json.load(open(HERE + 'my_positions.json'))['exposures']:
        if not r.get('found') or (noblend and r['blended']): continue
        rows.append(dict(name=r['obs'] + 'p ' + r['band'], site='568', jd=2400000.5 + r['mid_mjd_utc'], ra=r['ra_deg'], dec=r['dec_deg'], era=r['err_ra_cosdec_arcsec'], ede=r['err_dec_arcsec'], blended=r['blended']))
    for o in json.load(open(HERE + '../itf_from_methods.json'))['observations']:
        y, mo, dd = o['utc'].split(); jd = Time(f'{y}-{mo}-{int(float(dd)):02d}T00:00:00', scale='utc').jd + float(dd) % 1
        h, m, s = map(float, o['ra'].split()); sg = -1 if o['dec'].strip().startswith('-') else 1; d_, m_, s_ = map(float, o['dec'].replace('+', '').replace('-', '').split())
        rows.append(dict(name=o['site'] + ' ' + o['utc'], site=o['site'], jd=jd, ra=15 * (h + m / 60 + s / 3600), dec=sg * (d_ + m_ / 60 + s_ / 3600), era=0.3, ede=0.3, blended=False))
    return rows

def run(rows, tag):
    jd = np.array([r['jd'] for r in rows]); sites = [r['site'] for r in rows]; ra = np.array([r['ra'] for r in rows]); de = np.array([r['dec'] for r in rows]); era = np.array([r['era'] for r in rows]); ede = np.array([r['ede'] for r in rows])
    def res(x, w=True):
        pr, pd, _ = predict(x, jd, sites); a = (ra - pr) * np.cos(np.radians(de)) * 3600; b = (de - pd) * 3600
        return np.concatenate([a / era, b / ede]) if w else (a, b)
    r = least_squares(lambda p: res(X0 + p * SC), np.zeros(6), diff_step=1e-2, method='lm', max_nfev=300); x = X0 + r.x * SC
    cov = np.linalg.inv(r.jac.T @ r.jac) * np.outer(SC, SC); c2 = float((r.fun ** 2).sum()); dof = 2 * len(rows) - 6; a, b = res(x, False)
    el = fo.elements(x, T0); p = float(chi2dist.sf(c2, dof))
    print(f'[{tag}] chi2 %.2f for %d degrees of freedom, probability %.4f; a %.3f e %.4f i %.3f q %.3f' % (c2, dof, p, el['a_au'], el['e'], el['i_deg'], el['q_au']))
    cf = np.array([s == '568' for s in sites])
    print('   CFHT part: chi2 %.2f for %d numbers; MPC part: chi2 %.2f for %d numbers (0.3 arcsec assumed)' % (((a[cf] / era[cf]) ** 2 + (b[cf] / ede[cf]) ** 2).sum(), 2 * cf.sum(), ((a[~cf] / era[~cf]) ** 2 + (b[~cf] / ede[~cf]) ** 2).sum(), 2 * (~cf).sum()))
    for rr, aa, bb, ea, ed in zip(rows, a, b, era, ede): print('   %-28s dRA %+.3f (%+.1f)  dDec %+.3f (%+.1f) %s' % (rr['name'], aa, aa / ea, bb, bb / ed, 'blended' if rr['blended'] else ''))
    return dict(tag=tag, epoch_jd_tdb=T0, state=x.tolist(), cov=cov.tolist(), chi2=c2, dof=dof, chi2_probability=p, elements_heliocentric_ecliptic=el,
                residuals=[dict(name=rr['name'], dra_cosdec=float(aa), ddec=float(bb), sig_ra=float(aa / ea), sig_dec=float(bb / ed), blended=rr['blended']) for rr, aa, bb, ea, ed in zip(rows, a, b, era, ede)])

if __name__ == '__main__':
    out = [run(load(False), 'all my CFHT positions + 7 MPC'), run(load(True), 'without blended positions + 7 MPC')]
    # blended positions predicted from the orbit that does not use them
    x = np.array(out[1]['state']); rows = [r for r in load(False) if r['blended']]
    if rows:
        jd_ = np.array([r['jd'] for r in rows]); st_ = [r['site'] for r in rows]; cov = np.array(out[1]['cov'])
        pr, pd, _ = predict(x, jd_, st_); out.append(dict(tag='blended positions against the orbit without them', rows=[]))
        Ja = np.zeros((len(rows), 6)); Jd = np.zeros((len(rows), 6))
        for k in range(6):
            d = np.zeros(6); d[k] = SC[k] * 10; p2 = predict(x + d, jd_, st_); Ja[:, k] = (p2[0] - pr) * np.cos(np.radians(pd)) * 3600 / d[k]; Jd[:, k] = (p2[1] - pd) * 3600 / d[k]
        sa = np.sqrt(np.einsum('ij,jk,ik->i', Ja, cov, Ja)); sd = np.sqrt(np.einsum('ij,jk,ik->i', Jd, cov, Jd))
        for r, a, b, pa_, pd_ in zip(rows, pr, pd, sa, sd):
            r = dict(r, era=float(np.hypot(r['era'], pa_)), ede=float(np.hypot(r['ede'], pd_)), pred_err=[float(pa_), float(pd_)])
            da = (r['ra'] - a) * np.cos(np.radians(b)) * 3600; dd = (r['dec'] - b) * 3600; out[-1]['rows'].append(dict(name=r['name'], dra=float(da), ddec=float(dd), sig_ra=float(da / r['era']), sig_dec=float(dd / r['ede']), predicted_error=r['pred_err']))
            print('   blended %s against the orbit without blended ones: %+.3f (%+.1f sig) %+.3f (%+.1f sig); predicted error %.3f %.3f' % (r['name'], da, da / r['era'], dd, dd / r['ede'], *r['pred_err']))
    json.dump(out, open(HERE + 'my_orbit.json', 'w'), indent=1)
