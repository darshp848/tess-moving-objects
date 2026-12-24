#!/usr/bin/env python3
"""Worker N: run part C from the middle of the unclaimed fields outwards, one field at a time.
usage: run_part.py CODE_DIR PYTHON      CODE_DIR = worktree at the commit named in READY.md
The order is fixed once in ORDER-N.csv. A free field in the newest list of NEXT-FIELDS.md (branch linker) goes first. Fields written into CODE_DIR/first.txt ("sector cam ccd" per line) go before it.
Before each field all claims files are read again; the claim is pushed before the run. No new field after 18:15 UTC.
CODE_DIR/pause stops the driver between fields. CODE_DIR/queue/*.sh are run between fields."""
import csv, datetime as dt, json, re, shutil, subprocess, sys, time
from pathlib import Path
REPO = Path(__file__).resolve().parents[2]; CODE, PY = Path(sys.argv[1]), sys.argv[2]
TAIL = '\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01T1ZLNCkwxa5D86rwRH8pmP'
OUT = REPO / 'results' / 'part-c'; CL = REPO / 'CLAIMS-N.csv'; ORDER = REPO / 'ORDER-N.csv'; QUEUE = CODE / 'queue'; QUEUE.mkdir(exist_ok=True)
now = lambda: dt.datetime.now(dt.timezone.utc)
git = lambda *a: subprocess.run(['git', *a], cwd=REPO, capture_output=True, text=True)
name = lambda k: f's{k[0]:04}_{k[1]}_{k[2]}'
say = lambda *a: print(f'{now():%H:%M:%S}', *a, flush=True)
SRC = [(f'survey-{x}', f'CLAIMS-{x.upper()}.csv') for x in 'bcdehjm'] + [('linker', 'CLAIMS-P.csv'), ('lead', 'CLAIMS-LEAD.csv')]


def push(paths, msg):
    git('add', *map(str, paths)); git('commit', '-m', msg + TAIL, '--', *map(str, paths))
    for i in range(5):
        r = git('push', 'origin', 'HEAD:survey-n')
        if r.returncode == 0: return True
        time.sleep(4 * 2 ** i)
    say('PUSH FAILED', msg, r.stderr[-300:]); return False


def parse(t):
    return {tuple(map(int, m.groups())) for m in re.finditer(r'^(\d+),(\d),(\d)\b', t, re.M)}


def taken():
    """Fields claimed or finished by anyone else."""
    git('fetch', '-q', 'origin'); T = set()
    for b, f in SRC:
        q = git('show', f'origin/{b}:{f}')
        if q.returncode == 0: T |= parse(q.stdout)
    for b in ['lead'] + sorted({b for b, _ in SRC}):
        q = git('ls-tree', '-r', '--name-only', f'origin/{b}', 'results')
        if q.returncode == 0: T |= {tuple(map(int, m)) for m in re.findall(r's(\d{4})_(\d)_(\d)\.json', q.stdout)}
    return T


def order():
    if not ORDER.exists():
        T = taken(); L = [tuple(int(r[c]) for c in ('sector', 'cam', 'ccd')) for r in csv.DictReader(open(CODE / 'FIELDS.csv')) if r['part'] == 'C']
        L = [k for k in L if k not in T]; m = len(L) // 2; seq = [L[m]]
        for i in range(1, len(L)):
            for j in (m - i, m + i):
                if 0 <= j < len(L): seq.append(L[j])
        ORDER.write_text(f'# {len(L)} fields of part C unclaimed at {now():%Y-%m-%dT%H:%M}Z, from the middle outwards\nsector,cam,ccd\n' + ''.join('%d,%d,%d\n' % k for k in seq)); push([ORDER], 'Worker N: order of fields')
    return [tuple(map(int, l.split(','))) for l in ORDER.read_text().splitlines()[2:]]


def wanted():
    """Newest list of NEXT-FIELDS.md (branch linker), in its order. Sectors over 55 are left out: the frozen known-object list ends there."""
    q = git('show', 'origin/linker:NEXT-FIELDS.md'); s = re.split(r'^## ', q.stdout, flags=re.M) if q.returncode == 0 else []
    return [k for k in (tuple(map(int, m)) for m in re.findall(r'^\| *\d+ *\| *\**S(\d+) (\d)-(\d)\** *\|', s[1] if len(s) > 1 else '', re.M)) if k[0] <= 55]


