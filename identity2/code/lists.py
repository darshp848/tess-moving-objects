"""Published lists -> work/pub.pkl: name -> dict(src, t (JD TDB), obs, ra, dec, mag). O OrbitSift v6, G Giorgi S4+S5. M: MPC objects with a short arc or U 6 to 9, orbit places at first and last date -> work/mpc.pkl"""
import csv, gzip, pickle, glob, datetime as dt, numpy as np, core
from core import DL
iso = lambda s: 2440587.5 + dt.datetime.fromisoformat(s.replace('Z', '+00:00')).timestamp() / 86400
W = DL.parent / 'work'; W.mkdir(exist_ok=True); O = {}; skip = {}
files = sorted(glob.glob(str(DL / 'sift/x/anc/*.psv')))
for f in files:                                              # sorted by date, so a later file overwrites an earlier one
    head = None
    for l in open(f, encoding='utf8'):
        if l[0] in '#!' or not l.strip(): head = None if l[0] in '#!' else head; continue
        q = [x.strip() for x in l.rstrip('\n').split('|')]
        if 'obsTime' in q: head = q; continue
        r = dict(zip(head, q)); n = r.get('trkSub') or r.get('provID') or r['permID']; j = iso(r['obsTime'].strip()); st = r['stn'].strip()
        if st == '273': o = core.earth(core.utc2tdb([j])) + np.array([[float(r[f'pos{k}']) for k in (1, 2, 3)]]) / core.AU
        else: o = core.ground(j, st)
        if o is None: skip[st] = skip.get(st, 0) + 1; continue
        O.setdefault('O:' + n, {})[round(j, 5)] = (float(core.utc2tdb(j)), o[0], float(r['ra']), float(r['dec']), float(r.get('mag') or 'nan'))
G = {}
for f in ('Table_S5_linked_detections.csv', 'Table_S4_L2_astrometry.csv'):
    for r in csv.DictReader(open(DL / 'giorgi' / f)):
        j = float(r.get('mjd_mid_utc')) + 2400000.5; o = core.ground(j, r['station'])
        if o is None: skip[r['station']] = skip.get(r['station'], 0) + 1; continue
        G.setdefault('G:' + r['catalogue_name'], {})[round(j, 4)] = (float(core.utc2tdb(j)), o[0], float(r['ra_deg']), float(r['dec_deg']), float(r['mag'] or 'nan'))
pub = {n: dict(zip(('t', 'obs', 'ra', 'dec', 'mag'), map(np.array, zip(*[v for _, v in sorted(d.items())])))) for n, d in {**O, **G}.items()}
name = {('G:' + r['catalogue_name']): (r['mpc_designation'] or r['post_link_designation'], r['other_search_id'], r['category_catalogue']) for r in csv.DictReader(open(DL / 'giorgi/Table_S1_catalogue.csv'))}
pickle.dump(dict(pub=pub, name=name), open(W / 'pub.pkl', 'wb')); print('O names', len(O), 'positions', sum(map(len, O.values())), '| G names', len(G), 'positions', sum(map(len, G.values())), '| stations without coordinates', skip)
B = {c: i for i, c in enumerate('0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz')}; M = []; ep = {}
for l in gzip.open(DL / 'mpc/MPCORB.DAT.gz', 'rt', encoding='latin1'):
    if len(l) < 202 or l[0] == '-': continue
    try: e, a = float(l[70:79]), float(l[92:103])
    except ValueError: continue
    short = 'days' in l[127:136]; U = l[105]
    if not ((a > 5.5 and a * (1 - e) > 4.5) or e >= 1) or not (short or U in '6789'): continue
    s = l[20:25]; jd = dt.date({'I': 18, 'J': 19, 'K': 20}[s[0]] * 100 + int(s[1:3]), B[s[3]], B[s[4]]).toordinal() + 1721424.5; last = dt.date(int(l[194:198]), int(l[198:200]), int(l[200:202])).toordinal() + 1721425.
    first = last - float(l[127:131]) if short else last; i, om, w, m = (np.radians(float(l[p:q])) for p, q in ((59, 68), (48, 57), (37, 46), (26, 35))); E = m
    if e >= 1: continue
    for _ in range(80): E -= (E - e * np.sin(E) - m) / (1 - e * np.cos(E))
    x = a * np.array([np.cos(E) - e, np.sqrt(1 - e * e) * np.sin(E)]); n = np.sqrt(core.GM / a**3); v = a * n / (1 - e * np.cos(E)) * np.array([-np.sin(E), np.sqrt(1 - e * e) * np.cos(E)]); co, so, cw, sw, ci, si = np.cos(om), np.sin(om), np.cos(w), np.sin(w), np.cos(i), np.sin(i)
    R = np.array([[co * cw - so * sw * ci, -co * sw - so * cw * ci], [so * cw + co * sw * ci, -so * sw + co * cw * ci], [sw * si, cw * si]]); q = np.radians(23.4392911); Q = np.array([[1, 0, 0], [0, np.cos(q), -np.sin(q)], [0, np.sin(q), np.cos(q)]]); k = int(round(jd - core.TG))
    X = np.r_[Q @ R @ x + core.P[k, 0], Q @ R @ v + (core.P[k + 1, 0] - core.P[k - 1, 0]) / 2]; t = np.array([first, (first + last) / 2, last]); ob = core.earth(t); D = core.look(X, jd, t, ob, core.P, core.MASS)
    M.append(('M:' + l[166:194].strip(), t, D / np.linalg.norm(D, axis=1)[:, None], short, U, float(l[8:13] or 'nan') if l[8:13].strip() else np.nan, a, e, np.degrees(i), X, jd))
pickle.dump(M, open(W / 'mpc.pkl', 'wb')); print('M objects', len(M), 'arc in days', sum(m[3] for m in M))
