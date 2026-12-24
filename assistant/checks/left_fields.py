"""Which survey fields has nobody claimed or finished? Reads the branches with git only."""
import collections, re, subprocess, sys
R = r'.\tess-moving-objects'; g = lambda *a: subprocess.run(['git', '-C', R, *a], capture_output=True, text=True, encoding='utf-8').stdout
F = [l.split('"')[0].split(',')[:5] + [l.split('"')[1][:1]] for l in g('show', 'origin/lead:FIELDS.csv').split('\n')[1:] if '"' in l]; got = collections.defaultdict(set)
for b in ('b', 'c', 'd', 'e'):
    for l in g('show', f'origin/survey-{b}:CLAIMS-{b.upper()}.csv').split('\n')[1:]:
        p = re.findall(r'\d+', l)[:3]
        if len(p) == 3: got[tuple(map(int, p))].add(b.upper())
    for m in re.findall(r's(\d{4})_(\d)_(\d)', g('ls-tree', '-r', '--name-only', f'origin/survey-{b}', f'results/part-{"b" if b in "bd" else "c"}')): got[tuple(map(int, m))].add(b)
for m in re.findall(r's(\d{4})_(\d)_(\d)', g('ls-tree', '-r', '--name-only', 'origin/lead', 'results')): got[tuple(map(int, m))].add('L')
for part in 'ABC':
    x = [f for f in F if f[1] == part]; left = [f for f in x if tuple(map(int, f[2:5])) not in got]; print(part, len(x), 'fields,', len(left), 'untouched:', ' '.join(f"{f[2]}.{f[3]}.{f[4]}(g{f[5]})" for f in left))
A = g('show', 'origin/lead:FIELDS_ALL.csv').split('\n'); print('FIELDS_ALL', len(A) - 2, 'rows;', A[0][:200]); print(A[1][:160])
print(g('grep', '-n', '-i', '-E', 'FIELDS_ALL|more fields|further fields|next fields', 'origin/lead', '--', 'PROTOCOL.md', 'STATUS.md', 'READY.md', 'BRIEF.md', 'FOLLOWUP.md', 'search/fields.py')[:1500])
