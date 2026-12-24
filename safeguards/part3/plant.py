"""Known answer: a made-up peak that is the copied / mirrored place of a real asteroid on another CCD. Sector 1, 196 Philomela on CCD 3."""
import sys; sys.argv = ['x', 'A20_S1']
from g34 import *; import g12
AST = '196 Philomela (A879 JA)'; CA = 3; e = E[[n for n, _ in bod].index(AST)]; xy = W[CA].all_world2pix(e[:, 1:3], 0); B = g12.band('PLANT', CA); t = B['t']; A = lambda t: np.stack([np.interp(t, e[:, 0], xy[:, i]) for i in (0, 1)], -1)
q = A(t); f = g12.box(B, q[:, 0], q[:, 1], np.zeros(len(t), bool)); FA = float(np.nanmedian(f)); print('asteroid flux', FA, 'covered', np.isfinite(f).mean(), 'V', np.nanmean(e[:, 3]))
out = dict(asteroid=AST, ccd=CA, flux=FA, V=float(np.nanmean(e[:, 3])), tests=[])
for ori in ('copied', 'mirrored'):
    for dy in (0, 25):
        def path(tt): a = A(tt); return np.stack([mapped(a[:, 0], 0, ori), a[:, 1] + dy], -1)
        T = g12.g1(path, 2, FA / 1000, {CA: B}); J = {r['name']: r for r in judge(path)}[AST]; fl = [(r['output'], r['orient'], r['frac_above_300F'], r['median_over_F'], r['best_day_over_F'], r['coverage']) for r in T if r['status'] == 'flag']
        r = dict(orient=ori, row_shift=dy, G1_flagged_tracks=fl, G3_flag=J['G3_flag'], G3_closest_px=J['on_ccd'][0]['closest_px'], expected='flag' if dy == 0 else 'no flag'); r['ok'] = (bool(fl) and r['G3_flag']) if dy == 0 else (not fl and not r['G3_flag']); out['tests'].append(r); print(json.dumps(r))
out['ok'] = all(r['ok'] for r in out['tests']); (HERE / 'plant_s1.json').write_text(json.dumps(out, indent=1)); print('known answer', out['ok'])
