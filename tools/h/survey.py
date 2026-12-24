"""Worker H's loop: claim, run, copy, push, one field after another.  python tools/h/survey.py  (from the repository root)
The search runs in a separate worktree at the commit READY.md names. Order: tools/h/priority.txt (sector cam ccd per line, read again
before every field), then part A first to last, then untouched fields of parts B and C from the middle outwards, then the second-epoch
fields in tools/h/epoch2.txt, chosen from NEXT-FIELDS.md of session P (results under results/part-epoch2/).
Skips every field that another worker has claimed or that has results on any branch. No new field after 18:15 UTC.
Stops after three failures in a row, or when a file PAUSE-H exists."""
import csv, json, os, re, shutil, subprocess, time
from datetime import datetime, timezone
from pathlib import Path
REPO = Path(__file__).resolve().parents[2]; RUN = Path('/home/user/run'); LOG = Path('/home/user/logs'); PY = '/home/user/venv/bin/python'
BR = ['lead', *(f'survey-{x}' for x in 'bcdejmn'), 'linker']; CL = REPO / 'CLAIMS-H.csv'; OUT = REPO / 'results/part-a'
TRAIL = '\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01T1ZLNBHyx2bvoH4YfvsbM7'
now = lambda: datetime.now(timezone.utc)
say = lambda *a: print(f'{now():%H:%M}', *a, flush=True)
def git(*a): return subprocess.run(['git', *a], cwd=REPO, capture_output=True, text=True)
def push(paths, msg):
    paths = [str(p) for p in paths]; git('add', *paths); git('commit', '-qm', msg + TRAIL, '--', *paths)
    for w in (2, 5, 15, 45, 60):
        r = git('push', '-q', 'origin', 'survey-h')
        if r.returncode == 0: return True
        time.sleep(w)
    say('PUSH FAILED', msg, r.stderr[-300:]); return False
def parse(txt):
    C = {}
    for l in txt.splitlines():
        m = re.match(r'\s*(\d+),(\d+),(\d+),', l)
        if m: t = re.search(r'\d{4}-\d\d-\d\dT\d\d:\d\d', l); C[tuple(map(int, m.groups()))] = t[0] if t else ''
    return C
def done(k): return any((REPO / f'results/part-{p}' / 's{:04}_{}_{}_slow.json'.format(*k)).exists() for p in ('a', 'epoch2'))
def taken():
    """{field: (branch, claim time)} of all others; fields with results count as claimed long ago."""
    if git('fetch', '-q', 'origin').returncode: say('fetch failed, using the last known state')
    T = {}
    for b in BR:
        q = git('ls-tree', '-r', '--name-only', f'origin/{b}')
        if q.returncode: continue
        for f in q.stdout.splitlines():
            m = re.match(r'results/part-(?:[a-n]|epoch2)/s(\d{4})_(\d)_(\d)(_slow)?\.json$', f)
            if m and not done(tuple(map(int, m.groups()[:3]))): T[tuple(map(int, m.groups()[:3]))] = (b, '')
            if re.match(r'CLAIMS-\w+\.csv$', f):
                for k, t in parse(git('show', f'origin/{b}:{f}').stdout).items(): T.setdefault(k, (b, t))
    return T
def epoch2(): P = REPO / 'tools/h/epoch2.txt'; return [tuple(map(int, l.split()[:3])) for l in P.read_text().splitlines() if l.strip() and l[0] != '#'] if P.exists() else []
def order():
    P = REPO / 'tools/h/priority.txt'; out = [tuple(map(int, l.split()[:3])) for l in P.read_text().splitlines() if l.strip() and l[0] != '#'] if P.exists() else []
    R = list(csv.DictReader(open(REPO / 'FIELDS.csv'))); key = lambda r: (int(r['sector']), int(r['cam']), int(r['ccd']))
    out += [key(r) for r in R if r['part'] == 'A']
    S = [r for r in R if r['part'] in 'BC']; m = (len(S) - 1) / 2
    return out + [key(S[i]) for i in sorted(range(len(S)), key=lambda i: (abs(i - m), i))] + epoch2()
if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True); bad = set(); fail = 0
    while True:
        if f'{now():%H%M}' >= '1815': say('18:15 reached, no new field'); break
        if (REPO / 'PAUSE-H').exists(): say('paused'); break
        T = taken(); mine = parse(CL.read_text())
        k = next((k for k in order() if k not in bad and k not in T and not done(k)), None)
        if k is None: say('no field left'); break
        n = 's{:04}_{}_{}'.format(*k)
        if k not in mine:
            t = f'{now():%Y-%m-%dT%H:%M}'; open(CL, 'a').write('{},{},{},'.format(*k) + t + '\n'); push([CL], f'Worker H claims {n}'); T = taken()
            if k in T and T[k][1] <= t: say('claimed by', T[k], 'as well, left to them:', n); bad.add(k); continue
        part = 'epoch2' if k in epoch2() else 'a'; out = REPO / f'results/part-{part}'; say('start', n, part); t0 = time.time()
        for _ in range(2):
            with open(LOG / f'{n}.log', 'a') as L: rc = subprocess.run([PY, '-u', '-m', 'search.field', *map(str, k), part], cwd=RUN, stdout=L, stderr=subprocess.STDOUT).returncode
            if rc == 0: break
        new = [p for p in sorted((RUN / f'results/part-{part}').glob(n + '*')) if p.stat().st_size < 1e6]
        for p in new: shutil.copy(p, out / p.name)
        if new: push([out / p.name for p in new], f'Worker H: field {n}' + ('' if rc == 0 else ' (failed, partial)'))
        if rc: fail += 1; bad.add(k); say('FAILED', n, (LOG / f'{n}.log').read_text()[-500:]); shutil.rmtree(RUN / 'data' / n, ignore_errors=True)      # our own scratch cube
        else: fail = 0; say('done', n, f'{(time.time() - t0) / 60:.1f} min'); print(''.join('   ' + l for l in open(LOG / f'{n}.log') if l.startswith(('FIELD', '  PEAK', '  KNOWN'))), flush=True)
        if fail >= 3: say('three failures in a row, stopping'); break
