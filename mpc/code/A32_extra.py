"""Known object again; forecast along and across the error ellipse; comparison fit of kept places plus Astra's unflagged later places."""
from A32_orbit import *
O = json.load(open('orbit.json')); M = json.load(open('meas.json')); D = json.load(open('final.json')); J0 = 2458890.5
row = lambda i: (M[i]['mjd_mid'], M[i]['ra'], M[i]['dec'], *D['err'][i])
for n in ('reported', 'reported without 12 July 2019', 'reported plus 5 May 2018'):
    for k, q in O[n]['forecast'].items():
        p = np.radians(q['pred_pa']); a = q['dE'] * np.sin(p) + q['dN'] * np.cos(p); b = q['dE'] * np.cos(p) - q['dN'] * np.sin(p); q['along'] = round(a, 3); q['across'] = round(b, 3)
        if k in ('968645', '1094157', '1275896', '1277052', '1378671', '1379134'): print(n, k, 'along', q['along'], '1s', q['pred_major'], 'across', q['across'], '1s', q['pred_minor'])
later = [(Time(a[2]).mjd, a[3], a[4], SA, SA) for a in AS if not a[6]]
for nm, S in (('kept', D['kept']), ('kept plus 5 May 2018', D['sets']['reported plus 5 May 2018'])):
    F = fit([row(i) for i in S] + later, J0, np.array(O['reported plus 5 May 2018']['state'])); e, s = ele(F, J0); print(nm, '+ later: chi2 %.1f dof %d p %.3f' % (F.chi2, F.dof, F.p), {k: (round(float(e[k]), 4), round(s[k], 4)) for k in e}); print('  res', [(i[4:10] if isinstance(i, str) else i, round(float(x), 3), round(float(y), 3)) for i, x, y in zip(S + [a[0] for a in AS if not a[6]], F.rE, F.rN)])
    O['comparison ' + nm + ' + later places of the other session'] = dict(chi2=F.chi2, dof=F.dof, p=F.p, elements=e, sigma=s, assumed_error=SA, res=[[str(i), float(x), float(y)] for i, x, y in zip(S + [a[0] for a in AS if not a[6]], F.rE, F.rN)], miss_5_may_2018=miss(F, *row('c4d_180505_025518')), miss_29_jan_z=miss(F, *row('c4d_190129_090510'))); print('  2018', O['comparison ' + nm + ' + later places of the other session']['miss_5_may_2018'])
for k in range(4):
    try:
        cmd = 'DES=2008 KV42;'; H = hz(cmd, [M[i]['mjd_mid'] for i in D['kept']], '1,20'); F = fit([(M[i]['mjd_mid'], float(h[3]), float(h[4]), *D['err'][i]) for i, h in zip(D['kept'], H)], J0); V = hz(cmd, [J0 - 2400000.5], extra=dict(EPHEM_TYPE="'ELEMENTS'", CENTER="'500@10'", TIME_TYPE="'TDB'", REF_PLANE="'ECLIPTIC'", OUT_UNITS="'AU-D'")); e = orb.elements(F.X, J0); O['known ' + cmd] = dict(delta=float(H[0][5]), chi2=F.chi2, max_res=float(max(abs(np.r_[F.rE, F.rN]))), a=e['a'], a_jpl=float(V[0][11]), e=e['e'], e_jpl=float(V[0][2]), i=e['i'], i_jpl=float(V[0][4])); print(O['known ' + cmd]); break
    except Exception as x: print(repr(x)[:80]); import time; time.sleep(5)
json.dump(O, open('orbit.json', 'w'), indent=1)
