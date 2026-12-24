"""Known-object check for the final orbit: by elements and by place on several dates.
Lists: MPC MPCORB.DAT and Distant.txt (downloaded today), JPL SBDB query (classes TNO, CEN), SkyDex repository CSV tables,
Giorgi Zenodo 25157200 Table S1. Two-body motion from each orbit's own epoch (good to arcminutes for distant objects)."""
import sys, json, gzip, csv, re, glob, numpy as np, requests
sys.path.insert(0, '/home/user/wt-s3/results/followup/code_F_s3'); import orbF as O
from astropy.time import Time
fit = sys.argv[1] if len(sys.argv) > 1 else 'ground7'; F = json.load(open(O.W / 'fits0.json'))[fit]; s = np.array(F['s']); me = {k: float(v[0]) for k, v in O.elements(s).items()}
def unpack(p):
    c = {'I': 1800, 'J': 1900, 'K': 2000}[p[0]] + int(p[1:3]); f = lambda ch: ord(ch) - 55 if ch.isalpha() else int(ch); return Time(f'{c}-{f(p[3]):02d}-{f(p[4]):02d}').jd
objs = []
def mpc(lines, src):
    n = 0
    for l in lines:
        if len(l) < 160 or not l[20:25].strip(): continue
        try: a = float(l[92:103]); e = float(l[70:79])
        except ValueError: continue
        if a * (1 + e) < 12: continue
        try: objs.append(dict(name=l[166:194].strip(), a=a, e=e, i=float(l[59:68]), node=float(l[48:57]), peri=float(l[37:46]), M=float(l[26:35]), epoch=unpack(l[20:25]), H=l[8:13].strip(), U=l[105], src=src)); n += 1
        except Exception: pass
    print(src, n, 'orbits with aphelion beyond 12 au', flush=True)
mpc(gzip.open(O.W / 'mpc/MPCORB.DAT.gz', 'rt', errors='replace'), 'MPCORB'); mpc(open(O.W / 'mpc/Distant.txt', errors='replace'), 'Distant')
for cl in ('TNO', 'CEN'):
    try:
        J = requests.get('https://ssd-api.jpl.nasa.gov/sbdb_query.api', timeout=120, headers={'User-Agent': 'research-client/1.0'}, params={'fields': 'pdes,prefix,epoch,e,a,i,om,w,ma,H,condition_code', 'sb-class': cl, 'full-prec': 'true'}).json(); n = 0
        for r in J.get('data', []):
            if None in r[2:9]: continue
            ep, e, a, i, om, w, ma = map(float, r[2:9])
            if e < 1 and a > 0: objs.append(dict(name=r[0], a=a, e=e, i=i, node=om, peri=w, M=ma, epoch=ep, H=r[9], U=r[10], src='JPL ' + cl)); n += 1
        print('JPL', cl, n, flush=True)
    except Exception as ex: print('JPL', cl, 'no answer', ex)
SYN = dict(a=['a_au', 'a'], e=['e'], i=['i_deg', 'i', 'inc_deg'], node=['node_deg', 'node'], peri=['peri_deg', 'peri', 'argp_deg', 'arg_per'], M=['M0_deg', 'M_deg', 'M0', 'mean_anomaly_deg', 'M'], Tp=['Tp'], epoch=['epoch_jd_tdb', 'epoch_jd', 'epoch_mjd_tdb', 'epoch_mjd', 'epoch', 'epoch_jd_tt'], H=['H_V', 'H_V_x05', 'H_r', 'H_mpc'])
NAME = ['id', 'label', 'object', 'name', 'candidate', 'desig', 'designation', 'code', 'target', 'catalogue_name', 'mpc_designation']
def load(f, src):
    n = 0
    try: rows = list(csv.DictReader(open(f, encoding='utf8', errors='replace')))
    except Exception: return 0
    for r in rows:
        g = {}
        for k, names in SYN.items():
            for c in names:
                try: g[k] = float(r[c]); break
                except (KeyError, TypeError, ValueError): pass
        if not all(k in g for k in ('a', 'e', 'i', 'node', 'peri')) or not 0 <= g['e'] < 1 or g['a'] <= 4: continue
        t = g.get('epoch')
        if t is not None and t < 1e5: t += 2400000.5
        if 'M' not in g and 'Tp' in g and t: T = g['Tp'] + (2400000.5 if g['Tp'] < 1e5 else 0); g['M'] = (t - T) * 0.9856076686 / g['a']**1.5
        objs.append(dict(name=next((r[c] for c in NAME if r.get(c)), '?'), a=g['a'], e=g['e'], i=g['i'], node=g['node'], peri=g['peri'], M=g.get('M') if t else None, epoch=t, H=g.get('H'), U='', src=src)); n += 1
    return n
