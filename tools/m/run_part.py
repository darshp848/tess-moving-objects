#!/usr/bin/env python3
"""Survey worker M: run the free fields of part B from the middle outwards, one at a time.

  python tools/m/run_part.py [--dry]        run from anywhere; REPO and CODE are fixed below

CODE is a separate worktree at the frozen commit that READY.md names. Nothing in search/ is changed here.
Order: the fields of part B that nobody had claimed at the start (order.json, written once and pushed), middle first, then
one before, one after, and so on. A free field that NEXT-FIELDS.md on `linker` names goes first.
Before each field all claims files on all survey branches are read. A claim is pushed before the run and read back;
if two workers claimed the same field, the earlier claim keeps it. No new field after 18:15 UTC.
"""
import csv, datetime as dt, json, os, re, shutil, subprocess, sys, time
from pathlib import Path
REPO = Path('/home/user/tess-moving-objects'); CODE = Path('/home/user/run-0af6b87'); PY = '/home/user/venv/bin/python'
OUT = REPO / 'results' / 'part-b'; CL = REPO / 'CLAIMS-M.csv'; ORDER = REPO / 'tools/m/order.json'; ST = REPO / 'STATUS-M.md'; NOTE = REPO / 'tools/m/notes.md'
OTHERS = ('survey-b', 'survey-c', 'survey-d', 'survey-e', 'survey-h', 'survey-j', 'survey-n', 'linker'); STOP = dt.time(18, 15)
TAIL = '\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01T1ZLNA1k7EyTidkdhV6FYg'
now = lambda: dt.datetime.now(dt.timezone.utc)
nm = lambda k: f's{k[0]:04}_{k[1]}_{k[2]}'
say = lambda *a: print(f'{now():%H:%M:%S}', *a, flush=True)


def git(*a): return subprocess.run(['git', *a], cwd=REPO, capture_output=True, text=True)


def push(paths, msg):
    """Commit the given paths and push. The lock keeps this apart from commits made by hand."""
    with open('/tmp/git-m.lock', 'w') as L:
        import fcntl; fcntl.flock(L, fcntl.LOCK_EX); git('add', '--', *map(str, paths)); git('commit', '-m', msg + TAIL, '--', *map(str, paths))
        for i in range(6):
            r = git('push', 'origin', 'HEAD:survey-m')
            if r.returncode == 0: return True
            time.sleep(4 * 2 ** i)
    say('PUSH FAILED', msg, r.stderr[-300:]); return False


def rows(txt):
    """{(sector, cam, ccd): time string} from a claims file; the time is the last column."""
    C = {}
    for l in txt.splitlines():
        p = [c.strip() for c in l.split(',')]
        if len(p) > 3 and all(c.isdigit() for c in p[:3]): C.setdefault(tuple(map(int, p[:3])), p[-1])
    return C


def claims():
    """Every claim of every other worker: {field: (branch, time)}, also fields that already have results on lead."""
    git('fetch', '-q', 'origin'); C = {}
    for b in OTHERS:
        for f in git('ls-tree', '--name-only', f'origin/{b}').stdout.split():
            if re.fullmatch(r'CLAIMS-[A-Z]\.csv', f):
                for k, t in rows(git('show', f'origin/{b}:{f}').stdout).items():
                    if k not in C or t < C[k][1]: C[k] = (f, t)
    for f in git('ls-tree', '-r', '--name-only', 'origin/lead', 'results/').stdout.split():
        m = re.search(r'results/part-[a-z]/s(\d{4})_(\d)_(\d)(_slow)?\.json$', f)
        if m: C.setdefault(tuple(map(int, m.groups()[:3])), ('lead results', '0'))
    return C


def fields(): return {tuple(int(r[c]) for c in ('sector', 'cam', 'ccd')): r for r in csv.DictReader(open(REPO / 'FIELDS.csv'))}


