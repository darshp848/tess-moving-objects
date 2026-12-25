"""Field after field: python survey-p/runqueue.py      reads survey-p/ORDER.csv (sector,cam,ccd,modes,...) again before every field.

Claims each field in CLAIMS.csv and pushes the claim first; runs the unchanged pipeline `python -m search.field S C K p`;
pushes the results. A second process (`runqueue.py load`) loads the next fields in the meantime.
No new field after 05:15 UTC. A field is skipped if the remote branch already holds a claim by another machine.
"""
import csv, json, subprocess, sys, time, datetime as dt, shutil
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; P = ROOT / 'survey-p'; R = ROOT / 'results/part-p'; L = Path('/home/user/plog'); L.mkdir(exist_ok=True); PY = sys.executable
now = lambda: dt.datetime.now(dt.timezone.utc); STOP = dt.datetime(2026, 12, 25, 5, 15, tzinfo=dt.timezone.utc)
say = lambda *a: print(f'{now():%H:%M:%S}', *a, flush=True); nm = lambda k: 's%04d_%d_%d' % k
sh = lambda *a: subprocess.run(a, cwd=ROOT, capture_output=True, text=True)


def rows(t): return [(tuple(int(r[c]) for c in ('sector', 'cam', 'ccd')), r) for r in csv.DictReader(t.splitlines())]


def order(): return rows((P / 'ORDER.csv').read_text())


def finished(k, m): return all((R / f"{nm(k)}{'' if q == 'fast' else '_slow'}.json").exists() for q in m)


def claim(k, note=''):
    f = P / 'CLAIMS.csv'
    if not f.exists(): f.write_text('sector,cam,ccd,machine,start_utc,note\n')
    if k in dict(rows(f.read_text())): return True
    sh('git', 'fetch', '-q', 'origin', 'survey-p'); o = sh('git', 'show', 'origin/survey-p:survey-p/CLAIMS.csv').stdout
    if o and k in dict(rows(o)): return False
    with open(f, 'a') as h: h.write('%d,%d,%d,' % k + f'survey-p,{now():%Y-%m-%dT%H:%M:%SZ},{note}\n')
    say(sh(str(P / 'push.sh'), 'survey-p: claim ' + nm(k), 'survey-p/CLAIMS.csv').stdout.strip()); return True


def left(): return [(k, r) for k, r in order() if not finished(k, r['modes'].split('+')) and not (P / 'skip' / nm(k)).exists()]


def loaded(k): return (ROOT / 'data' / nm(k) / 'meta.json').exists()


def skip(k, why): (P / 'skip').mkdir(exist_ok=True); (P / 'skip' / nm(k)).write_text(why); say('skip', nm(k), why)


def load():
    """Loader: claims and loads the fields in order, at most three ahead of the search. Gets the processor time the search leaves."""
    while True:
        todo = left(); ahead = [k for k, _ in todo if loaded(k)]; free = [k for k, _ in todo if not loaded(k)]
        if now() > STOP or not todo: say('loader stops'); break
        if not free or len(ahead) >= 4 or shutil.disk_usage(ROOT).free < 24e9: time.sleep(5); continue
        k = free[0]
        if not claim(k): skip(k, 'claimed by another machine'); continue
        a = time.time(); say('load', nm(k)); c = subprocess.run([PY, '-u', '-m', 'search.load', *map(str, k)], cwd=ROOT, stdout=open(L / f'load_{nm(k)}.log', 'a'), stderr=subprocess.STDOUT).returncode; say('loaded', nm(k), c, f'{time.time()-a:.0f}s')
        if c: time.sleep(20); (L / f'{nm(k)}.bad').write_text(str(1 + int((L / f'{nm(k)}.bad').read_text() if (L / f'{nm(k)}.bad').exists() else 0))); int((L / f'{nm(k)}.bad').read_text()) >= 2 and skip(k, 'load failed twice')


def main():
    try: open('/proc/self/autogroup', 'w').write('-6')          # the search goes before the loader and the helpers' checks
    except OSError as e: say('no priority', e)
    w = 0
    while True:
        todo = left(); ready = [(k, r) for k, r in todo if loaded(k)]
        if not ready:
            if not todo or (now() > STOP and not subprocess.run(['pgrep', '-f', 'search.load'], capture_output=True).stdout): say('nothing left'); break
            if time.time() - w > 60: w = time.time(); say('waiting for a loaded field')
            time.sleep(3); continue
        k, r = ready[0]
        if not claim(k): skip(k, 'claimed by another machine'); continue
        a = time.time(); log = L / f'{nm(k)}.log'; modes = r['modes'].split('+'); say('start', nm(k), modes)
        with open(log, 'a') as h: p = subprocess.Popen([PY, '-u', str(P / 'runfield.py'), *map(str, k), 'p', *modes, *(['keep'] if r.get('keep') == '1' else [])], cwd=ROOT, stdout=h, stderr=subprocess.STDOUT)
        t = time.time()
        while p.poll() is None:
            time.sleep(2)
            if time.time() - t > 60: t = time.time(); say('  ', nm(k), log.read_text().strip().split('\n')[-1][:150])
        say('end', nm(k), 'code', p.returncode, f'{time.time()-a:.0f}s')
        if not finished(k, modes):
            say('NOT FINISHED', log.read_text()[-600:]); f = L / f'{nm(k)}.try'; n = int(f.read_text()) + 1 if f.exists() else 1; f.write_text(str(n))
            if n >= 2: skip(k, 'failed twice'); shutil.rmtree(ROOT / 'data' / nm(k), ignore_errors=True)
            continue
        for l in log.read_text().split('\n'):
            if l.startswith('FIELD'): say(l)
        say(sh(str(P / 'push.sh'), 'survey-p: result ' + nm(k), *[str(q.relative_to(ROOT)) for q in R.glob(nm(k) + '*')]).stdout.strip())


if __name__ == '__main__': load() if 'load' in sys.argv else main()