print('Giorgi Table S1', load(O.W / 'ext/Table_S1_catalogue.csv', 'Giorgi Zenodo 25157200')); k = 0; nf = 0
for f in sorted(glob.glob(str(O.W / 'ext/skydex/findings/**/*.csv'), recursive=True)):
    import os
    if os.path.getsize(f) > 2e7: continue
    h = open(f, encoding='utf8', errors='replace').readline().strip().split(',')
    if all(any(c in h for c in SYN[q]) for q in ('a', 'e', 'i', 'node', 'peri')): k += load(f, 'SkyDex ' + f.split('/findings/')[1][:60]); nf += 1
print('SkyDex', k, 'orbits from', nf, 'tables', flush=True)
# ---- by elements
print('this orbit', {q: round(v, 4) for q, v in me.items()})
dn = lambda a, b: abs((a - b + 180) % 360 - 180)
el = [o for o in objs if abs(o['i'] - me['i']) < 1.5 and dn(o['node'], me['node']) < 6]
print('BY ELEMENTS: orbits within 1.5 deg in i and 6 deg in node:', len(el))
for o in el: print('   ', o['src'][:40], o['name'], 'a %.2f e %.3f i %.2f node %.2f peri %.1f M %s H %s U %s' % (o['a'], o['e'], o['i'], o['node'], o['peri'], o['M'], o['H'], o['U']))
# ---- by place
dates = ['2015-12-27', '2018-10-19', '2020-10-06', '2022-08-26', '2024-10-01', '2026-12-25']; mjd = Time(dates).mjd; jd, ob = O.obs_site(mjd, None); tn, S = O.propagate(s, jd.min() - 3, jd.max() + 3); ra0, de0, _ = O.sky(tn, S, jd, ob); ra0, de0 = ra0[:, 0], de0[:, 0]
P = [o for o in objs if o['M'] is not None and o['epoch']]; a = np.array([o['a'] for o in P]); e = np.array([o['e'] for o in P]); inc, node, peri, M0, ep = [np.radians([o[q] for o in P]) if q != 'epoch' else np.array([o[q] for o in P]) for q in ('i', 'node', 'peri', 'M', 'epoch')]
eps = O.EPS; su = O.sun(jd); sep = np.zeros((len(jd), len(P)))
for j in range(len(jd)):
    M = M0 + np.sqrt(O.GM / a**3) * (jd[j] - ep); E = M.copy()
    for _ in range(60): E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    x = a * (np.cos(E) - e); y = a * np.sqrt(1 - e * e) * np.sin(E); cw, sw, cn, sn_, ci, si = np.cos(peri), np.sin(peri), np.cos(node), np.sin(node), np.cos(inc), np.sin(inc)
    X = (cn * cw - sn_ * sw * ci) * x + (-cn * sw - sn_ * cw * ci) * y; Y = (sn_ * cw + cn * sw * ci) * x + (-sn_ * sw + cn * cw * ci) * y; Z = si * sw * x + si * cw * y
    q = np.c_[X, Y * np.cos(eps) - Z * np.sin(eps), Y * np.sin(eps) + Z * np.cos(eps)] + su[j] - ob[j]; q /= np.linalg.norm(q, axis=1)[:, None]
    u = np.array([np.cos(np.radians(de0[j])) * np.cos(np.radians(ra0[j])), np.cos(np.radians(de0[j])) * np.sin(np.radians(ra0[j])), np.sin(np.radians(de0[j]))]); sep[j] = np.degrees(np.arccos(np.clip(q @ u, -1, 1)))
print('BY PLACE: %d orbits with a place along the orbit; dates' % len(P), dates); print('   this orbit, geocentre:', [(round(float(r), 4), round(float(d), 4)) for r, d in zip(ra0, de0)])
near = np.where(sep.min(0) < 2.0)[0]; print('   orbits within 2 deg on any date:', len(near))
for k in near[np.argsort(sep[:, near].min(0))][:40]: o = P[k]; print('    %-28s %-10s a %.2f e %.3f i %.2f H %s U %s  separation deg by date %s' % (o['name'][:28], o['src'][:10], o['a'], o['e'], o['i'], o['H'], o['U'], sep[:, k].round(2)))
print('   within 0.25 deg on two or more dates:', [(P[k]['name'], P[k]['src']) for k in np.where((sep < .25).sum(0) >= 2)[0]])
nomean = [o for o in objs if o['M'] is None or not o['epoch']]; print('orbits without a place along the orbit (elements only):', len(nomean), 'of which near in i and node:', [(o['name'], o['a'], o['i'], o['node']) for o in nomean if abs(o['i'] - me['i']) < 1.5 and dn(o['node'], me['node']) < 6])
json.dump(dict(date=str(Time.now().utc.iso), fit=fit, lists={k: sum(o['src'].startswith(k) for o in objs) for k in ('MPCORB', 'Distant', 'JPL TNO', 'JPL CEN', 'Giorgi', 'SkyDex')}, by_elements=el, near_by_place=[dict(P[k], sep_deg=sep[:, k].round(3).tolist()) for k in near], dates=dates, places=[(float(r), float(d)) for r, d in zip(ra0, de0)]), open(O.W / 'known_F.json', 'w'), indent=1, default=str)