def order(C, F):
    if ORDER.exists(): return [tuple(k) for k in json.load(open(ORDER))['order']]
    free = [k for k, r in F.items() if r['part'] == 'B' and k not in C]; m = (len(free) - 1) // 2 if len(free) % 2 else len(free) // 2; o = [free[m]]
    for i in range(1, len(free)): o += [free[j] for j in (m - i, m + i) if 0 <= j < len(free)]
    json.dump(dict(written=f'{now():%Y-%m-%dT%H:%M:%SZ}', free_in_list_order=free, order=o), open(ORDER, 'w')); push([ORDER], 'Worker M: order of fields, middle outwards, before any is loaded'); return o


def wanted(F):
    """Fields that the linking desk names first, part B before the rest, in its order. Only fields of FIELDS.csv."""
    r = git('show', 'origin/linker:NEXT-FIELDS.md'); W = []
    if r.returncode: return W
    new = re.split(r'^## ', r.stdout, flags=re.M)[1:2]                       # newest list only: it stands first
    for m in re.finditer(r'\b[sS](?:ector )?0*(\d{1,3})[ _]+(?:cam(?:era)? ?)?1[-_ ](?:CCD ?)?([1-4])\b', new[0] if new else ''):
        k = (int(m[1]), 1, int(m[2]))
        if k in F and k not in W: W.append(k)
    return sorted(W, key=lambda k: F[k]['part'] != 'B')


def status(state):
    J = {p.stem: json.load(open(p)) for p in sorted(OUT.glob('s*.json')) if re.fullmatch(r's\d{4}_\d_\d(_slow)?', p.stem)}; mine = [nm(k) for k in rows(CL.read_text())]; L = []; P = []; tot = {}
    for n in mine:
        for m, q in (('6 to 18', n), ('1 to 6', n + '_slow')):
            if q not in J: continue
            r = J[q]; c = r['count']; s = r['seconds']; T = tot.setdefault(m, {z: [0, 0] for z in ('6.5', '7', '7.5', '8')})
            for z in T: T[z][0] += c['fwd'][z]; T[z][1] += c['rev'][z]
            L.append(f"| {n} | {m} | " + ' | '.join(f"{c['fwd'][z]}:{c['rev'][z]}" for z in ('6.5', '7', '7.5', '8')) + f" | {' '.join(f'{v:.0f}' for v in [q[2] for q in r["depth"].get("by_rate", [])])} | {'yes' if r['noisy'] else ''} | {sum(s.values()) / 60:.0f} |")
            for d in ('fwd', 'rev'):
                for h in r['peaks'][d]:
                    if h['good'] and h['z'] >= 7.5:
                        v = h.get('vet', {}); K = ', '.join(o['name'] for o in h.get('known', [])).replace('|', '\\|')
                        P.append(f"| {n} | {m} | {d} | {h['x']:.1f}, {h['y']:.1f} | {r['tref']:.3f} | {h['vx']:.2f}, {h['vy']:.2f} | {h['delta']:.1f} | {h['z']:.1f} | {v.get('V', float('nan')):.1f} | {v.get('shape', float('nan')):.2f} | {h.get('npos')}/{h.get('nseg')} | {K} |")
    S = ['# STATUS, survey worker M', '', f'Updated {now():%H:%M} UTC, 24 December 2026. {state}', '', NOTE.read_text().strip() if NOTE.exists() else '', '', '## Fields', 'Counts are forward:reversed after cuts at z of at least 6.5, 7, 7.5, 8. "Depth" is the S/N of planted V = 20.5 objects: median at 6 to 10, 10 to 14, 14 to 18 px/day (fast range) or at 1 to 2.7, 2.7 to 4.3, 4.3 to 6 (slow range).', '',
         '| Field | px/day | 6.5 | 7 | 7.5 | 8 | Depth | Noisy | min |', '|---|---|---|---|---|---|---|---|---|', *L, '', *[f"Total {m} px/day, {sum(1 for l in L if f'| {m} |' in l)} fields: " + ', '.join(f'{a}:{b} at {z}' for z, (a, b) in T.items()) + '.' for m, T in tot.items()], '',
         '## All peaks with z of at least 7.5 after cuts', 'Position is at BTJD "time". The last column is the pipeline\'s own check against MPC orbits and JPL comets; the full check belongs to session K.', '', '| Field | px/day | Way | x, y | time | vx, vy | delta | z | V | shape | segments | known |', '|---|---|---|---|---|---|---|---|---|---|---|---|', *P, '']
    ST.write_text('\n'.join(S))


