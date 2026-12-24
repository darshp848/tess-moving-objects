"""Mine minus the other agent's (review/peak2/cfht/my_positions.json), opened only after closed.txt was written."""
import json, numpy as np
A = {r['obs']: r for r in json.load(open('my_positions.json'))['exposures'] if r.get('found')}
D = json.load(open('../cfht/my_positions.json')); B = {r['exposure'].rstrip('p'): r for r in D['images']}; out = []
print('theirs not measured:', D.get('not_measured'))
for k in sorted(set(A) | set(B)):
    a, b = A.get(k), B.get(k)
    if a is None or b is None or b.get('ra_deg') is None: out.append(dict(obs=k, mine=bool(a), theirs=bool(b and b.get('ra_deg') is not None))); print(k, 'mine', bool(a), 'theirs', bool(b)); continue
    cd = np.cos(np.radians(a['dec_deg'])); da = (a['ra_deg'] - b['ra_deg']) * cd * 3600; dd = (a['dec_deg'] - b['dec_deg']) * 3600; dt = (a['mid_mjd_utc'] - b['mid_mjd_utc']) * 86400
    sa = np.hypot(a['err_ra_cosdec_arcsec'], b['err_ra_cosdec_arcsec']); sd = np.hypot(a['err_dec_arcsec'], b['err_dec_arcsec'])
    # the pixels are the same, so the photon noise is common: also give the difference against the non-common part (ties and estimator terms)
    out.append(dict(obs=k, band=a['band'], blended_mine=a['blended'], their_method=b.get('method'), dra=float(da), ddec=float(dd), dt_s=float(dt), combined_sigma=[float(sa), float(sd)], n_sigma=[float(da / sa), float(dd / sd)],
                    mine_err=[a['err_ra_cosdec_arcsec'], a['err_dec_arcsec']], their_err=[b['err_ra_cosdec_arcsec'], b['err_dec_arcsec']], my_sn=a['sn'], their_sn=b.get('sn'), their_warnings=b.get('warnings')))
    print('%sp %s %-7s dRA %+.3f dDec %+.3f arcsec  dt %+.2f s  combined sigma %.3f %.3f  = %+.1f %+.1f sigma | my err %.3f %.3f, theirs %.3f %.3f | S/N %.1f / %.1f | their method: %s %s' % (
        k, a['band'], 'blended' if a['blended'] else '', da, dd, dt, sa, sd, da / sa, dd / sd, a['err_ra_cosdec_arcsec'], a['err_dec_arcsec'], b['err_ra_cosdec_arcsec'], b['err_dec_arcsec'], a['sn'], b.get('sn') or 0, b.get('method'), b.get('warnings')))
json.dump(out, open('compare.json', 'w'), indent=1)
