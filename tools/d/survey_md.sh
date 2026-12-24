#!/bin/bash
# puts the generated tables under the hand-written text of SURVEY-D.md (text in tools/d/survey_text.md)
cd /home/user/tess-moving-objects; python3 tools/d/summary.py > /dev/null; python3 tools/d/report.py > /tmp/rep.txt
python3 - <<'E'
import csv,json
t=open('tools/d/survey_text.md').read(); rep=open('/tmp/rep.txt').read(); tab=rep.split('\nTotals')[0]; tot='Totals'+rep.split('\nTotals')[1]
rows=list(csv.DictReader(open('results/part-d/peaks.csv'))); un=[r for r in rows if r['dir']=='fwd' and not r['field'].startswith('s0046') and 'MATCH' not in r['known'] and 'NEAR' not in r['known']]
u='| Field, range | x, y | vx, vy | delta | z | V | State |\n|---|---|---|---|---|---|---|\n'+'\n'.join(f"| {r['field']} {r['mode']} | {r['x']}, {r['y']} | {r['vx']}, {r['vy']} | {r['delta']} | {r['z']} | {r['V']} | {r['note'] or 'not looked at'} |" for r in un)
open('SURVEY-D.md','w').write(t.replace('@@FIELDS',tab.strip()).replace('@@TOTALS',tot.strip()).replace('@@PEAKS',u))
print(len(un),'peaks without a catalog match'); [print('NO NOTE',r['field'],r['mode'],r['x'],r['y'],r['z']) for r in un if not r['note']]
E
