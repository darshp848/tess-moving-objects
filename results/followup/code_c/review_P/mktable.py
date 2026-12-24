import json, numpy as np
W = '/home/user/work/fu_review/'
c = {p['image']: p for p in json.load(open('/home/user/tess-moving-objects/results/followup/s0003_1_1_2023_1984_orbit.json'))['positions']}
R = {r['image']: r for r in json.load(open(W + 'myorbit.json'))['resid']}
print('| Image, band | MJD mid (header) | RA | Dec | err | S/N | width | mag | mine - claim (") | fit resid (") |'); print('|---|---|---|---|---|---|---|---|---|---|')
for x in json.load(open(W + 'meas.json')):
    p = c[x['image']]; r = R[x['image']]
    print('| %s %s | %.5f | %.6f | %.6f | %.2f | %.1f | %.2f | %.2f | %+.2f %+.2f | %+.2f %+.2f |' % (x['image'][4:], x['band'], x['mjd_header_mid'], x['ra'], x['dec'], x['pos_err_arcsec'], x['peak_sn'], x['width_ratio'], x['mag'],
          (x['ra'] - p['ra']) * np.cos(np.radians(x['dec'])) * 3600, (x['dec'] - p['dec']) * 3600, r['d_ra'], r['d_dec']))
