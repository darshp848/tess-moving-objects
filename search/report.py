"""Turn peaks into a deduplicated candidate list, match to known objects, count forward and reversed."""
import json, sys, numpy as np
from pathlib import Path
from . import geom, cuts
from .stack import Field


def tracks_of(F, H, sign):
    out = []
    ts = np.linspace(F.t[0], F.t[-1], 9); R = F.obs(ts); tiles = {}
    for h in H:
        k = (h.get('tx'), h.get('ty'), int(h['x']) // 256, int(h['y']) // 256) if 'tx' not in h else (h['tx'], h['ty'])
        T = tiles.get(k) or tiles.setdefault(k, F.tile_of(h)); out.append(sign * T.path(h['delta'], h['va'], h['vb'], ts, R=R) + [h['x'], h['y']])
    return np.array(out).reshape(-1, 9, 2)


def dedupe(F, peaks, sign, zmin):
    """Peaks that pass the cuts go first, so that a stronger peak that fails them cannot remove a good one."""
    H = sorted([dict(h, tile=k, good=bool(cuts.good(h)), **cuts.stats(h)) for k, v in peaks.items() for h in v['hits'] if h['z'] >= zmin], key=lambda h: (not h['good'], -h['z']))
    X = tracks_of(F, H, sign); keep = []
    for i, h in enumerate(H):
        if any((np.hypot(*(X[i] - X[j]).T) < 6).sum() >= 2 for j in keep): continue    # shares part of a stronger track
        keep.append(i)
    return [H[i] for i in keep]


def summary(d, mode, tag='', zmin=5.8, out=None, known=True):
    d = Path(d); F = Field(d, mode, tag); res = {}; m = F.meta
    for s, n in ((1, 'fwd'), (-1, 'rev')):
        f = d / f'peaks_{mode}{tag}_{n}.json'
        if not f.exists(): continue
        H = dedupe(F, json.load(open(f)), s, zmin)
        for h in H:
            if s > 0 and known:
                from .known import match
                k = match(m['sector'], m['cam'], m['ccd'], F.tref, h['x'], h['y'], h['vx'], h['vy'])
                h['known'] = [dict(name=q['name'], V=q['V'], sep=round(float(q.get('sep_px', -1)), 1)) for q in k][:2]
        res[n] = H
    if out: json.dump(res, open(out, 'w'))
    return res


def show(res, zmin=6.0):
    for n, H in res.items():
        g = [h['z'] for h in H if h['good']]
        print(n, 'peaks>6:', sum(h['z'] > 6 for h in H), ' passing cuts by threshold', {t: int(sum(z >= t for z in g)) for t in (6, 6.25, 6.5, 6.75, 7, 7.5, 8)})
        for h in H[:400]:
            if h['z'] >= zmin and (h['good'] or h.get('known')): print(f"   {n} z {h['z']:.1f} x {h['x']:.0f} y {h['y']:.0f} v {h['vx']:.2f} {h['vy']:.2f} d {h['delta']:.1f} good {h['good']} chi {h['chi']:.1f} rest {h['rest']:.1f} {h.get('known') or ''}")


if __name__ == '__main__': show(summary(sys.argv[1], sys.argv[2], zmin=float(sys.argv[3]) if len(sys.argv) > 3 else 5.8), 6)
