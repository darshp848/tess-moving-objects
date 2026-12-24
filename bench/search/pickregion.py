"""Region = 1024x1024 window on the 128 px grid holding most catalogued slow objects (V<=22.5, 1-6 px/day, on the chip at
mid-sector). Uses the catalogue only. Ties: window whose centre is nearest the chip centre."""
import sys, json, numpy as np
sys.path.insert(0, '/opt/b/ours')
from search.known import load_known
def slow(sec, cam, ccd, tref, vmax=22.5):
    out = []
    for o in load_known(sec, cam, ccd):
        if o['V'] > vmax or not 1 <= o['rate_px_day'] <= 6 or not o.get('track'): continue
        A = np.array(o['track'])
        if not A[0, 0] <= tref <= A[-1, 0]: continue
        q = dict(o); q['xref'] = float(np.interp(tref, A[:, 0], A[:, 1])); q['yref'] = float(np.interp(tref, A[:, 0], A[:, 2])); out.append(q)
    return out
def pick(L, side=1024):
    b = None
    for y0 in range(0, 2048 - side + 1, 128):
        for x0 in range(0, 2048 - side + 1, 128):
            n = sum(x0 <= o['xref'] < x0 + side and y0 <= o['yref'] < y0 + side for o in L)
            k = (n, -np.hypot(x0 + side / 2 - 1024, y0 + side / 2 - 1024))
            if b is None or k > b[0]: b = (k, x0, y0)
    return b[1], b[2], b[0][0]
if __name__ == '__main__':
    s = list(map(int, sys.argv[1:4])); m = json.load(open(f'/opt/b/ours/data/s{s[0]:04}_{s[1]}_{s[2]}/meta.json')); t = [q['btjd'] for q in m['bins']]; tref = (t[0] + t[-1]) / 2
    L = slow(*s, tref)
    for o in L: print(o['name'], o['V'], o['rate_px_day'], o['r_au'], round(o['xref']), round(o['yref']))
    print(len(L), pick(L))
