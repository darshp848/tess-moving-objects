"""predicted places of my peaks in other sectors with session P's code. box.py FIELD MODE PART X Y S1,S2,..."""
import sys, json; sys.path[:0] = ['/home/user/revp/tools/p']
import numpy as np, lite, ahead, link_all
f, mode, part = sys.argv[1:4]; xy = [tuple(map(float, a.split(','))) for a in sys.argv[4].split(';')]; S = list(map(int, sys.argv[5].split(',')))
J = json.load(open(f'/home/user/tess-moving-objects/results/{part}/{f}' + ('_slow' if mode == 'slow' else '') + '.json')); F = lite.Lite(J, mode); F.cen = lite.link.frame_at(*F.w.all_pix2world([[1023.5, 1023.5]], 0)[0]); F.key = (f, mode)
ahead.headers(S)
for x, y in xy:
    h = min(J['peaks']['fwd'], key=lambda h: np.hypot(h['x'] - x, h['y'] - y)); t = F.track(h); t.update(h=h, delta=h['delta'], key=(f, mode), dir='fwd', known=None, V=link_all.vest(J, h)[0], n=0); t.setdefault('sector', J['sector'])
    print(f, mode, round(h['x'], 1), round(h['y'], 1), 'z', round(h['z'], 1))
    for r in ahead.ahead(t, S): print('   ', r)
