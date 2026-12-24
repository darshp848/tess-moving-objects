"""search.field with the same matching rule, but the known list read once and prefiltered by place (for asteroid-rich fields).
Only objects within 400 px of the peak at mid-sector are passed to the unchanged match(); the rule itself is not touched."""
import sys, functools, numpy as np
from search import known, field
_load = functools.lru_cache(maxsize=4)(known.load_known)
_match = known.match
near = {}
def match(sector, cam, ccd, t, x, y, vx, vy, **k):
    K = _load(sector, cam, ccd)
    if (sector, cam, ccd) not in near: near[(sector, cam, ccd)] = np.array([[o['x'], o['y']] for o in K], float)
    P = near[(sector, cam, ccd)]; i = np.where(np.hypot(P[:, 0] - x, P[:, 1] - y) < 400)[0]
    known.load_known = lambda *a, **q: [K[j] for j in i]
    try: return _match(sector, cam, ccd, t, x, y, vx, vy, **k)
    finally: known.load_known = _load
known.match = match
# pictures only for the first six peaks of each direction (an asteroid field has over a thousand)
_pic = field.vet.picture
count = {}
def picture(F, h, png, s, name):
    k = str(png).rsplit('_', 1)[0]; count[k] = count.get(k, 0) + 1
    return _pic(F, h, png, s, name) if count[k] <= 6 else dict(V=float('nan'), shape=float('nan'))
field.vet.picture = picture
if __name__ == '__main__':
    a = list(map(int, sys.argv[1:4]))
    for m in ('fast', 'slow'): field.main(*a, sys.argv[4], keep=True, mode=m)
