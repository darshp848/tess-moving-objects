import re, numpy as np, gzip
src = open('m.py').read(); rng = np.random.default_rng(3); Z = np.load('cloud.npz'); T, U = Z['T'], Z['U']; exec(src[src.index('def at(t):'):src.index('trk =')])
L = []; truth = []
for n, t in enumerate(rng.uniform(2455300, 2461390, 40)):
    o = rng.integers(1, 1001)
    for h in (0, .02, .045):
        u = at(t + h)[o]; u = u / np.linalg.norm(u); r = np.degrees(np.arctan2(u[1], u[0])) % 360 + rng.normal() * .15 / 3600 / np.sqrt(1 - u[2]**2); d = np.degrees(np.arcsin(u[2])) + rng.normal() * .15 / 3600
        day = np.datetime64('2000-01-01') + int(np.floor(t + h - 2451544.5)); f = (t + h - 2451544.5) % 1; H = r / 15; a = abs(d)
        rs = f"{int(H):02d} {int(H*60%60):02d} {H*3600%60:06.3f}"; ds = f"{'-' if d<0 else '+'}{int(a):02d} {int(a*60%60):02d} {a*3600%60:05.2f}"
        L.append(f"     P{n:06d}  C{str(day).replace('-',' ')}{f:.5f}".replace('0.', '.', 1) if False else '     ' + f"P{n:06d}" + '  C' + str(day).replace('-', ' ') + f"{f:.5f}"[1:] + ' ' + rs + ds + ' ' * 9 + '22.5 r      W84'); truth.append(n)
gzip.open('plant.gz', 'wt').write('\n'.join(L) + '\n'); print(L[0], len(L[0]))
open('mp.py', 'w').write(src.replace('itf.txt.gz', 'plant.gz').replace('near.json', 'nearp.json').replace('hits.json', 'hitsp.json').replace("for h in sorted(H[0.]): print(h)", "print(len({h[1] for h in H[0.]}), 'of 40 planted found', [h[7:9] for h in H[0.]][:6])"))
