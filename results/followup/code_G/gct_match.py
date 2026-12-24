"""Session G: can any orbit in a SkyDex clone (a, e, i, node, peri; place along the orbit left free, as the GCT list gives none) pass through two
measured places of one of our objects?   gct_match.py CLONE MJD1 RA1 DEC1 MJD2 RA2 DEC2 [TOL1_ARCSEC TOL2_ARCSEC]
Two-body, heliocentric, seen from Earth's centre. For each orbit the mean anomaly is chosen so that it passes nearest to place 1 at time 1; then place 2 is
predicted with no freedom. The catalogue's epoch and centre are not given, so tolerances are loose (default 120 and 600 arcsec) and a hit needs a closer look."""
import sys, os, csv, math, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../code_F')); import nb
csv.field_size_limit(10**8); root = sys.argv[1]; t1, a1, d1, t2, a2, d2 = map(float, sys.argv[2:8]); tol1 = float(sys.argv[8]) if len(sys.argv) > 8 else 120.; tol2 = float(sys.argv[9]) if len(sys.argv) > 9 else 600.
SYN = dict(a=['a_au', 'a'], e=['e', 'ecc'], i=['i_deg', 'i', 'inc_deg', 'inc', 'incl'], node=['node_deg', 'node', 'omega_node_deg', 'om'], peri=['peri_deg', 'peri', 'argp_deg', 'arg_per', 'w'])
NAME = ['id', 'label', 'object', 'name', 'candidate', 'desig', 'designation', 'code', 'target', 'catalogue_name', 'mpc_designation']
def val(low, names):
    for c in names:
        if c in low:
            try: return float(low[c])
            except (TypeError, ValueError): pass
    return None
O = {}
for d, _, fs in os.walk(root):
    if '.git' in d: continue
    for f in fs:
        if not f.lower().endswith('.csv'): continue
        p = os.path.join(d, f)
        try:
            with open(p, encoding='utf8', errors='replace', newline='') as h:
                for r in csv.DictReader(h):
                    low = {k.lower().strip(): v for k, v in r.items() if k}; g = {k: val(low, v) for k, v in SYN.items()}
                    if None in g.values() or not (4 < g['a'] < 2000 and 0 <= g['e'] < .995): continue
                    nm = next((low[c] for c in NAME if low.get(c)), '?'); O.setdefault((nm, round(g['a'], 2), round(g['i'], 2), round(g['node'], 1)), (g, os.path.relpath(p, root)))
        except Exception: pass
print('orbits with five elements (distinct):', len(O))
def unit(ra, de): ra, de = math.radians(ra), math.radians(de); return np.array([math.cos(de) * math.cos(ra), math.cos(de) * math.sin(ra), math.sin(de)])
def helio(g, M):
    """Equatorial heliocentric positions for mean anomalies M (deg, array)."""
    e = g['e']; M = np.radians(M); E = M + e * np.sin(M)
    for _ in range(30): E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    x, y = g['a'] * (np.cos(E) - e), g['a'] * math.sqrt(1 - e * e) * np.sin(E); i, Om, w = map(math.radians, (g['i'], g['node'], g['peri']))
    P = np.array([math.cos(Om) * math.cos(w) - math.sin(Om) * math.sin(w) * math.cos(i), math.sin(Om) * math.cos(w) + math.cos(Om) * math.sin(w) * math.cos(i), math.sin(w) * math.sin(i)])
    Q = np.array([-math.cos(Om) * math.sin(w) - math.sin(Om) * math.cos(w) * math.cos(i), -math.sin(Om) * math.sin(w) + math.cos(Om) * math.cos(w) * math.cos(i), math.cos(w) * math.sin(i)])
    return (np.outer(x, P) + np.outer(y, Q)) @ nb.ROT
ob1 = (nb.earth(t1) - nb.body(10, t1)).ravel(); ob2 = (nb.earth(t2) - nb.body(10, t2)).ravel(); u1, u2 = unit(a1, d1), unit(a2, d2); hits = []
def sep(X, ob, u): d = X - ob; d /= np.linalg.norm(d, axis=1)[:, None]; return np.degrees(np.arccos(np.clip(d @ u, -1, 1))) * 3600
for (nm, *_), (g, p) in O.items():
    M = np.arange(0, 360, .25); s = sep(helio(g, M), ob1, u1); m = M[s.argmin()]
    for st in (.25, .01, .0004): M = m + np.linspace(-st, st, 51); s = sep(helio(g, M), ob1, u1); m = M[s.argmin()]
    s1 = s.min(); n = math.degrees(math.sqrt(nb.K2 / g['a'] ** 3)); X2 = helio(g, np.array([m + n * (t2 - t1)])); s2 = sep(X2, ob2, u2)[0]; hits.append((s1, s2, nm, g, p, float(np.linalg.norm(helio(g, np.array([m]))))))
hits.sort(key=lambda h: h[0] + h[1]); n = 0
for s1, s2, nm, g, p, r in hits:
    if (s1 < tol1 and s2 < tol2) or n < 4: n += 1; print('  %s place 1: %.0f", place 2: %.0f"  %s  a %.2f e %.3f i %.2f node %.2f peri %.2f r %.1f  [%s]' % ('HIT ' if s1 < tol1 and s2 < tol2 else 'near', s1, s2, str(nm)[:28], g['a'], g['e'], g['i'], g['node'], g['peri'], r, p[:70]))
print('hits:', sum(1 for h in hits if h[0] < tol1 and h[1] < tol2))
