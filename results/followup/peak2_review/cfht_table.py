import numpy as np, json
exec(open('cfht_diff.py').read().split("res = {}")[0].replace("for o, b in B.items(): b['fw'] = fwhm(b); log(o, b['filt'], 'second-moment FWHM arcsec', round(b['fw'], 2))", ""))
A = {x['exp']: x for x in json.load(open('cfht_astrometry.json'))}
def ap(b, ra, de, rad=0.75):
    """aperture S/N and mag at a sky place in exposure b; pixels below -10 sigma (bad columns) are left out"""
    dE, dN = cfht.tan(ra, de, b['ra'], b['de']); x = b['A'][0][0] * dE + b['A'][0][1] * dN + b['A'][0][2]; y = b['A'][1][0] * dE + b['A'][1][1] * dN + b['A'][1][2]
    d = b['d']; yy, xx = np.mgrid[int(y) - 30:int(y) + 31, int(x) - 30:int(x) + 31]; r = np.hypot(xx - x, yy - y) * 0.187; c = d[yy, xx]
    ann = (r > 3) & (r < 5.5); sky = np.median(c[ann]); sg = 1.4826 * np.median(np.abs(c[ann] - sky)); good = c > sky - 10 * sg; m = (r <= rad) & good
    fl = (c[m] - sky).sum(); err = sg * np.sqrt(m.sum()); zp = b['zp'] + b['k'] * (b['airmass'] - 1)
    return fl / err, (-2.5 * np.log10(fl / b['expt']) + zp if fl > 0 else None), int(((r <= rad) & ~good).sum())
rows = []
for o in ['1118978', '1118979', '1119092', '1119093', '1119094', '1119102', '1119104']:
    b = B[o]; a = A[o]; s, m, nb = ap(b, a['ra'], a['dec']); night = int(b['jd'] - 0.5); oth = []
    for p, bp in B.items():
        if int(bp['jd'] - 0.5) != night: s2, m2, nb2 = ap(bp, a['ra'], a['dec']); oth.append((p, bp['filt'][0], round(float(s2), 1), nb2))
    rows.append(dict(exp=o, filt=b['filt'][0], jd=b['jd'], dE=a['dE'], dN=a['dN'], sn=float(s), mag_ap075=m, bad_pixels=nb, same_sky_other_night=oth))
    print(o, b['filt'][0], f"jd {b['jd']:.5f} offset from prediction E {a['dE']:+.2f} N {a['dN']:+.2f}  S/N {s:.1f} mag(0.75\" aperture, no correction) {m:.2f} bad px {nb} | same sky place, other night (exp, filter, S/N, bad px): {oth}")
json.dump(rows, open('cfht_table.json', 'w'), indent=1)
