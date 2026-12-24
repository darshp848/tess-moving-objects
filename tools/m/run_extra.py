"""Second-epoch field outside FIELDS.csv, asked for by a box of the linking desk or of my own open peaks.   python run_extra.py SECTOR CAM CCD
Code: commit e71511d, which session P also uses for later sectors. Against 0af6b87 only the loader and the known-object list (sectors after 55) differ (checked with git diff, 15:36 UTC). Results go to results/part-epoch2/ and stay out of the survey's counts. The box must be pushed before this runs.
Starts nothing after 18:15 UTC. The driver run_part.py must be paused (one heavy computation at a time)."""
import shutil, subprocess, sys, time
from datetime import datetime
sys.path.insert(0, __file__.rsplit('/', 1)[0]); import run_part as r
k = tuple(map(int, sys.argv[1:4])); n = r.nm(k); OUT = r.REPO / 'results/part-epoch2'; OUT.mkdir(exist_ok=True); CODE = r.REPO.parent / 'run-e71511d'
if subprocess.run(['pgrep', '-f', 'run_part.py'], capture_output=True).stdout: sys.exit('driver still running')
if r.now().time() >= r.STOP: sys.exit('after 18:15')
C = r.claims()
if k in C: sys.exit(f'{n} already claimed: {C[k]}')
if k not in r.rows(r.CL.read_text()):
    with open(r.CL, 'a') as f: f.write(f'{k[0]},{k[1]},{k[2]},epoch2,{r.now():%Y-%m-%dT%H:%M:%SZ}\n')
    r.push([r.CL], f'Worker M: claim {n} (second epoch)')
r.say('start', n, '(second epoch)'); t = time.time(); rc = 1; log = CODE / 'logs' / f'{n}.log'
for _ in range(2):
    with open(log, 'a') as f: rc = subprocess.run([r.PY, '-u', '-m', 'search.field', *map(str, k), 'epoch2'], cwd=CODE, stdout=f, stderr=subprocess.STDOUT).returncode
    if rc == 0: break
    r.say('try failed', n, log.read_text()[-600:])
new = [p for p in sorted((CODE / 'results/part-epoch2').glob(f'{n}*')) if p.stat().st_size < 2e6]; dst = [OUT / p.name for p in new]
for p, q in zip(new, dst): shutil.copy(p, q)
r.say('done' if rc == 0 else 'FAILED', n, f'{(time.time() - t) / 60:.1f} min'); print(''.join('   ' + l for l in open(log) if l.startswith(('FIELD', '  PEAK', '  KNOWN'))), flush=True)
r.status(f'Last field: {n} (second epoch), {"done" if rc == 0 else "FAILED"}.'); r.push(dst + [r.ST], f'Worker M: second-epoch field {n}' + ('' if rc == 0 else ' failed'))
