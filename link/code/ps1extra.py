"""A14: the 2011 g and 2012 i images, measured like the r images; what they would add to the link test (not used for the verdict)."""
import sys, json, requests, numpy as np
from concurrent.futures import ProcessPoolExecutor
import data, predict, link_test; from data import S
def go(a):
    n, ra, de, b, oth = a; import ps1fine as F; fn = f'/tmp/w/cat_{n}.csv'
    t = requests.get('https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/mean.csv', params={'ra': ra, 'dec': de, 'radius': .1, 'nDetections.gte': 10, f'{b}MeanPSFMag.lt': 20.3, f'{b}MeanPSFMag.gt': 14, 'pagesize': 20000, 'columns': f'[raMean,decMean,{b}MeanPSFMag,{b}MeanKronMag]'}, timeout=40); open(fn, 'wb').write(t.content); C = np.genfromtxt(fn, delimiter=',', names=[ 'raMean', 'decMean', 'rMeanPSFMag', 'rMeanKronMag'], skip_header=1); F.C = C; F.OTH = oth; return F.job((n, ra, de))
if __name__ == '__main__':
    J = [('1857.026.wrp.g.55881_30160', 38.75713, 24.82670, 'g', []), ('1857.026.wrp.g.55881_31307', 38.7564, 24.8266, 'g', []), ('2019.020.wrp.g.56625_32330', 49.36449, 32.90466, 'g', []), ('1940.025.wrp.i.56224_55109', 45.22910, 29.03107, 'i', [])]
    with ProcessPoolExecutor(4) as ex: R = list(ex.map(go, J))
    json.dump(R, open('link/work/A14_ps1_extra.json', 'w'), indent=1); [print({k: r[k] for k in ('image', 'utc_mid', 'ra_deg', 'dec_deg', 'rms_ra', 'rms_dec', 'sn', 'sn_without_brightest_pixel', 'width', 'planted_width_95', 'max_residual_sigma', 'n_stars', 'mag', 'off', 'masked_in_core', 'control_frac_5')}) for r in R]
    o0 = data.new
    for nm, ks in (('+2012 i', [3]), ('+2012 i +2011 g', [3, 0])):
        data.new = lambda o: o0(o) + [(R[k]['utc_mid'].rstrip('Z'), 'F51', R[k]['ra_deg'], R[k]['dec_deg'], R[k]['rms_ra'], R[k]['rms_dec']) for k in ks]
        for ts in (False, True):
            s = predict.build('A14', tess=ts, sums=False); g = np.array([int(u[:4]) if t != '500' else (9001 if u < '2021' else 9002) for u, t in zip(s.utc, s.stn)]); G, f = link_test.groups(s, g); print(nm, 'TESS' if ts else 'no TESS', 'chi2', round(f[1], 1), 'dof', 2 * s.n - 6, [(a['group'][:10], a['worst_3sigma_arcsec'], a['rise']) for a in G], [(u[:10], *m.round(2)) for u, m in zip(s.utc, s.miss(f[0])) if u[:4] in ('2011', '2012')])