INLIST = {tuple(int(r[c]) for c in ('sector', 'cam', 'ccd')): r['part'].lower() for r in csv.DictReader(open(CODE / 'FIELDS.csv'))}
part = lambda k: INLIST.get(k, 'epoch2')         # fields outside FIELDS.csv are second-epoch runs and stay out of the pooled counts
outdir = lambda k: REPO / 'results' / f'part-{part(k)}'


def modes(k):
    """Fields outside FIELDS.csv can lie far from opposition, where the fast grid is ten times larger and does not fit into memory: slow range only there."""
    f = CODE / 'first.txt'                         # "sector cam ccd slow" in first.txt: slow range only, loaded images kept so that the fast range can follow
    if f.exists() and any(l.split()[:4] == [*map(str, k), 'slow'] for l in f.read_text().splitlines()): return ['slow', 'keep']
    if k in INLIST: return []
    r = subprocess.run([PY, str(REPO / 'tools/n/gridsize.py'), *map(str, k)], cwd=CODE, capture_output=True, text=True).stdout; m = re.search(r'fast tracks.*\[(.*)\]', r)
    big = bool(m) and max(map(int, m[1].split(','))) > 60000; say(name(k), 'fast tracks per tile', m[1] if m else 'unknown', '-> slow range only' if big else '')
    return ['slow'] if big else []


def nextfield(bad):
    T = taken(); f = CODE / 'first.txt'; F = [tuple(map(int, l.split()[:3])) for l in f.read_text().splitlines() if l.strip()] if f.exists() else []
    w = wanted(); say('wanted by the linker:', *map(name, w)) if w else None
    for k in F + w + order():
        if k in bad or (outdir(k) / (name(k) + '_slow.json')).exists(): continue
        if k in T: continue
        if k not in INLIST and k not in F and modes(k): bad.add(k); say(name(k), 'far from opposition, left out (NOTES-N.md, 16:03)'); continue
        return k


if not CL.exists(): CL.write_text('sector,cam,ccd,claimed_utc\n')
OUT.mkdir(parents=True, exist_ok=True); fails = 0; bad = set()
while True:
    for q in sorted(QUEUE.glob('*.sh')):
        say('queue', q.name); subprocess.run(['bash', str(q)], stdout=open(q.with_suffix('.log'), 'w'), stderr=subprocess.STDOUT); q.rename(q.with_suffix('.done'))
    if now().time() >= dt.time(18, 15): say('18:15 reached, no new field'); break
    if (CODE / 'pause').exists(): say('paused'); break
    k = nextfield(bad)
    if k is None: say('nothing left'); break
    if k not in parse(CL.read_text()):
        with open(CL, 'a') as f: f.write(f'{k[0]},{k[1]},{k[2]},{now():%Y-%m-%dT%H:%M}\n')
        push([CL], f'Worker N: claim {name(k)}')
        if k in taken(): say(name(k), 'claimed by someone else in the same moment, skipped'); bad.add(k); continue
    t = time.time(); log = CODE / f'log_{name(k)}.txt'; say('start', name(k))
    with open(log, 'a') as f: rc = subprocess.run([PY, '-u', '-m', 'search.field', *map(str, k), part(k), *modes(k)], cwd=CODE, stdout=f, stderr=subprocess.STDOUT).returncode
    dst = []; O = outdir(k); O.mkdir(parents=True, exist_ok=True)
    for p in sorted((CODE / 'results' / f'part-{part(k)}').glob(name(k) + '*')): shutil.copy(p, O / p.name); dst.append(O / p.name)
    say('done' if rc == 0 else f'FAILED rc {rc}', name(k), f'{(time.time() - t) / 60:.1f} min')
    print(''.join('   ' + l for l in open(log) if l.startswith(('FIELD', '  PEAK', '  KNOWN')) or 'Error' in l), flush=True)
    if rc == 0 and dst: push(dst, f'Worker N: field {name(k)}'); fails = 0
    else:
        fails += 1
        if fails >= 2: bad.add(k)
        if fails >= 3: say('three failures in a row, stopping'); break
