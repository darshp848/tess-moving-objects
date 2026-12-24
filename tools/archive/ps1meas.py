"""Positions of PS1 single-exposure detections tied to Gaia DR3 with stars of the same exposure. python ps1meas.py PS1TEST.json OUT_positions.json"""
import sys, json, io, csv, numpy as np, ls1, meas
from astropy.time import Time
from concurrent.futures import ThreadPoolExecutor
H = [x for x in json.load(open(sys.argv[1])) if x.get('hit')]; FN = dict(g=1, r=2, i=3, z=4, y=5)
def one(x):
    t = np.zeros((0, 9)); c = np.cos(np.radians(x['dec']))
    s = ls1.get('https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/detection.csv', {'ra': f"{x['ra']:.5f}", 'dec': f"{x['dec']:.5f}", 'radius': .13, 'pagesize': 50000, 'obsTime.gt': f"{x['mjd'] - .0006:.6f}", 'obsTime.lt': f"{x['mjd'] + .0006:.6f}", 'columns': '[obsTime,ra,dec,psfFlux,psfFluxErr,psfQfPerfect,raErr,decErr,zp]'}).text; t = np.genfromtxt(io.StringIO(s), delimiter=',', skip_header=1); t = t[(t[:, 3] / t[:, 4] > 40) & (t[:, 5] > .95) & (8.9 - 2.5 * np.log10(t[:, 3]) > 14.5)]
    yr = (x['mjd'] + 2400000.5 - 2457389.) / 365.25; G = meas.gaia(round(x['ra'], 1), round(x['dec'], 1), .3); G = G[G[:, 6] < 1.4]; gr = G[:, 0] + G[:, 2] * yr / 3.6e6 / c; gd = G[:, 1] + G[:, 3] * yr / 3.6e6; R = []
    for s in t:
        d = np.hypot((gr - s[1]) * c, gd - s[2]) * 3600; k = np.argmin(d)
        if d[k] < 1 and np.sum(d < 4) == 1: R.append(((s[1] - gr[k]) * c * 3600, (s[2] - gd[k]) * 3600))
    R = np.array(R); k = np.ones(len(R), bool)
    for _ in range(6): m = R[k].mean(0); sd = np.maximum(1.4826 * np.median(abs(R[k] - np.median(R[k], 0)), 0), .01); k = (abs(R - m) < 3 * sd).all(1)
    m, sd = R[k].mean(0), R[k].std(0); fw = 1.1; ce = .42 * fw / x['sn'] * 1.15; j = x['mjd'] + 2400000.5
    return dict(image=f"ps1-{x['mjd']:.5f}-{x['filt']}", key=f"PS1 DR2 detection {x['detectID']}", jd_mid=j, site='F51', ra=x['ra'] - m[0] / 3600 / c, dec=x['dec'] - m[1] / 3600, sig=[float(np.hypot(max(ce, x['raErr']), .03))] * 2, cen_err=[max(ce, x['raErr'])] * 2, tie_err=(sd / k.sum() ** .5).tolist(), offset=m.tolist(), n_gaia=int(k.sum()), rms_gaia=sd.tolist(), snr=x['sn'], mag=x['mag'], mag_err=1.0857 / x['sn'], filt=x['filt'], utc=Time(j, format='jd').iso, catErr=[x['raErr'], x['decErr']])
with ThreadPoolExecutor(3) as ex: P = list(ex.map(one, H))
for p in P: print(p['image'], p['utc'], f"{p['ra']:.6f} {p['dec']:+.6f} err {p['sig'][0]:.3f} cat {p['catErr']} offset {p['offset'][0]:+.3f} {p['offset'][1]:+.3f} n {p['n_gaia']} rms {p['rms_gaia'][0]:.3f} mag {p['mag']:.2f}")
json.dump(P, open(sys.argv[2], 'w'), indent=0)
