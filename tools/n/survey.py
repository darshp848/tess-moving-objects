"""Worker N: write SURVEY-N.md from the result files, tools/n/notes.json, tools/n/survey_head.md and tools/n/survey_tail.md.
usage (from the code worktree, venv python): python /path/tools/n/survey.py [DRAFT|FINAL]"""
import csv, datetime as dt, json, sys, numpy as np
from pathlib import Path
sys.path.insert(0, '.'); R = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(R / 'tools/n'))
from search.load import get_wcs
import importlib.util
NOTES = json.loads((R / 'tools/n/notes.json').read_text()); REF = dict(fast=[(21.99, 27.62), (22.06, 32.62), (22.06, 33.48)], slow=[(21.38, 15.35), (21.79, 26.14), (21.85, 32.63)])
ZS = ('6.5', '7', '7.5', '8', '9'); C = [tuple(map(int, r[:3])) for r in list(csv.reader(open(R / 'CLAIMS-N.csv')))[1:]]
sky = {(r['field'], r['range'], r['x'], r['y']): r for r in csv.DictReader(open(R / 'results/part-c/peaks_n.csv'))}

def area(w):
    """Solid angle of the 2048 x 2048 pixels, sq deg, on a 17 x 17 grid of corners; and the unit vectors of a 64 x 64 grid."""
    e = np.linspace(-.5, 2047.5, 17); X, Y = np.meshgrid(e, e); r = np.radians(w.all_pix2world(np.c_[X.ravel(), Y.ravel()], 0)); u = np.c_[np.cos(r[:, 1]) * np.cos(r[:, 0]), np.cos(r[:, 1]) * np.sin(r[:, 0]), np.sin(r[:, 1])].reshape(17, 17, 3)
    return float(np.linalg.norm(np.cross(u[1:, 1:] - u[:-1, :-1], u[1:, :-1] - u[:-1, 1:]), axis=2).sum() / 2 * np.degrees(1) ** 2)
def inside(w0, w):
    g = np.arange(16, 2048, 32.); X, Y = np.meshgrid(g, g); s = w0.all_pix2world(np.c_[X.ravel(), Y.ravel()], 0)
    from astropy.coordinates import SkyCoord
    c = SkyCoord(s[:, 0], s[:, 1], unit='deg'); ok = SkyCoord(*w.all_pix2world([[1023.5, 1023.5]], 0)[0], unit='deg').separation(c).deg < 12; p = np.full((len(s), 2), -1.)
    if ok.any(): p[ok] = w.all_world2pix(s[ok], 0, quiet=True)
    return ((p > -.5) & (p < 2047.5)).all(1)

rows = {'part-c': [], 'part-epoch2': []}; T = {}; unk = []; kn = []; rev = []; W = []; miss = []; done = set(); alone = []
for k in C:
    n = f's{k[0]:04}_{k[1]}_{k[2]}'; Q = next((p for p in ('part-c', 'part-b', 'part-epoch2') if any((R / 'results' / p / (n + s + '.json')).exists() for s in ('', '_slow'))), None); P = 'part-c' if Q == 'part-b' else Q
    if not P: alone.append(f'S{k[0]} {k[1]}-{k[2]}'); continue
    w = get_wcs(json.load(open(f'data/small/{n}/meta.json'))); W.append((P, n, w)); L = f'S{k[0]} {k[1]}-{k[2]}' + (' (part B)' if Q == 'part-b' else '')
    for m, s in (('fast', ''), ('slow', '_slow')):
        f = R / 'results' / Q / (n + s + '.json')
        if not f.exists(): continue
        r = json.loads(f.read_text()); c = r['count']; b = r['depth']['by_rate']; done.add((P, n, m)); v = [a + 2.5 * np.log10(x[2] / q) for x, (a, q) in zip(b, REF[m])]
        K = [o for o in r['known_in_range'] if o['on_chip'][1] - o['on_chip'][0] > 14 and o['V'] < 22]; got = sum((o['z'] or 0) >= 7.5 for o in K)
        miss += [f"| {L} | {m} | {o['name']} | {o['V']:.1f} | {o['rate']:.1f} | {o['r']:.1f} | {'%.1f' % o['z'] if o['z'] else 'no peak'} |" for o in K if (o['z'] or 0) < 7.5]
        rows[P].append(f"| {L} | {m} | " + ' | '.join(f"{c['fwd'][z]}:{c['rev'][z]}" for z in ZS) + f" | {' / '.join(f'{x[2]:.0f}' for x in b)} | {' / '.join(f'{x:.1f}' for x in v)} | {got} of {len(K)} | {'yes' if r['noisy'] else 'no'} |")
        t = T.setdefault((P, m), dict(n=0, c=np.zeros((2, len(ZS)), int), v=[], g=0, k=0)); t['n'] += 1; t['c'] += [[c[d][z] for z in ZS] for d in ('fwd', 'rev')]; t['g'] += got; t['k'] += len(K)
        if len(v) == 3: t['v'].append(v)
        for d in ('fwd', 'rev'):
            for h in r['peaks'][d]:
                if not h['good'] or h['z'] < 7.5: continue
                key = f"{n}_{m}_{d}_{h['x']:.0f}_{h['y']:.0f}"; e = sky.get((n, m, str(round(h['x'], 1)), str(round(h['y'], 1))), {}); name = ', '.join(q['name'] for q in h.get('known') or [])
                line = f"| {L} | {m} | {h['x']:.1f}, {h['y']:.1f} | {r['tref']:.3f} | " + ('' if d == 'rev' else f"{e.get('ra', '')} {e.get('dec', '')} | ") + f"{h['vx']:.2f}, {h['vy']:.2f} | {np.hypot(h['vx'], h['vy']):.1f} | {h['delta']:.1f} | {h['z']:.1f} | {(h.get('vet') or {}).get('V', 0):.1f} | {(h.get('vet') or {}).get('shape', 0):.2f} | "
                (rev if d == 'rev' else kn if name else unk).append((-h['z'], line + (name if name and d == 'fwd' else NOTES.get(key, '')) + ' |'))
