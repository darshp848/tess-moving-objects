"""Check of the 'groups of nights' table: really move a group and fit again. python tools/shift_check.py MPCDIR"""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); import splits as S, numpy as np
for x, y in (('A14', '2009'), ('A14', '2018'), ('A11', '2014'), ('A32', '2021'), ('A13', '2017-11'), ('A5', '2016')):
    q = S.read(f'{sys.argv[1]}/{x}.json'); f0 = q.fit(); g = np.array([u.startswith(y) for u in q.utc]); out = []
    for r in (1, 3, 10, 30, 100):
        L = []
        for th in np.arange(0, 360, 30):
            c = np.cos(np.radians(q.de)); a = np.radians(th); s = S.Obj(q.utc, q.stn, q.ra + g * r * np.cos(a) / 3600 / c, q.de + g * r * np.sin(a) / 3600, q.sr, q.sd); f = s.fit(start=f0[0]); e = s.el(f[0]); L.append((f[1] - f0[1], th, e['a'], e['e']))
        m = min(L); out.append(f'{r}": best {m[0]:+.1f} (a {m[2]:.1f}, e {m[3]:.2f}), median {np.median([l[0] for l in L]):+.1f}, worst {max(L)[0]:+.1f}')
    print(x, y, 'chi-square rise when the group is moved by', ' | '.join(out), flush=True)
