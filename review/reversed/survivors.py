"""Table of every fast-range forward peak at z >= 7.5 without a known object, all branches (collect.py ... all; peakrows.py).

  python review/reversed/survivors.py      -> fast_peaks_7.5.csv
Follow-up state: results/OBJECTS.md on lead (14:38 UTC; section A: its status, B: known, C: open, D: rejected), then
SUMMARY-FABLE.md (fable-followup), SUMMARY-G.md (fable-followup-2), STATUS.md (lead) and REVIEW-S11-FABLE.md (fable-s11) by hand below.
"""
import json, re, csv, glob, numpy as np
from pathlib import Path
HERE = Path(__file__).resolve().parent; W = Path('/home/user/work-r/reversed')
P = [p for p in json.load(open(W / 'peaks_all.json')) if p['mode'] == 'fast' and p['dir'] == 'fwd' and p['good'] and p['z'] >= 7.5 and not p['is_known']]
R = {(r['field'], r['x'], r['y']): r for f in glob.glob(str(W / 'rows?.json')) for r in json.load(open(f))}
OBJ = []; sec = None
for l in open(W / 'json2' / 'OBJECTS.md'):
    m = re.match(r'\| ([ABCD])\d+ \| S(\d+) (\d)-(\d) (fast|slow) \(([\d.]+), ([\d.]+)\)[^|]*\|([^|]*)\|([^|]*)\|([^|]*)', l)
    if m: OBJ.append((m[1], f's{int(m[2]):04}_{m[3]}_{m[4]}', m[5], float(m[6]), float(m[7]), [m[8].strip(), m[9].strip(), m[10].strip()]))
HAND = {('s0030_1_3', 794, 1341): 'known (GCT0088, SkyDex; SUMMARY-G)', ('s0017_1_4', 1315, 548): 'linked (ZTF stack of one season; SUMMARY-G)', ('s0007_1_3', 1910, 1125): 'known, very probably (2026 EH139; SUMMARY-FABLE)',
        ('s0011_1_4', 973, 1832): 'linked (S11 and S37); review on fable-s11: undecided, not confirmed', ('s0002_1_3', 1545, 1356): 'linked (S2, S43, S44; STATUS lead)', ('s0019_1_2', 848, 803): 'linked (three sectors; STATUS lead)',
        ('s0006_1_4', 960, 1072): 'confirmed (STATUS lead)', ('s0019_1_1', 1840, 1507): 'none (one sector; ZTF does not decide)', ('s0003_1_3', 315, 432): 'not seen (DECam, worker C)', ('s0037_1_2', 375, 1525): 'linked (second sector of the S11 1-4 object; same caveat)'}


def state(p):
    for (f, x, y), s in HAND.items():
        if p['field'] == f and abs(p['x'] - x) < 3 and abs(p['y'] - y) < 3: return s
    for sec, f, mode, x, y, c in OBJ:
        if f == p['field'] and mode == 'fast' and abs(p['x'] - x) < 3 and abs(p['y'] - y) < 3:
            if sec == 'A': return ('confirmed' if 'confirmed' in c[0] else 'linked') + f' ({c[0]})'
            if sec == 'B': return f'known ({c[1]}; {c[2]})'
            if sec == 'C': return 'none (open: ' + c[1][:70] + ')'
            if sec == 'D': return ('not seen' if 'ot seen' in c[1] else 'none') + ' (rejected: ' + c[1][:70] + ')'
    return 'none'


NOTES = [(Path(f).name.split('__')[0], l) for f in sorted(glob.glob(str(W / 'json2' / 'status' / '*STATUS-*.md')) + glob.glob(str(W / 'json2' / 'status' / '*notes.json'))) for l in open(f)]


def note(p):
    """First line of a worker's STATUS-<X>.md or notes.json that carries this peak's x and y (text only; tables of bare numbers are skipped)."""
    sec, cam, ccd = int(p['field'][1:5]), p['field'][6], p['field'][8]; best = ''
    for xs, ys in {(f"{p['x']:.1f}", f"{p['y']:.1f}"), (f"{p['x']:.0f}", f"{p['y']:.0f}"), (str(int(p['x'])), str(int(p['y'])))}:
        pat = re.compile(rf"(?<![\d.]){re.escape(xs)}\D{{1,8}}{re.escape(ys)}(?![\d.])")
        for br, l in NOTES:
            if pat.search(l) and (f'S{sec} {cam}-{ccd}' in l or p['field'] in l or f'{sec:04}_{cam}_{ccd}' in l) and sum(c.isalpha() for c in l) > 60:
                t = re.sub(r'\s+', ' ', re.sub(r'[|*`]', ' ', l)).strip()
                if len(t) > len(best): best = f'{br}: {t}'
    return best[:260]


rows = []
for p in sorted(P, key=lambda p: (p['field'], -p['z'])):
    s = np.array(p['seg']); w = np.array(p['segd']); n = s * np.sqrt(w); r = R.get((p['field'], round(p['x'], 1), round(p['y'], 1)), {})
    rows.append(dict(field=p['field'], x=round(p['x'], 1), y=round(p['y'], 1), speed=round(float(np.hypot(p['vx'], p['vy'])), 1), z=round(p['z'], 1), dose=r.get('dose', ''), dose_shifted=r.get('dose_shift', ''), bright_asteroid_within_3px=r.get('bright', 'not computed') if r else 'not computed',
                     strongest_segment_share=round(float(n.max() / max(n.sum(), 1e-3)), 2), D_tool_run=int(p['dtool'] is not None), state=state(p), worker_note=note(p)))
w = csv.DictWriter(open(HERE / 'fast_peaks_7.5.csv', 'w', newline=''), list(rows[0])); w.writeheader(); w.writerows(rows)
import collections
print(len(rows), 'rows;', sum(r['dose'] != '' for r in rows), 'with asteroid numbers')
c = collections.Counter(r['state'].split(' ')[0].rstrip(',') for r in rows); print(dict(c))
b = [r for r in rows if r['bright_asteroid_within_3px'] not in ('', 'not computed')]; print('bright asteroid within 3 px:', len(b), 'of', sum(r['dose'] != '' for r in rows))
for lo, hi in ((7.5, 9), (9, 15), (15, 99)):
    q = [r for r in rows if lo <= r['z'] < hi]; print(f'z {lo} to {hi}: {len(q)} rows;', dict(collections.Counter(r['state'].split(' ')[0].rstrip(',') for r in q)), '| with bright asteroid', sum(r in b for r in q), '| 14 px/day and more', sum(r['speed'] >= 14 for r in q))
for r in rows:
    if r['z'] >= 9: print('  ', r['field'], r['x'], r['y'], r['speed'], r['z'], r['dose'], r['dose_shifted'], '|', r['bright_asteroid_within_3px'], '|', r['strongest_segment_share'], '|', r['state'][:110], '|', r['worker_note'][:150])
