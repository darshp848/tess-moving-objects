"""Control: 2022 OU15 (k4) through the same steps, blind from its TESS track: step 1 in the 12:08 ellipses of two g images, step 2 with my fit,
then (only after) the JPL places for comparison. p2_ctl.py"""
import sys, json, pickle, itertools, numpy as np, requests, p2_lib as L, p2_orb as O, p2_fit as Ft, p2_field as Fd, p2_meas
from astropy.time import Time
S, im = pickle.load(open('/root/work/fu13/k4.pkl', 'rb')); C = {}
for name in ('c4d_190606_085102', 'c4d_190609_061603', 'c4d_190601_090106'):
    i, mj, b, (ra, de) = [x for x in im if x[0][:17] == name][0]; a0, d0 = np.median(ra), np.median(de); V = np.cov(np.array([(ra - a0) * np.cos(np.radians(d0)), de - d0]) * 3600) + 4 * np.eye(2); w = np.sqrt(np.linalg.eigvalsh(V))
    try: F = Fd.Field(name, a0, d0, int(min(900, 3 * w[1] / L.PS + 60)))
    except Exception as e: print(name, 'not usable:', repr(e)[:100], flush=True); continue
    c = F.cands(V); print(name, b, 'axes %.1f x %.1f' % (w[1], w[0]), 'ccd', F.me[1][1], 'other nights', len(F.ot), 'step-1 passes in the 95%% ellipse: %d' % len(c), flush=True); C[name] = []
    for x in c:
        m = p2_meas.meas(name, x['ra'], x['dec']); print('    E %.1f N %.1f chi2 %.2f S/N %.1f other max %.1f width %.2f -> RA %.6f Dec %.6f MJD %.6f' % (x['dE'], x['dN'], x['chi2'], x['sn'], x['other_max'], x['fit']['width_ratio'], m['ra'], m['dec'], m['mjd']), flush=True); C[name].append(m)
best = None
for u, v in itertools.combinations(C, 2):
    if u[4:10] == v[4:10]: continue
    for a in C[u]:
        for q in C[v]:
            g = [[a['mjd'], float(a['ra']), a['dec'], .2, u], [q['mjd'], float(q['ra']), q['dec'], .2, v]]; F, y, ch, Cv = Ft.run(g, True, pkl='/root/work/fu13/k4.pkl', x=1204., name='s0013_1_3', sector=13); el = O.elements(y, Ft.T0)
            print('  pair', u, v, 'chi2 %.2f' % ch, {k: round(z, 3) for k, z in el.items()}, 'PASS' if ch < 13.3 and el['a'] > 0 else '', flush=True)
            if ch < 13.3 and (best is None or ch < best[0]): best = (ch, g, y, Cv, F)
def jpl(mjd):
    q = dict(format='text', COMMAND="'DES=2022 OU15;'", OBJ_DATA="'NO'", MAKE_EPHEM="'YES'", EPHEM_TYPE="'OBSERVER'", CENTER="'807@399'", TLIST=f"'{mjd + 2400000.5:.6f}'", QUANTITIES="'1'", ANG_FORMAT="'DEG'", CSV_FORMAT="'YES'", EXTRA_PREC="'YES'"); t = requests.get('https://ssd.jpl.nasa.gov/api/horizons.api', params=q, timeout=60).text; v = [x.strip() for x in t.split('$$SOE')[1].split('$$EOE')[0].strip().split(',')]; return float(v[3]), float(v[4])
print('--- truth from JPL Horizons (looked up only now) ---')
for name, cs in C.items():
    for m in cs: r, d = jpl(m['mjd']); print('  %s source minus JPL: E %.2f N %.2f arcsec' % (name, (float(m['ra']) - r) * np.cos(np.radians(d)) * 3600, (m['dec'] - d) * 3600))
if best:
    ch, g, y, Cv, F = best
    for mj in (58761.07, 59478.1, 59861.1, 57973.1):
        (ra, de, V), = O.predict(F, y, Cv, [mj]); r, d = jpl(mj); w = np.sqrt(np.linalg.eigvalsh(V)); print('  MJD %.1f: my prediction from TESS + two nights minus JPL: E %.1f N %.1f arcsec (my 1 sigma axes %.1f x %.1f)' % (mj, (ra - r) * np.cos(np.radians(d)) * 3600, (de - d) * 3600, w[1], w[0]))
