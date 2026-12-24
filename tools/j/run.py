"""Worker J's runner: claim a field, push the claim, run the unchanged pipeline (worktree at the READY commit), push results.
python tools/j/run.py [n_fields]. Order: part A by group, last to first inside the group; then a hand-written extra list."""
import csv, json, re, subprocess as sp, sys, shutil, time, fcntl
from datetime import datetime, timezone
from pathlib import Path
R = Path('/home/user/tess-moving-objects'); W = Path('/home/user/run'); PY = '/home/user/venv/bin/python'
END = datetime(2026, 12, 24, 18, 15, tzinfo=timezone.utc)
MSG = '\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01T1ZLNC2MPBQUf4G5ygXxkw'
now = lambda: datetime.now(timezone.utc)
def git(*a, ok=True): return sp.run(['git', '-C', str(R), *a], capture_output=True, text=True, check=ok).stdout
def push(paths, msg):
    with open('/home/user/git.lock', 'w') as l:
        fcntl.flock(l, fcntl.LOCK_EX); git('add', *paths); git('commit', '-m', msg + MSG, '--', *paths, ok=False)
        for i in range(5):
            if sp.run(['git', '-C', str(R), 'push', '-q', 'origin', 'survey-j']).returncode == 0: return
            time.sleep(4 * 2 ** i)
        print('PUSH FAILED', flush=True)
def fetch():
    r = sp.run(['git', '-C', str(R), 'fetch', '-q', 'origin'], capture_output=True, text=True)
    if r.returncode: print('FETCH FAILED', r.stderr[-300:], flush=True)
def claimed():
    s = set()
    for b in 'bcdehmn': 
        for l in git('show', f'origin/survey-{b}:CLAIMS-{b.upper()}.csv', ok=False).splitlines()[1:]:
            p = l.split(',')
            if len(p) > 3: s.add(tuple(map(int, p[:3])))
    for b in ('lead', *[f'survey-{x}' for x in 'bcdehmn']):
        for l in git('ls-tree', '-r', '--name-only', f'origin/{b}', 'results/', ok=False).splitlines():
            n = Path(l).name
            a = re.fullmatch(r's(\d{4})_(\d)_(\d)\.json', n)          # only whole-field result files
            if a and '/part-' in l and 'masktest' not in l: s.add(tuple(map(int, a.groups())))
    f = R / 'CLAIMS-J.csv'
    if f.exists(): s |= {tuple(map(int, l.split(',')[:3])) for l in f.read_text().splitlines()[1:]}
    return s
def queue():
    x = Path('/home/user/first.txt'); q = [tuple(map(int, l.split())) for l in x.read_text().splitlines() if l.strip()] if x.exists() else []
    F = [r for r in csv.DictReader(open(R / 'FIELDS.csv')) if r['part'] == 'A']
    for g in '1234': q += [(int(r['sector']), int(r['cam']), int(r['ccd'])) for r in reversed(F) if r['group'][0] == g]
    # after part A: free fields of B and C, first those session P names, then from the middle
    G = [r for r in csv.DictReader(open(R / 'FIELDS.csv')) if r['part'] in 'BC']; c = claimed()
    free = [f for f in ((int(r['sector']), int(r['cam']), int(r['ccd'])) for r in G) if f not in c]
    t = git('show', 'origin/linker:NEXT-FIELDS.md', ok=False).split('\n## '); t = t[1] if len(t) > 1 else ''
    named = [tuple(map(int, m)) for m in re.findall(r'\| \*\*S(\d+) (\d)-(\d)\*\* \| part [BC]', t)]
    m = len(free) // 2; mid = sorted(free, key=lambda f: abs(free.index(f) - m))
    return q + [f for f in named if f in free] + mid
n = 1  # the shell loop starts this script once per field
while n and now() < END and not Path('/home/user/stop').exists():
    fetch(); c = claimed(); q = [f for f in queue() if f not in c]
    if not q: print('queue empty', flush=True); break
    f = q[0]; n -= 1; name = 's%04d_%d_%d' % f; t0 = now(); C = R / 'CLAIMS-J.csv'
    if not C.exists(): C.write_text('sector,cam,ccd,part,claimed_utc\n')
    pt = next((r['part'] for r in csv.DictReader(open(R / 'FIELDS.csv')) if (int(r['sector']), int(r['cam']), int(r['ccd'])) == f), 'epoch2')      # not in FIELDS.csv: second-epoch run
    with C.open('a') as o: o.write('%d,%d,%d,%s,%s\n' % (*f, pt, t0.strftime('%Y-%m-%dT%H:%M:%SZ')))
    push(['CLAIMS-J.csv'], 'Claim S%d %d-%d (worker J)' % f); print(now().strftime('%H:%M'), 'START', name, flush=True)
    for k in range(2):
        with open(f'/home/user/logs/{name}.log', 'a') as L: r = sp.run([PY, '-m', 'search.field', *map(str, f), pt.lower()], cwd=W, stdout=L, stderr=sp.STDOUT).returncode
        if r == 0: break
    dst = R / 'results' / f'part-{pt.lower()}'; dst.mkdir(parents=True, exist_ok=True)
    for g in (W / 'results' / f'part-{pt.lower()}').glob(name + '*'): shutil.copy(g, dst)
    if r == 0: push([str(g) for g in dst.glob(name + '*')], 'S%d %d-%d done (worker J)' % f)
    print(now().strftime('%H:%M'), 'END', name, 'exit', r, round((now() - t0).total_seconds() / 60, 1), 'min', flush=True)
