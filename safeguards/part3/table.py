"""Builds the result table from the JSON files, between the marks in NOTES.md."""
import json, os, re
H = os.path.dirname(os.path.abspath(__file__)) + '/'; L = ['| object | sector | G1 | largest share of bins over 300 F | brightest moving source on a mapped track (median, in units of the peak) | G2 | G3 | G4 | not covered | verdict of these tests |', '|---|---|---|---|---|---|---|---|---|---|']
def rd(f): return json.load(open(H + f)) if os.path.exists(H + f) else None
for n in 'A20_S1 A20_S29 A18_S28 A18_S68 A8_S2 A8_S44 A14_S20 A14_S47 A15_S20 A15_S60 A15_S47'.split():
    a, b, l = rd(f'g12_{n}.json'), rd(f'g34_{n}.json'), rd(f'leave_{n}.json'); o, s = n.split('_S')
    if not a and not b: L.append(f'| {o} | {s} | not tested | | | not tested | not tested | not tested | all | not tested |'); continue
    m = a and a['brightest_median']; nc = (a['not_covered'] if a else ['G1']) + (b['not_covered'] if b else ['G3, G4']); g3 = b['G3'] if b else 'not tested'
    if g3 == 'flag': g3 = 'FLAG for hours only: ' + ', '.join(f"{r['name'].split(' (')[0]} {sum(c['hours_flagged'] for c in r['on_ccd'])} h" for r in b['bodies'] if r.get('G3_flag')) + (f"; flux without these hours {l['without']['flux']} +- {l['without']['err']}, with them {l['full']['flux']} +- {l['full']['err']}" if l else '')
    g2 = a['G2'] if a else 'not tested'
    if a and g2 in ('pass', 'fail'): g2 += ' (' + ', '.join(f"{k} {v['flux']} +- {v['err']}, S/N {v['sn']}" for k, v in a['own']['sides'].items()) + ')'
    if g2 == 'not testable': g2 = 'not testable (no output edge crossed)'
    v = 'incomplete' if not (a and b) else 'copy?' if a['G1'] == 'flag' or a['G2'] == 'fail' or b['G4'] == 'flag' else 'no copy found; G3 flag stands by the letter of the rule' if not nc and b['G3'] == 'flag' else 'no copy found' if not nc else 'no copy found, not all covered'
    L.append(f"| {o} | {s} | {a['G1'] if a else 'not tested'} | {a['largest_frac_above_300F']*100:.1f}% | {m['median_over_F']} +- {m['err_over_F']} (CCD {m['ccd']} {m['output']}, {m['orient']}) | {g2} | {g3} | {b['G4'] if b else 'not tested'} | {', '.join(nc) or 'none'} | {v} |" if a else f'| {o} | {s} | not tested | | | not tested | {g3} | {b["G4"]} | G1, G2 | incomplete |')
t = '\n'.join(L); s = open(H + 'NOTES.md').read(); s = re.sub(r'<!-- table -->.*<!-- end -->', lambda _: '<!-- table -->\n' + t + '\n<!-- end -->', s, flags=re.S); open(H + 'NOTES.md', 'w').write(s); print(t)
