"""Field after field: python survey-p/runqueue.py      reads survey-p/ORDER.csv (sector,cam,ccd,modes,...) again before every field.

Claims each field in CLAIMS.csv and pushes the claim first; runs the unchanged pipeline `python -m search.field S C K p`;
loads the next field while the present one is searched (not while it is cleaned: memory); pushes the results.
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


def preload(k): return subprocess.Popen(['nice', '-n', '8', PY, '-u', '-m', 'search.load', *map(str, k)], cwd=ROOT, stdout=open(L / f'load_{nm(k)}.log', 'a'), stderr=subprocess.STDOUT)


def main():
    pre = None
    try: open('/proc/self/autogroup', 'w').write('-15')          # the search goes before the helpers' checks; the preload has nice 8 inside this group
    except OSError as e: say('no priority', e)
    while True:
        todo = [(k, r) for k, r in order() if not finished(k, r['modes'].split('+')) and not (P / 'skip' / nm(k)).exists()]
        if not todo: say('queue empty'); break
        k, r = todo[0]
        if now() > STOP and not (ROOT / 'data' / nm(k) / 't_fast.json').exists(): say('stop time'); break
        if pre and pre[0] == k: pre[1].wait(); say('preload ended', nm(k), pre[1].returncode)
        elif pre: pre[1].wait()
        pre = None
        if not claim(k): (P / 'skip').mkdir(exist_ok=True); (P / 'skip' / nm(k)).write_text('claimed by another machine'); continue
        a = time.time(); log = L / f'{nm(k)}.log'; modes = r['modes'].split('+'); say('start', nm(k), modes)
        p = subprocess.Popen([PY, '-u', str(P / 'runfield.py'), *map(str, k), 'p', *modes, *(['keep'] if r.get('keep') == '1' else [])], cwd=ROOT, stdout=open(log, 'a'), stderr=subprocess.STDOUT); t = time.time()
        while p.poll() is None:
            time.sleep(3)
            if not pre and now() < STOP and f's search {modes[0]} tiles' in log.read_text():
                n = [q for q, s in order() if q != k and not finished(q, s['modes'].split('+')) and not (P / 'skip' / nm(q)).exists()]
                if n and shutil.disk_usage(ROOT).free > 22e9 and not (ROOT / 'data' / nm(n[0]) / 'meta.json').exists(): pre = (n[0], preload(n[0])); say('preload', nm(n[0]))
                elif n: pre = (n[0], subprocess.Popen(['true']))
            if time.time() - t > 60: t = time.time(); say('  ', nm(k), log.read_text().strip().split('\n')[-1][:150])
        say('end', nm(k), 'code', p.returncode, f'{time.time()-a:.0f}s')
        if not finished(k, modes):
            tries = log.read_text().count('Traceback'); say('NOT FINISHED', log.read_text()[-600:])
            f = P / 'skip' / f'{nm(k)}.try'; f.parent.mkdir(exist_ok=True); n = int(f.read_text()) + 1 if f.exists() else 1; f.write_text(str(n))
            if n >= 2: (P / 'skip' / nm(k)).write_text('failed twice'); shutil.rmtree(ROOT / 'data' / nm(k), ignore_errors=True)
            continue
        for l in log.read_text().split('\n'):
            if l.startswith('FIELD'): say(l)
        say(sh(str(P / 'push.sh'), 'survey-p: result ' + nm(k), *[str(q.relative_to(ROOT)) for q in R.glob(nm(k) + '*')]).stdout.strip())


if __name__ == '__main__': main()
