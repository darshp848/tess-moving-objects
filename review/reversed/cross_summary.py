"""Summary of crossing.py: asteroid dose on real peak paths against the same paths shifted by 100 and 200 px.
  python review/reversed/cross_summary.py"""
import json, glob, numpy as np, pandas as pd
R = []
import sys
DIR = sys.argv[1] if len(sys.argv) > 1 else 'cross'      # 'cross3': radius 3 px, masked bright asteroids included, z >= 7.5 only
for f in sorted(glob.glob(f'/home/user/work-r/reversed/{DIR}/*.json')):
    d = json.load(open(f))
    for p in d['peaks']: R.append(dict(field=d['field'], **{k: v for k, v in p.items() if k != 'top'}, top=p.get('top')))
R = pd.DataFrame(R); R = R[~((R.dir == 'fwd') & R.is_known)]; print(R.field.nunique(), 'fields', len(R), 'peaks (z >= 6.5, pass the cuts, forward without known ones)')
R['ctl'] = R[['dose100', 'dose-100', 'dose200', 'dose-200']].mean(1); R['nctl'] = R[['n100', 'n-100', 'n200', 'n-200']].mean(1); R['maxctl'] = R[['max100', 'max-100', 'max200', 'max-200']].mean(1)
def line(nm, q):
    if not len(q): return
    b = lambda c, lim: (q[c] > lim).mean()
    ctl = np.r_[q['dose100'], q['dose-100'], q['dose200'], q['dose-200']]; mctl = np.r_[q['max100'], q['max-100'], q['max200'], q['max-200']]
    print(f"{nm:34s} n={len(q):4d} | mean dose on path {q.dose0.mean():.3f}, shifted {ctl.mean():.3f} | share with one object giving dose > 0.15: on path {b('max0', .15):.3f}, shifted {(mctl > .15).mean():.3f} | > 0.3: {b('max0', .3):.3f}, {(mctl > .3).mean():.3f} | crossings per path {q.n0.mean():.2f}, shifted {q.nctl.mean():.2f}")
for thr, nm in ((6.5, 'z >= 6.5'), (7.5, 'z >= 7.5')):
    q = R[R.z >= thr]; print('--', nm)
    for d in ('fwd', 'rev'):
        line(f'{d} all speeds', q[q.dir == d]); line(f'{d} below 14 px/day', q[(q.dir == d) & (q.speed < 14)]); line(f'{d} 14 px/day and more', q[(q.dir == d) & (q.speed >= 14)])
q = R[(R.z >= 6.5) & (R.speed >= 14)]
for d in ('fwd', 'rev'):
    a = q[q.dir == d]; n1 = int((a.max0 > .15).sum()); ctl = np.r_[a['max100'], a['max-100'], a['max200'], a['max-200']]; e = (ctl > .15).mean() * len(a)
    print(f'{d} >= 14 px/day: {n1} of {len(a)} peaks have a single crossing with dose > 0.15 (about 0.2 in z); expected from shifted paths {e:.1f}; excess {n1 - e:.1f}')
print('-- forward peaks z >= 7.5 without a known object, with their strongest crossings')
for _, r in R[(R.dir == 'fwd') & (R.z >= 7.5)].sort_values(['field', 'z']).iterrows(): print(f"  {r.field} x {r.x:.0f} y {r.y:.0f} z {r.z:.1f} speed {r.speed:.1f} dose {r.dose0:.2f} (shifted mean {r.ctl:.2f})", r.top)
