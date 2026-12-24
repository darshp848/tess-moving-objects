"""Turns passing one-night Pan-STARRS stacks into positions, and looks for anything fixed at those places. python ps1pos.py s17|p4 NIGHTS.json POSITIONS.json"""
import sys, json, io, numpy as np, night, ls1
from astropy.time import Time
nm, f, out = sys.argv[1:4]; R0 = '../../results/archive/'
if nm == 's17': night.setup(R0 + 's17_orbit5.json', dict(g=22.87, r=21.94, i=21.55, z=21.35), 23.5 * 22.55)
else: night.setup(R0 + 'peak4_orbit.json', dict(g=22.95, r=22.35, i=22.1, z=21.95), 35.34 * 34.5, box=9.)
P = []
for r in json.load(open(f)):
    if 'sn' not in r or r['sn'] < 5 or r['chi2'] > 5.99: continue
    w = abs(r['width_ratio'] - 1) < (.4 if r['sn'] < 8 else .3); a, d, C, dm = night.place(r['jd_mid'], 'F51'); ra, de = (float(v) for v in night.tan(a, d, r['dE'], r['dN'])); c = np.cos(np.radians(de)); near = {}
    for k in ('stack', 'mean'):
        cols = '[raStack,decStack,gPSFMag,rPSFMag,iPSFMag,primaryDetection]' if k == 'stack' else '[raMean,decMean,nDetections,rMeanPSFMag,iMeanPSFMag]'; t = ls1.get(f'https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/{k}.csv', dict(ra=f'{ra:.6f}', dec=f'{de:.6f}', radius=.004, columns=cols)).text; A = np.genfromtxt(io.StringIO(t), delimiter=',', skip_header=1, ndmin=2); A = A if A.size else np.zeros((0, 6)); s = np.hypot((A[:, 0] - ra) * c, A[:, 1] - de) * 3600; j = np.argsort(s)[:1]; near[k] = [round(float(s[j[0]]), 2), [None if not np.isfinite(v) else float(v) for v in A[j[0], 2:]]] if len(j) else None
    m = {'g': 22.87, 'r': 21.94, 'i': 21.55, 'z': 21.35} if nm == 's17' else {'g': 22.95, 'r': 22.35, 'i': 22.1, 'z': 21.95}; fl = r['filt'] if len(r['filt']) == 1 else 'r'; mag = m[fl] + dm - 2.5 * np.log10(r['rel_flux'])
    P.append(dict(image='ps1-night-%s-%s' % (r['night'], r['filt']), images=r['images'], key='one-night stack of %d Pan-STARRS warps' % r['n_used'], jd_mid=r['jd_mid'], utc=Time(r['jd_mid'], format='jd').iso, site='F51', ra=ra, dec=de, sig=[float(np.hypot(max(v, .42 * r['fwhm'] / r['sn'] * .8), .02)) for v in r['inj'][:2]], cen_err=r['inj'][:2], snr=r['sn'], expected=r['expected'], mag=float(mag), mag_err=1.0857 / r['sn'], filt=fl, width=r['width_ratio'], width_ok=bool(w), dE=r['dE'], dN=r['dN'], chi2=r['chi2'], control_pass=r['control_pass'], fixed_near=near, use=bool(w)))
    print(r['night'], P[-1]['utc'][:19], r['filt'], f"{ra:.6f} {de:+.6f} +- {P[-1]['sig'][0]:.3f} {P[-1]['sig'][1]:.3f} S/N {r['sn']:.1f} mag {mag:.2f} width {r['width_ratio']:.2f} {'ok' if w else 'WIDTH FAILS'} fixed: stack {near['stack']} mean {near['mean']}")
json.dump(P, open(out, 'w'), indent=0)
