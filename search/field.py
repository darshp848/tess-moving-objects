"""Run one CCD-sector from download to vetted peak list.  python -m search.field SECTOR CAM CCD PART

Writes results/part-PART/sSSSS_C_D.json (counts forward and reversed, depth, all peaks z >= 6.3) and a picture
for every peak at or above the protocol threshold. Every step is skipped if its output exists, so a run that
dies can be started again with the same command. The big cubes are deleted at the end.
"""
import json, sys, time, shutil, numpy as np, traceback
from pathlib import Path
from . import load, clean, stack, report, depth, vet, cuts, fast
from .known import load_known
THR = cuts.THR
ROOT = Path(__file__).resolve().parent.parent


def tidy(sec, cam, ccd):
    d = ROOT / 'data' / f's{sec:04}_{cam}_{ccd}'; s = ROOT / 'data' / 'small' / d.name
    if not d.exists(): return
    s.mkdir(parents=True, exist_ok=True)
    for q in d.iterdir():
        if q.name.startswith('peaks') or q.suffix == '.json': shutil.copy(q, s)
    shutil.rmtree(d)


def main(sec, cam, ccd, part='a', keep=False, mode='fast', dep=True, nxt=None):
    name = f's{sec:04}_{cam}_{ccd}'; out = ROOT / 'results' / f'part-{part}'; out.mkdir(parents=True, exist_ok=True); f = out / (name + ('' if mode == 'fast' else '_' + mode) + '.json')
    if f.exists(): print('already done', f); return json.load(open(f))
    t0 = time.time()
    fast.wait_ahead(sec, cam, ccd)      # a load of this field that is under way
    free = shutil.disk_usage(ROOT).free / 1e9
    if free < 17 and not (ROOT / 'data' / name / 'cube.npy').exists(): raise SystemExit(f'only {free:.0f} GB free, a field needs 17')
    side = fast.known_aside(sec, cam, ccd) if fast.on('load') else None      # the list of known objects is made while the frames load
    d = load.main(sec, cam, ccd); T = dict(load=time.time() - t0); a = time.time()
    if side: side.wait()
    K = load_known(sec, cam, ccd); T['known'] = time.time() - a
    if nxt and fast.on('ahead') and shutil.disk_usage(ROOT).free / 1e9 > 16: fast.ahead(*nxt)
    a = time.time()
    if not (d / f't_{mode}.json').exists(): clean.run(d, mode)
    T['clean'] = time.time() - a; a = time.time(); stack.run(d, mode); T['search'] = time.time() - a; a = time.time()
    dp = d / f'depth_{mode}.json'
    if dep and not dp.exists(): json.dump(depth.run(d, mode), open(dp, 'w'))
    D = json.load(open(dp)) if dep else {}; D.pop('all', None); T['depth'] = time.time() - a; a = time.time()
    R = report.summary(d, mode, zmin=6.0); F = stack.Field(d, mode); cand = []
    for s, n in ((1, 'fwd'), (-1, 'rev')):
        for i, h in enumerate([h for h in R[n] if h['good'] and h['z'] >= THR]):
            v = vet.picture(F, h, out / f'{name}_{mode}_{n}{i+1}.png', s, f'{name} {n}'); h['vet'] = v
            if s > 0: cand.append(h)
    count = {n: {str(t): int(sum(h['good'] and h['z'] >= t for h in H)) for t in (6.5, 6.75, 7, 7.25, 7.5, 7.75, 8, 9)} for n, H in R.items()}
    raw = {n: {str(t): int(sum(h['z'] >= t for h in H)) for t in (7, 7.5, 8)} for n, H in R.items()}
    truth = [dict(name=o['name'], V=o['V'], rate=o['rate_px_day'], r=o['r_au'], x=o['x'], y=o['y'], on_chip=o['on_chip'],
                  z=max([h['z'] for h in R['fwd'] if o['name'] in [q['name'] for q in h.get('known', [])]], default=None)) for o in K if o['V'] < 22.5 and stack.geom.RANGES[mode]['rate'][0] <= o['rate_px_day'] <= stack.geom.RANGES[mode]['rate'][1]]
    T['report'] = time.time() - a; T = T if fast.on('report') else {k: v for k, v in T.items() if k not in ('known', 'report')}; m = F.meta; res = dict(sector=sec, cam=cam, ccd=ccd, mode=mode, frames=m['frames'], bins=len(F.t), tref=F.tref, seconds={k: round(v) for k, v in T.items()}, threshold=THR, noisy=bool(count['rev']['7.5'] > 10), count=count, raw=raw, depth=D,
                           known_in_range=truth, tiles={n: len(json.load(open(d / f'peaks_{mode}_{n}.json'))) for n in ('fwd', 'rev')},
                           peaks={n: [{k: v for k, v in h.items()} for h in H if h['z'] >= 6.5] for n, H in R.items()})
    out.mkdir(parents=True, exist_ok=True); json.dump(res, open(f, 'w'), default=float)
    print('FIELD', name, 'fwd', count['fwd'], 'rev', count['rev'], 'depth S/N(20.5)', D.get('sn'), 'time', res['seconds'])
    for h in cand: print('  PEAK', f"z {h['z']:.1f} x {h['x']:.1f} y {h['y']:.1f} v {h['vx']:.2f} {h['vy']:.2f} V {h['vet']['V']:.1f} shape {h['vet']['shape']:.2f}", h.get('known'))
    for o in truth: print('  KNOWN', o)
    if not keep: tidy(sec, cam, ccd)
    return res


if __name__ == '__main__':
    nxt = [list(map(int, v[5:].split(','))) for v in sys.argv if v.startswith('next=')]; nxt = nxt[0] if nxt else None      # next=S,CAM,CCD: loaded meanwhile (TESS_FAST)
    a = list(map(int, sys.argv[1:4])); part = sys.argv[4] if len(sys.argv) > 4 else 'a'; modes = [m for m in ('fast', 'slow') if m in sys.argv[5:]] or ['fast', 'slow']
    for m in modes: main(*a, part, keep=True, mode=m, nxt=nxt if m == modes[0] else None)
    if 'keep' not in sys.argv: tidy(*a)
