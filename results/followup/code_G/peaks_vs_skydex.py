"""Session G: every forward peak with z >= ZMIN in the *_known.json files of all survey branches against the SkyDex orbits (place along the orbit free).
peaks_vs_skydex.py CLONE[,DIR2,...] OUT.csv [ZMIN]   (several folders of tables, comma-separated: SkyDex clone, Giorgi tables)   Uses the first and last point of the saved TESS track (seen from TESS; compared from Earth's centre, so
tolerances are 200 and 700 arcsec; beyond 15 au the difference is below 35 arcsec). A HIT is only a pointer: it needs the closer test (joint orbit, brightness)."""
import sys, os, csv, json, math, subprocess, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../code_F')); import nb
csv.field_size_limit(10**8); root, outf = sys.argv[1], sys.argv[2]; ZMIN = float(sys.argv[3]) if len(sys.argv) > 3 else 7.5; REPO = '/home/user/tess-moving-objects'
SYN = dict(a=['a_au', 'a'], e=['e', 'ecc'], i=['i_deg', 'i', 'inc_deg', 'inc', 'incl'], node=['node_deg', 'node', 'om'], peri=['peri_deg', 'peri', 'argp_deg', 'arg_per', 'w'])
NAME = ['id', 'label', 'object', 'name', 'candidate', 'desig', 'designation', 'code', 'target', 'catalogue_name', 'mpc_designation']
def val(low, names):
    for c in names:
        if c in low:
            try: return float(low[c])
            except (TypeError, ValueError): pass
    return None
O = {}
for d, _, fs in [w for rt in root.split(',') for w in os.walk(rt)]:
    if '.git' in d: continue
    for f in fs:
        if not f.lower().endswith('.csv'): continue
        p = os.path.join(d, f)
        try:
            with open(p, encoding='utf8', errors='replace', newline='') as h:
                for r in csv.DictReader(h):
                    low = {k.lower().strip(): v for k, v in r.items() if k}; g = {k: val(low, v) for k, v in SYN.items()}
                    if None in g.values() or not (4 < g['a'] < 2000 and 0 <= g['e'] < .995): continue
                    nm = next((low[c] for c in NAME if low.get(c)), '?'); O.setdefault((nm, round(g['a'], 2), round(g['i'], 2), round(g['node'], 1)), (g, p[-80:], low.get('mpc_designation', '')))
        except Exception: pass
OL = list(O.items()); print('SkyDex orbits:', len(OL), flush=True)
def unit(ra, de): ra, de = math.radians(ra), math.radians(de); return np.array([math.cos(de) * math.cos(ra), math.cos(de) * math.sin(ra), math.sin(de)])
def basis(g):
    i, Om, w = map(math.radians, (g['i'], g['node'], g['peri']))
    P = np.array([math.cos(Om) * math.cos(w) - math.sin(Om) * math.sin(w) * math.cos(i), math.sin(Om) * math.cos(w) + math.cos(Om) * math.sin(w) * math.cos(i), math.sin(w) * math.sin(i)])
    Q = np.array([-math.cos(Om) * math.sin(w) - math.sin(Om) * math.cos(w) * math.cos(i), -math.sin(Om) * math.sin(w) + math.cos(Om) * math.cos(w) * math.cos(i), math.cos(w) * math.sin(i)]); return P @ nb.ROT, Q @ nb.ROT
B = [basis(g) for _, (g, _, _) in OL]
def helio(k, M):
    g = OL[k][1][0]; e = g['e']; M = np.radians(M); E = M + e * np.sin(M)
    for _ in range(25): E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    return np.outer(g['a'] * (np.cos(E) - e), B[k][0]) + np.outer(g['a'] * math.sqrt(1 - e * e) * np.sin(E), B[k][1])
def sep(X, ob, u): d = X - ob; d /= np.linalg.norm(d, axis=1)[:, None]; return np.degrees(np.arccos(np.clip(d @ u, -1, 1))) * 3600
POLE = np.array([np.cross(*b) for b in B])
def match(t1, a1, d1, t2, a2, d2):
    ob1 = (nb.earth(t1) - nb.body(10, t1)).ravel(); ob2 = (nb.earth(t2) - nb.body(10, t2)).ravel(); u1, u2 = unit(a1, d1), unit(a2, d2); out = []
    for k in range(len(OL)):
        g = OL[k][1][0]; M = np.arange(0, 360, .5); s = sep(helio(k, M), ob1, u1)
        if s.min() > 20000: continue
        m = M[s.argmin()]
        for st in (.5, .02, .0008): M = m + np.linspace(-st, st, 51); s = sep(helio(k, M), ob1, u1); m = M[s.argmin()]
        n = math.degrees(math.sqrt(nb.K2 / g['a'] ** 3)); s2 = sep(helio(k, np.array([m + n * (t2 - t1)])), ob2, u2)[0]; out.append((float(s.min()), float(s2), OL[k][0][0], g, float(np.linalg.norm(helio(k, np.array([m])))), OL[k][1][2]))
    return sorted(out, key=lambda h: h[0] + h[1])
br = [b.strip() for b in subprocess.run(['git', '-C', REPO, 'branch', '-r'], capture_output=True, text=True).stdout.split('\n') if 'survey-' in b or b.strip() == 'origin/lead']; seen = {}; rows = []
for b in br:
    for f in subprocess.run(['git', '-C', REPO, 'ls-tree', '-r', '--name-only', b], capture_output=True, text=True).stdout.split():
        if f.endswith('_known.json') and f.startswith('results/part') and os.path.basename(f) not in seen: seen[os.path.basename(f)] = (b, f)
print('files:', len(seen), flush=True)
for name, (b, f) in sorted(seen.items()):
    try: d = json.loads(subprocess.run(['git', '-C', REPO, 'show', f'{b}:{f}'], capture_output=True, text=True).stdout)
    except Exception: continue
    for h in d.get('fwd', []):
        if h.get('z', 0) < ZMIN or 'track' not in h: continue
        t = h['track']; cls = sorted({o['cls'] + ' ' + o['name'] for o in h.get('objects', []) if o['cls'] in ('MATCH', 'NEAR', 'REPORTED')}); weak = sorted({o['name'] for o in h.get('objects', []) if o['cls'] == 'WEAK'})
        m = match(t['btjd'][0] + 56999.5, t['ra'][0], t['dec'][0], t['btjd'][-1] + 56999.5, t['ra'][-1], t['dec'][-1]); hit = [x for x in m if x[0] < 200 and x[1] < 700]
        r = dict(branch=b.replace('origin/', ''), file=name.replace('_known.json', ''), x=round(h['x'], 1), y=round(h['y'], 1), z=round(h['z'], 1), rate_px=h.get('rate_px'), tool_d='; '.join(cls), tool_d_weak='; '.join(weak), skydex_hit='; '.join('%s %s (%.0f", %.0f", a %.2f e %.3f i %.2f r %.1f)' % (x[2], x[5], x[0], x[1], x[3]['a'], x[3]['e'], x[3]['i'], x[4]) for x in hit), nearest='%s (%.0f", %.0f")' % (m[0][2], m[0][0], m[0][1]) if m else '')
        rows.append(r); print(r['file'], r['x'], r['y'], 'z', r['z'], '| D:', r['tool_d'] or '-', '| SkyDex:', r['skydex_hit'] or ('none; nearest ' + r['nearest']), flush=True)
w = csv.DictWriter(open(outf, 'w', newline=''), fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
