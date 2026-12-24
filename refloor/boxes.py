"""Boxes in all sectors for open slow peaks, with tools/p/ahead.py of the linking desk. python refloor/boxes.py"""
import sys, json
sys.path[:0] = ['.', 'tools/p', 'tools/c']
import numpy as np, lite, ahead, link_all as A
from lite import known, ephem
TARGETS = [('C29', 's0003_1_1', 2022.9, 1983.5), ('C30', 's0013_1_2', 73.4, 1988.4), ('C31', 's0021_1_1', 1333.9, 1213.3), ('C6', 's0019_1_3', 53.1, 262.4), ('C34', 's0068_1_2', 1075.8, 1386.7), ('C36', 's0035_1_1', 1075.3, 648.2), ('C38', 's0027_1_2', 380.2, 1361.9),
           ('A21', 's0006_1_2', 548.0, 1259.1), ('A23', 's0002_1_1', 582.6, 791.5), ('S2_430', 's0002_1_1', 430., 932.), ('A25', 's0001_1_2', 682.3, 604.2), ('C9', 's0012_1_4', 917.3, 1765.0), ('C10', 's0019_1_1', 593.6, 1749.0), ('S1_950', 's0001_1_4', 950., 1504.), ('S1_308', 's0001_1_4', 308., 1154.), ('C47', 's0048_1_2', 629.7, 1664.7), ('C48', 's0029_1_1', 984.0, 527.7), ('C49', 's0060_1_1', 221.3, 665.3), ('C43', 's0005_1_1', 697.3, 1203.0), ('C15', 's0038_1_4', 1231.4, 1319.6)]
def one(a):
    who, f, x, y = a; J = lite.collect()[f, 'slow']['json']; L = lite.Lite(J, 'slow'); h = min(J['peaks']['fwd'], key=lambda h: np.hypot(h['x'] - x, h['y'] - y)); t = L.track(h); t.update(h=h, delta=h['delta'], key=(f, 'slow'), V=A.vest(J, h)[0], known=None)
    r = ahead.ahead(t, SECT); return [dict(q, who=who, src=f, z=h['z'], d1=h['delta'], V1=float(t['V']), vx1=h['vx'], vy1=h['vy'], px=h['x'], py=h['y'], sep=float(np.hypot(h['x'] - x, h['y'] - y))) for q in r]
if __name__ == '__main__':
    from multiprocessing import Pool
    SECT = [int(s) for s in sorted(known.mids()) if s < 200]; ahead.headers(SECT); lite.collect()
    with Pool(3) as p:
        out = []
        for r in p.imap_unordered(one, TARGETS): out += r; print(r[0]['who'] if r else '-', len(r), flush=True)
    json.dump(out, open('refloor/boxes.json', 'w'), default=float)
