"""One of our orbits against ALL distant MPC orbits (a > 5.5 au, any arc), Giorgi's state vectors, elements in Han et al. and the orbits printed in the OrbitSift paper. allmpc.py A13"""
import sys, gzip, json, csv, re, subprocess, datetime as dt, numpy as np, core
g = sys.argv[1]; o = json.load(open('../data/ground_orbits.json'))[g]; X0 = np.array(o['state']); t0 = o['epoch']; el = core.elements(X0, t0); print(g, {k: round(float(v), 4) for k, v in el.items()})
B = {c: i for i, c in enumerate('0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz')}; D = [2456324.5, 2457432.5, 2458855.5, 2460676.5, 2461390.5]; ob = core.earth(np.array(D)); rd = lambda t: float(np.round(t - core.TG) + core.TG); u = lambda X, t: (lambda d: d / np.linalg.norm(d, axis=1)[:, None])(core.look(np.r_[X[:3] + (rd(t) - t) * X[3:], X[3:]], rd(t), np.array(D), ob, core.P, core.MASS)); me = u(X0, t0); R = []; n = 0
pole = lambda i, O: np.array([np.sin(np.radians(i)) * np.sin(np.radians(O)), -np.sin(np.radians(i)) * np.cos(np.radians(O)), np.cos(np.radians(i))]); pm = pole(el['i'], el['node'])
for l in gzip.open(core.DL / 'mpc/MPCORB.DAT.gz', 'rt', encoding='latin1'):
    try: e, a = float(l[70:79]), float(l[92:103])
    except ValueError: continue
    if a <= 5.5 or e >= 1: continue
    s = l[20:25]
    try: jd = dt.date({'I': 18, 'J': 19, 'K': 20}[s[0]] * 100 + int(s[1:3]), B[s[3]], B[s[4]]).toordinal() + 1721424.5
    except (KeyError, ValueError): continue
    i, om, w, m = (np.radians(float(l[p:q])) for p, q in ((59, 68), (48, 57), (37, 46), (26, 35))); E = m; n += 1
    for _ in range(80): E -= (E - e * np.sin(E) - m) / (1 - e * np.cos(E))
    x = a * np.array([np.cos(E) - e, np.sqrt(1 - e * e) * np.sin(E)]); v = np.sqrt(core.GM / a) / (1 - e * np.cos(E)) * np.array([-np.sin(E), np.sqrt(1 - e * e) * np.cos(E)]); co, so, cw, sw, ci, si = np.cos(om), np.sin(om), np.cos(w), np.sin(w), np.cos(i), np.sin(i); M = np.array([[co * cw - so * sw * ci, -co * sw - so * cw * ci], [so * cw + co * sw * ci, -so * sw + co * cw * ci], [sw * si, cw * si]]); q = np.radians(23.4392911); Q = np.array([[1, 0, 0], [0, np.cos(q), -np.sin(q)], [0, np.sin(q), np.cos(q)]]); k = int(round(jd - core.TG))
    if not 100 < k < len(core.P) - 100: continue
    y = np.r_[Q @ M @ x + core.P[k, 0], Q @ M @ v + (core.P[k + 1, 0] - core.P[k - 1, 0]) / 2]; d = np.degrees(np.arccos(np.clip((u(y, jd) * me).sum(1), -1, 1))); R.append((float(d.min()), d.round(2).tolist(), l[166:194].strip(), round(a, 1), round(e, 2), round(float(np.degrees(i)), 2), l[123:136].strip(), float(np.degrees(np.arccos(min(1, pole(np.degrees(i), np.degrees(om)) @ pm))))))
R.sort(); print(n, 'MPC orbits; nearest on', D); [print('  ', r) for r in R[:4]]; print('nearest plane:'); [print('  ', round(r[7], 2), r[2:7], 'sky', r[1]) for r in sorted(R, key=lambda r: r[7])[:5]]
G = [r for r in csv.DictReader(open(core.DL / 'giorgi/Table_S1_catalogue.csv'))]; q = []
for r in G:
    if r['x_au']: d = np.degrees(np.arccos(np.clip((u(np.array([float(r[k]) for k in ('x_au', 'y_au', 'z_au', 'vx_au_d', 'vy_au_d', 'vz_au_d')]), float(r['epoch_mjd_tdb']) + 2400000.5) * me).sum(1), -1, 1))); q.append((float(d.min()), d.round(2).tolist(), r['catalogue_name'], r['a_au'], r['e'], r['i_deg']))
q.sort(); print(len(q), 'Giorgi orbits; nearest', q[:3])
h = subprocess.run(['git', 'show', 'origin/known-desk:tools/k/han_elements.csv'], capture_output=True, text=True, cwd='../..').stdout; print('Han et al.:'); [print('  ', r) for r in h.splitlines() if re.search(r'(,1[789]\.|,2[01]\.|name)', r)]
