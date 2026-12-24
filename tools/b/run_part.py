#!/usr/bin/env python3
"""Run the fields of one part in order, one at a time (worker B). Survives restarts: finished fields are skipped.
usage: run_part.py CODE_DIR PYTHON LETTER PARTNER [CSV]    CODE_DIR = worktree at the commit named in READY.md
Claims a field and pushes the claim before the run. Skips fields the partner has claimed. No new field after 18:15 UTC."""
import csv, datetime as dt, json, os, re, shutil, subprocess, sys, time
from pathlib import Path
REPO = Path(__file__).resolve().parents[2]; CODE, PY, ME, PARTNER = Path(sys.argv[1]), sys.argv[2], sys.argv[3].upper(), sys.argv[4].upper()
TAIL = '\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01T1ZLNCmooV41UPb32NcZwP'
STOP = dt.time(18, 15); OUT = REPO / 'results' / f'part-{ME.lower()}'; CL = REPO / f'CLAIMS-{ME}.csv'; FIELDS = sys.argv[5] if len(sys.argv) > 5 else 'FIELDS.csv'
now = lambda: dt.datetime.now(dt.timezone.utc)
git = lambda *a: subprocess.run(['git', *a], cwd=REPO, capture_output=True, text=True)


def push(paths, msg):
    git('add', *map(str, paths)); r = git('commit', '-m', msg + TAIL, '--', *map(str, paths))
    for i in range(5):
        if git('push', 'origin', f'HEAD:survey-{ME.lower()}').returncode == 0: return True
        time.sleep(5 * 2 ** i)
    print('PUSH FAILED', msg, flush=True); return False


def claimed(txt):
    try: return {tuple(int(r[k]) for k in ('sector', 'cam', 'ccd')) for r in csv.DictReader(txt.splitlines())}
    except (KeyError, ValueError, TypeError): return set()          # a claims file of another kind


QUEUE = Path(os.environ.get('QUEUE', CODE / 'queue')); QUEUE.mkdir(exist_ok=True)


def orbits(name):
    """Orbit cloud of every unidentified forward peak at z >= 7.5, while the cleaned cube exists (search/followup.py, step orbit)."""
    for mode, f in (('fast', f'{name}.json'), ('slow', f'{name}_slow.json')):
        for h in json.load(open(CODE / 'results' / f'part-{ME.lower()}' / f))['peaks']['fwd']:
            if h['z'] < 7.5 or not h['good'] or h.get('known'): continue
            o = CODE / 'follow' / f"{name}_{mode}_{h['x']:.0f}_{h['y']:.0f}"; o.mkdir(parents=True, exist_ok=True)
            try: r = subprocess.run([PY, '-m', 'search.followup', str(CODE / 'data' / name), mode, str(h['x']), str(h['y']), str(o), 'orbit'], cwd=REPO, stdout=open(o / 'log.txt', 'w'), stderr=subprocess.STDOUT, timeout=300).returncode
            except subprocess.TimeoutExpired: r = 'timeout'
            print(f'{now():%H:%M} orbit', o.name, r, flush=True)


import fcntl; _lock = open(CODE / 'runner.lock', 'w'); fcntl.flock(_lock, fcntl.LOCK_EX)      # a second driver waits for the first
OUT.mkdir(parents=True, exist_ok=True); fails = 0
if not CL.exists(): CL.write_text('sector,cam,ccd,claimed_utc\n')
rows = [r for r in csv.DictReader(open(CODE / FIELDS if not Path(FIELDS).is_absolute() else FIELDS)) if r.get('part', 'B') == 'B']
if ME == 'D': rows = rows[::-1]
for r in rows:
    k = tuple(int(r[c]) for c in ('sector', 'cam', 'ccd')); name = f's{k[0]:04}_{k[1]}_{k[2]}'
    if (OUT / f'{name}.json').exists(): continue
    if now().time() >= STOP: print('18:15 reached, no new field', flush=True); break
    if (REPO / 'PAUSE-B').exists(): print('paused', flush=True); break
    git('fetch', '-q', 'origin'); who = None              # claims and results of every other session
    for br in git('branch', '-r', '--format=%(refname:short)').stdout.split():
        if br.startswith('origin/survey-') and not br.endswith(f'survey-{ME.lower()}') or br in ('origin/linker', 'origin/lead'):
            L = git('ls-tree', '-r', '--name-only', br).stdout.split()
            if any(f.startswith('CLAIMS-') and k in claimed(git('show', f'{br}:{f}').stdout) for f in L if f.startswith('CLAIMS-') and f != f'CLAIMS-{ME}.csv' and '/' not in f) or any(re.search(rf'results/part-[a-z]/{name}\.json$', f) for f in L): who = br; break
    if who: print(name, 'taken by', who, flush=True); continue
    if k not in claimed(CL.read_text()):
        with open(CL, 'a') as f: f.write(f'{k[0]},{k[1]},{k[2]},{now():%Y-%m-%dT%H:%M}\n')
        push([CL], f'Worker {ME}: claim {name}')
    t = time.time(); log = CODE / f'log_{name}.txt'; print(f'{now():%H:%M} start', name, flush=True)
    with open(log, 'w') as f: rc = subprocess.run([PY, '-u', '-m', 'search.field', *map(str, k), ME.lower(), 'keep'], cwd=CODE, stdout=f, stderr=subprocess.STDOUT).returncode
    new = sorted((CODE / 'results' / f'part-{ME.lower()}').glob(f'{name}*')); dst = []
    for p in new:
        shutil.copy(p, OUT / p.name); dst.append(OUT / p.name)
    if rc == 0 and dst: push(dst, f'Worker {ME}: field {name}'); fails = 0
    else: fails += 1
    print(f'{now():%H:%M} {"done" if rc == 0 else "FAILED"} {name} {(time.time() - t) / 60:.1f} min', flush=True)
    print(''.join('   ' + l for l in open(log) if l.startswith(('FIELD', '  PEAK', '  KNOWN')) or 'Error' in l), flush=True)
    if rc == 0: orbits(name)
    subprocess.run([PY, '-c', f'from search.field import tidy; tidy{k}'], cwd=CODE)
    for q in sorted(QUEUE.glob('*.sh')):             # jobs that need the cores, run between fields
        print(f'{now():%H:%M} queue', q.name, flush=True); subprocess.run(['bash', str(q)], stdout=open(q.with_suffix('.log'), 'w'), stderr=subprocess.STDOUT); q.rename(q.with_suffix('.done'))
    if fails >= 3: print('three failures in a row, stopping', flush=True); break
