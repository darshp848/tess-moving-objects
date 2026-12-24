"""Worker loop: claim, run, check known objects, push. python tools/d/survey.py  (run from the repository root)
The search runs in a separate worktree at the commit READY.md names. Stops at 18:15 UTC, or after 3 failures in a row."""
import csv, json, subprocess, shutil, sys, time, re
from datetime import datetime, timezone
from pathlib import Path
REPO = Path('/home/user/tess-moving-objects'); RUN = Path('/home/user/run'); LOG = Path('/home/user/data/logs'); LOG.mkdir(exist_ok=True)
COMMIT = '0af6b87'
TRAIL = "\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01T1ZLN9eiKMLtjpSh5xw4Pw"
now = lambda: datetime.now(timezone.utc)
def sh(c, **k): return subprocess.run(c, shell=True, cwd=REPO, capture_output=True, text=True, **k)
def push(msg):
    for w in (0, 5, 15, 45, 60):
        time.sleep(w); r = sh(f"flock /tmp/git.lock sh -c 'git add results CLAIMS-D.csv STATUS-D.md; git commit -qm \"$MSG\"; git push -q origin survey-d'", env={**__import__('os').environ, 'MSG': msg+TRAIL})
        if sh('git fetch -q origin; git diff --quiet HEAD origin/survey-d -- CLAIMS-D.csv results/part-d; echo $?').stdout.strip() == '0' and not sh('git status --porcelain -- CLAIMS-D.csv results/part-d').stdout: return True
        print('push problem', r.stderr[-300:], flush=True)
    return False
def claims():
    sh('git fetch -q origin'); C = {}
    L = sh("for b in $(git for-each-ref --format='%(refname:short)' refs/remotes/origin); do git ls-tree $b --name-only | grep -E '^CLAIMS-.*csv' | sed \"s#^#$b #\"; done").stdout.split('\n')
    for b, X in {(l.split()[0], l.split()[1]) for l in L if l.strip()}:
        if X == 'CLAIMS-D.csv': continue
        t = sh(f'git show {b}:{X}')
        if t.returncode: continue
        for l in t.stdout.splitlines():
            m = re.findall(r'\d+', l.split('T')[0] if False else ','.join(l.split(',')[:3]))
            if len(m) >= 3: C.setdefault(tuple(map(int, m[:3])), (X, l))
    return C
def order():
    R = list(csv.DictReader(open(REPO/'FIELDS.csv'))); out = []
    for p in 'BA':
        S = [r for r in R if r['part'] == p]
        for g in ([sorted({r['group'] for r in S})] if p == 'B' else [[None]])[0]:
            out += [(int(r['sector']), int(r['cam']), int(r['ccd']), p) for r in reversed(S) if g is None or r['group'] == g]
    return out
def cube(n):
    d = RUN/'data'/n
    if not (d/'cube.npy').exists(): d = RUN/'data/small'/n; print('no cube, known check only', n)
    with open(LOG/f'{n}_known.log', 'w') as L: subprocess.run([sys.executable, 'tools/d/post.py', n, str(d)], cwd=REPO, stdout=L, stderr=subprocess.STDOUT)
    subprocess.run([sys.executable, '-c', f"from search import field; field.tidy({int(n[1:5])}, {n[6]}, {n[8]})"], cwd=RUN)
    print(f'{now():%H:%M} checked', n, [l.strip() for l in open(LOG/f'{n}_known.log') if l.startswith('ORBIT')], flush=True)
f = REPO/'CLAIMS-D.csv'
if not f.exists(): f.write_text('sector,cam,ccd,part,claimed_utc\n')
while subprocess.run('pgrep -f "search.field [0-9]"', shell=True, capture_output=True).returncode == 0: time.sleep(3)      # let a running field finish
mine = {tuple(map(int, l.split(',')[:3])) for l in f.read_text().splitlines()[1:]}; fail = 0
(REPO/'results/part-d').mkdir(parents=True, exist_ok=True)
def queue():
    done = set()
    while True:
        pf = REPO/'tools/d/priority.txt'; P = [tuple(map(int, l.split()[:3]))+('B',) for l in pf.read_text().splitlines() if l.strip()] if pf.exists() else []
        q = next((x for x in P+order() if x[:3] not in done), None)
        rb = Path('/home/user/data/rebuild.txt')
        if rb.exists():
            J = rb.read_text().splitlines(); rb.unlink()
            for j in J: print(f'{now():%H:%M} rebuild', j, flush=True); subprocess.run(['bash', str(REPO/'tools/d/rebuild.sh'), *j.split()]); print(f'{now():%H:%M} rebuild ended', flush=True)
        if q is None: return
        done.add(q[:3]); yield q
for s, c, d, p in queue():
    n = f's{s:04}_{c}_{d}'; k = (s, c, d)
    if (REPO/f'results/part-d/{n}_slow.json').exists() or n in sys.argv[1:]: continue
    if now().strftime('%H%M') >= '1815': print('18:15 reached'); break
    C = claims()
    if k in C: print('skip', n, 'claimed by', C[k], flush=True); continue
    if p == 'A':
        t = sh(f'git ls-tree -r origin/lead --name-only').stdout
        if n in t: print('skip', n, 'done by lead', flush=True); continue
    if k not in mine:
        open(f, 'a').write(f'{s},{c},{d},{p},{now():%Y-%m-%dT%H:%M:%SZ}\n'); push(f'Worker D claims {n}')
        if k in claims(): print('claimed by both at the same time, the other keeps it:', n, flush=True); continue
    print(f'{now():%H:%M} start', n, flush=True); t0 = time.time()
    for tr in range(2):
        with open(LOG/f'{n}.log', 'a') as L: r = subprocess.run([sys.executable, '-u', '-m', 'search.field', str(s), str(c), str(d), 'd', 'keep'], cwd=RUN, stdout=L, stderr=subprocess.STDOUT)
        if r.returncode == 0: break
    R = sorted((RUN/'results/part-d').glob(n+'*'))
    for q in R:
        if q.stat().st_size < 1e6 or q.suffix == ".json": shutil.copy(q, REPO/'results/part-d')
    if r.returncode or not (RUN/f'results/part-d/{n}_slow.json').exists():
        fail += 1; print(f'{now():%H:%M} FAILED', n, open(LOG/f'{n}.log').read()[-400:], flush=True)
        big = RUN/'data'/n; shutil.rmtree(big, ignore_errors=True)        # our own scratch cube
        if fail >= 3: print('three failures in a row, stopping'); break
        continue
    fail = 0; print(f'{now():%H:%M} done', n, f'{(time.time()-t0)/60:.1f} min', [l for l in open(LOG/f'{n}.log') if l.startswith('FIELD')], flush=True)
    push(f'Worker D: field {n}'); cube(n)
print('END')
