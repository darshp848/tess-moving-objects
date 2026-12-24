"""5 May 2018 moved by the star shift measured 13 to 20 pixels from the chip sides (0.084 arcsec north): comparison only."""
from A32_orbit import *
O = json.load(open('orbit.json')); M = json.load(open('meas.json')); D = json.load(open('final.json')); J0 = 2458890.5; X0 = np.array(O['reported plus 5 May 2018']['state']); x = 'c4d_180505_025518'
def row(i): m = M[i]; return (m['mjd_mid'], m['ra'], m['dec'] + (.084 / 3600 if i == x else 0), *D['err'][i])
F = fit([row(i) for i in D['kept']], J0, X0); print('kept -> corrected 2018', miss(F, *row(x)))
S = D['sets']['reported plus 5 May 2018']; F = fit([row(i) for i in S], J0, X0); e, s = ele(F, J0); f = {str(a[0]): miss(F, Time(a[2]).mjd, a[3], a[4], SA, SA) for a in AS}
print('chi2', F.chi2, F.dof, F.p, e['a'], s['a'], e['e']); print([(k, q['dE'], q['dN'], q['pred_major'], q['sigma']) for k, q in f.items()])
O['comparison kept plus 5 May 2018 with the chip-side shift taken out'] = dict(shift_north_arcsec=.084, chi2=F.chi2, dof=F.dof, p=F.p, elements=e, sigma=s, res={i: [float(a), float(b)] for i, a, b in zip(S, F.rE, F.rN)}, forecast=f); json.dump(O, open('orbit.json', 'w'), indent=1)
