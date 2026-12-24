"""Write SURVEY-H.md from the result files and tools/h/survey_text.md.  python tools/h/make_survey.py AREA_SQDEG"""
import re, sys, json, csv, math, statistics as st
from datetime import datetime, timezone
from pathlib import Path
R = Path(__file__).resolve().parents[2]; S = (R / 'STATUS-H.md').read_text(); C = [l.split(',') for l in (R / 'CLAIMS-H.csv').read_text().splitlines()[1:]]
sec = lambda a, b: S.split(a, 1)[1].split(b, 1)[0].strip()
A = json.loads  # noqa
part = {}
for c in C:
    n = 's{:04}_{}_{}'.format(*map(int, c[:3]))
    for p in ('part-a', 'part-epoch2'):
        if (R / f'results/{p}/{n}_slow.json').exists(): part[n] = p
pk = list(csv.DictReader(open(R / 'results/part-a/peaks_h.csv'))); un = [p for p in pk if p['dir'] == 'fwd' and not p['known']]; kn = [p for p in pk if p['dir'] == 'fwd' and p['known']]; rv = [p for p in pk if p['dir'] == 'rev']
cnt = lambda P, m, z=7.5: sum(p['mode'] == m and float(p['z']) >= z for p in P)
T = (R / 'tools/h/survey_text.md').read_text()
tab = '| Range | Forward, known object | Forward, no match | Reversed | same at z >= 8: known / no match / reversed |\n|---|---|---|---|---|\n' + '\n'.join(f"| {t} px/day | {cnt(kn, m)} | {cnt(un, m)} | {cnt(rv, m)} | {cnt(kn, m, 8)} / {cnt(un, m, 8)} / {cnt(rv, m, 8)} |" for m, t in (('fast', '6 to 18'), ('slow', '1 to 6')))
f = dict(TIME=f'{datetime.now(timezone.utc):%H:%M}', NDONE=str(len(part)), NA=str(sum(p == 'part-a' for p in part.values())), N2=str(sum(p != 'part-a' for p in part.values())), AREA=sys.argv[1] if len(sys.argv) > 1 else '?', TAB=tab,
         FIELDS=sec('## Fields', '## Forward peaks, z >= 7.5, no known'), UN=sec('vetting step.', '## Forward peaks that match'), KN=sec('## Forward peaks that match a known object', '## Reversed peaks'), REV=sec('## Reversed peaks, z >= 7.5', '## Known objects in'), KO=S.split('on the CCD for more than 20 days', 1)[1].strip())
for k, v in f.items(): T = T.replace('{{' + k + '}}', v)
(R / 'SURVEY-H.md').write_text(T); print(len(T.split()), 'words;', re.findall(r'\{\{\w+\}\}', T), f['TAB'])
