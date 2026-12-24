"""mkmd.py: tables of m_pairE.md from the result files."""
import json, os
D = '/home/user/pairE_data/'; J = lambda f: json.load(open(D + f)) if os.path.exists(D + f) else {}
R3, R13 = J('regions3.json'), J('regions13.json'); OFF = dict(r=.18, z=.32, i=.29, g=-.6); REL = dict(g=.6, r=0., i=-.2, z=-.3)
G = ['c4d_170415_075803', 'c4d_170604_102648', 'c4d_170605_052657', 'c4d_170703_095434', 'c4d_170808_014010', 'c4d_191107_012713', 'c4d_201125_012857', 'c4d_210922_040702', 'c4d_211119_004953']
def row(k, v, reg, star=True):
    f = reg[k]['filt']; b = lambda m: float(m) + REL[f] + .2; inj = '; '.join('%.1f: %.0f%%' % (b(m), 100 * a / n) for m, (a, n) in v['injected'].items()); ok = [b(m) + OFF[f] for m, (a, n) in v['injected'].items() if a >= .8 * n]
    good = []
    for m, (a, n) in v['injected'].items():
        if a >= .8 * n: good.append(b(m) + OFF[f])
        else: break
    s = reg[k]['sig']; h = v.get('shifted_main', v['shifted']); return '| %s | %s | %.1f x %.1f | %.2f | %d | %d | %d of %d | %s | %s |' % (k, f, *s, v['limit'], len(v['inside']), sum(not q['why'] for q in v['inside']), *h, inj, ('V %.1f' % max(good)) if good else 'none at 80%')
H = '| exposure | band | sigma, arcsec | limit | sources in region | passing | shifted regions passing | planted stars found (band magnitude: share) | excluded at 80% or more |\n|---|---|---|---|---|---|---|---|---|'
print('NARROW\n' + H)
for g in G:
    for k, v in J(f'res3_{g}.json').items(): print(row(k, v, R3))
print('WIDE\n' + H)
for g in G:
    for k, v in J(f'res6_{g}.json').items(): print(row(k, v, R13))
print('BROAD')
for t in ('res4_', 'res7_'):
    for k in R13:
        v = J(f'{t}{k}.json')
        if v: print(t, k, 'limits', {a[:4]: round(b, 1) for a, b in v['limits'].items()}, 'in region', len(v['inside']), 'passing', sum(not q['why'] for q in v['inside']), 'shifted', v['shifted'], 'masked %.0f%%' % (100 * v['masked']), v['injected'])
