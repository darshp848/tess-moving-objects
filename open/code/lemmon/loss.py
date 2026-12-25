"""Share of planted stars that would be lost, counted strictly: python loss.py. A copy counts as kept only if the search itself returns it within 3 arcsec and stronger than the best track of the true cloud, or if the search returned something stronger than the copy at another spot of the moved region (stray light there) and the copy at its own place is stronger than the best track of the true cloud. A copy that the search missed although it was stronger than what it returned is lost."""
import json, glob, os
def loss(r, k):
    on = r['sn']; q = r['planted'][k]['all']; clean = lost = stray = 0
    for v in q:
        s, d, t = v
        if d < 3: lost += s <= on; clean += s > on
        elif s >= t and t > on: stray += 1
        else: lost += 1
    return dict(kept=clean, stray_but_stronger=stray, lost=lost, of=len(q))
if __name__ == '__main__':
    for f in sorted(glob.glob(os.environ['S'] + '/g96/res/C*_45.json') + glob.glob(os.environ['S'] + '/g96/res_v2/C*_45.json')):
        r = json.load(open(f))
        if len(r['planted']['V']['all'][0]) == 3: print('old' if 'v2' in f else 'new', r['no'], r['sn'], 'V', loss(r, 'V'), 'V+0.7', loss(r, 'V+0.7'))