now = dt.datetime.now(dt.timezone.utc); head = 'DRAFT, made while the survey runs.' if sys.argv[1:] != ['FINAL'] else 'Final version.'
A = {p: [area(w) for q, n, w in W if q == p] for p in rows}; seen = 0.; prev = []
for p, n, w in W:
    if p != 'part-c': continue
    a = area(w); d = np.zeros(4096, bool)
    for q in prev: d |= inside(w, q)
    seen += a * (1 - d.mean()); prev.append(w)
tot = lambda p: [f"**{'6 to 18' if m == 'fast' else '1 to 6'} px/day, {t['n']} field{'s' * (t['n'] > 1)}:** " + ', '.join(f"{a}:{b} at {z}" for a, b, z in zip(*t['c'], ZS)) + '. ' + (f"Median 50% limits {' / '.join(f'{x:.2f}' for x in np.median(t['v'], axis=0))}. " if t['v'] else '') + f"Known objects found {t['g']} of {t['k']}." for (q, m), t in T.items() if q == p]
H = '| Field | Range | 6.5 | 7 | 7.5 | 8 | 9 | S/N at V 20.5 | 50% limit, V | Known | Noisy |\n|---|---|---|---|---|---|---|---|---|---|---|'
PH = '| Field | Range | x, y | BTJD | RA, Dec (deg) | vx, vy | px/day | delta au | z | V | shape | {} |\n|---|---|---|---|---|---|---|---|---|---|---|---|'
o = ['# SURVEY, worker N', '', f'Written {now:%H:%M} UTC, 24 December 2026. {head}', '', (R / 'tools/n/survey_head.md').read_text().strip(), '', '## Fields done', '',
     f"**{len(A['part-c'])} CCD-sectors of `FIELDS.csv` (part C, and S32 1-1 of part B), {sum(A['part-c']):.0f} square degrees** summed over sectors, {seen:.0f} square degrees of different sky (from the pointing in the images). Another {len(A['part-epoch2'])} second-epoch fields, {sum(A['part-epoch2']):.0f} square degrees, are counted apart, because they were chosen for peaks already seen.", '',
     'Counts are forward:reversed after cuts. "S/N at V 20.5" is the median S/N of planted objects of V 20.5 in three speed groups (6 to 10, 10 to 14, 14 to 18 px/day; slow: 1 to 2.7, 2.7 to 4.3, 4.3 to 6). "50% limit" is the V at which half of the planted objects are found: the full blind test of Sector 22 camera 1 CCD 4 scaled by that S/N. It is an estimate, not a blind test in each field. "Known" counts listed objects brighter than V 22 that were on the CCD for more than 14 days, and how many came out at z 7.5 or more.', '',
     H, *rows['part-c'], ''] + sum([[x, ''] for x in tot('part-c')], []) + ['### Second-epoch fields', '', H, *rows['part-epoch2'], ''] + sum([[x, ''] for x in tot('part-epoch2')], [])
o += ['## Forward peaks with z of 7.5 or more and no known object in the pipeline\'s own list', '', 'Each is a peak from one sector unless the note says more. V assumes V - T = 0.65. RA and Dec are J2000 at the BTJD given.', '', PH.format('Note'), *[l for _, l in sorted(unk)], '',
      '## Known objects found blind', '', PH.format('Object'), *[l for _, l in sorted(kn)], '', '## Listed objects brighter than V 22 that were missed', '', *(['| Field | Range | Object | V | px/day | r au | z of the nearest peak |', '|---|---|---|---|---|---|---|', *miss] if miss else ['None.']), '',
      '## Reversed peaks with z of 7.5 or more', '', *(['| Field | Range | x, y | BTJD | vx, vy | px/day | delta au | z | V | shape | Note |', '|---|---|---|---|---|---|---|---|---|---|---|', *[l for _, l in sorted(rev)]] if rev else ['None.']), '', '## Claimed but not finished', '', (', '.join(alone) or 'None') + '.', '', (R / 'tools/n/survey_tail.md').read_text().strip(), '']
(R / 'SURVEY-N.md').write_text('\n'.join(o)); print(f"{len(done)} result files, area {A}, different sky {seen:.0f}; not finished: {alone}")