def run(k):
    n = nm(k); log = CODE / 'logs' / f'{n}.log'; t = time.time(); say('start', n); rc = 1
    for _ in range(2):                                  # finished steps are kept, so a second try resumes
        with open(log, 'a') as f: rc = subprocess.run([PY, '-u', '-m', 'search.field', *map(str, k), 'b'], cwd=CODE, stdout=f, stderr=subprocess.STDOUT).returncode
        if rc == 0: break
        say('try failed', n, log.read_text()[-600:])
    new = [p for p in sorted((CODE / 'results/part-b').glob(f'{n}*')) if p.stat().st_size < 2e6]; dst = [OUT / p.name for p in new]
    for p, q in zip(new, dst): shutil.copy(p, q)
    ok = rc == 0 and (OUT / f'{n}_slow.json').exists() and (OUT / f'{n}.json').exists(); say('done' if ok else 'FAILED', n, f'{(time.time() - t) / 60:.1f} min')
    print(''.join('   ' + l for l in open(log) if l.startswith(('FIELD', '  PEAK', '  KNOWN'))), flush=True); return ok, dst


def main(dry):
    OUT.mkdir(parents=True, exist_ok=True); (CODE / 'logs').mkdir(exist_ok=True); F = fields(); fails = 0; bad = set()
    if not CL.exists(): CL.write_text('sector,cam,ccd,claimed_utc\n')
    while True:
        C = claims(); O = order(C, F); W = [k for k in wanted(F) if k not in C]; mine = rows(CL.read_text())
        open_ = [k for k in mine if k in F and not (OUT / f'{nm(k)}_slow.json').exists() and k not in bad]       # claimed by M before a restart
        todo = open_ + [k for k in W + O if k not in C and k not in mine]
        if dry: print('named by linker and free', W, '\nnext', todo[:12], '\nfree of my list', len(todo)); return
        if not todo: say('no free field left in part B'); status('No free field left in part B.'); push([ST], 'Worker M: status'); return
        if now().time() >= STOP: say('18:15 reached, no new field'); status('18:15 UTC passed, no new field.'); push([ST], 'Worker M: status'); return
        if (REPO.parent / 'PAUSE-M').exists(): say('paused'); return
        k = todo[0]
        if k not in mine:
            with open(CL, 'a') as f: f.write(f'{k[0]},{k[1]},{k[2]},{now():%Y-%m-%dT%H:%M:%SZ}\n')
            t = f'{now():%Y-%m-%dT%H:%M}'; push([CL], f'Worker M: claim {nm(k)}'); C = claims()
            if k in C and C[k][1][:16] <= t: say('also claimed by', C[k], '- given up', nm(k)); CL.write_text(''.join(l for l in open(CL) if not l.startswith(f'{k[0]},{k[1]},{k[2]},'))); push([CL], f'Worker M: gives up {nm(k)}, claimed by another worker first'); continue
        ok, dst = run(k); fails = 0 if ok else fails + 1
        if not ok: bad.add(k)
        status(f'Last field: {nm(k)}, {"done" if ok else "FAILED"}.'); push(dst + [ST], f'Worker M: field {nm(k)}' + ('' if ok else ' failed'))
        if fails >= 3: say('three failures in a row, stopping'); return


if __name__ == '__main__': main('--dry' in sys.argv)
