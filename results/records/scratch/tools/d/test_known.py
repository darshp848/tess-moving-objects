"""Tests of known.py. Usage: test_known.py DATADIR horizons|empty  (positions of the first come from JPL, not from our orbits)"""
import sys, json, numpy as np
from concurrent.futures import ThreadPoolExecutor
from known import *
K = Known(sys.argv[1]); z = K.z; rng = np.random.default_rng(int(sys.argv[4]) if len(sys.argv) > 4 else 4)
def jpl(name, jd):
    cmd = f"'DES={name};'" if not name.startswith('(') else f"'{name[1:].split(')')[0]};'"
    t = horizons(COMMAND=cmd, OBJ_DATA='NO', MAKE_EPHEM='YES', EPHEM_TYPE='OBSERVER', CENTER="'500@-95'", TLIST=' '.join(f"'{x}'" for x in jd), TIME_TYPE='TT', QUANTITIES="'1,9'", CSV_FORMAT='YES', ANG_FORMAT='DEG', EXTRA_PREC='YES')
    if '$$SOE' not in t: return None
    L = [l.split(',') for l in t.split('$$SOE')[1].split('$$EOE')[0].strip().splitlines()]
    return np.array([[float(l[3]), float(l[4])] for l in L]), L[len(L)//2][5].strip()
if sys.argv[2] == 'horizons':
    H = z['H']; A = z['kind'] == 'A'; U = np.array([u if u.isdigit() else '9' for u in z['U']]).astype(int)
    pools = {'Centaur': A & (z['a'] > 5.5) & (z['a'] < 30) & (z['q'] > 5.3) & (H < 12), 'TNO': A & (z['a'] > 30) & (H < 6.5), 'Trojan': A & (abs(z['a']-5.2) < .15) & (H < 12),
             'main belt': A & (z['a'] > 2) & (z['a'] < 3.3) & (H < 17) & (U < 3), 'near-Earth': A & (z['q'] < 1.3) & (H < 19) & (U < 3), 'poor orbit': A & (z['a'] > 5.5) & (U >= 6)}
    jobs = []
    for p, m in pools.items():
        for i in rng.choice(np.flatnonzero(m), 15, False): jobs.append((p, i, rng.uniform(1340, 2030)))
    jobs = [j for n, j in enumerate(jobs) if n%2 == int(sys.argv[3])]
    jobs.append(('Centaur', int(np.flatnonzero(np.char.find(z['name'], '(54598)') >= 0)[0]), 1828.5))
    with ThreadPoolExecutor(4) as ex: E = list(ex.map(lambda j: jpl(str(z['name'][j[1]]), j[2]+2457000+np.linspace(-12, 12, 5)), jobs))
    out = []
    for (p, i, t), e in zip(jobs, E):
        if e is None: out.append(dict(pool=p, name=str(z['name'][i]), jpl=None)); continue
        tb = t+np.linspace(-12, 12, 5); own = [K.look(x, np.array([i]))[0] for x in tb]
        err = ang(np.array(own)[:, :3], vec(e[0][:, 0], e[0][:, 1]))*3600
        r = K.check(dict(id=str(z['name'][i]), btjd=tb.tolist(), ra=e[0][:, 0].tolist(), dec=e[0][:, 1].tolist()))
        c = [o['cls'] for o in r['objects'] if o['name'] == str(z['name'][i])]
        out.append(dict(pool=p, name=str(z['name'][i]), t=round(t, 1), U=str(z['U'][i]), err_arcsec=round(float(err.max()), 2), cls=c[0] if c else None, others=len(r['objects'])-len(c), rate=r['rate_px'], V=e[1]))
    for o in out: print(o)
    for p in pools:
        g = [o for o in out if o['pool'] == p and 'cls' in o]; x = [o['err_arcsec'] for o in g]
        print(p, 'n', len(g), 'median/max position error', np.median(x), max(x), 'arcsec; classes', {c: sum(o['cls'] == c for o in g) for c in {o['cls'] for o in g}})
    json.dump(out, open(f'test_horizons{sys.argv[3]}.json', 'w'), indent=0)
else:
    out = []; n = int(sys.argv[3]) if len(sys.argv) > 3 else 60
    jobs = []
    for _ in range(n):     # near opposition, within 24 deg of the ecliptic, moving roughly retrograde
        t = rng.uniform(1340, 2030); s = K.sun(t+2457000)-K.obs(t+2457000); lon = np.arctan2(s[1]*np.cos(EPSR := np.radians(23.4393))+s[2]*np.sin(EPSR), s[0])+np.pi+np.radians(rng.uniform(-12, 12)); b = np.radians(rng.uniform(-24, 24))
        u = np.array([np.cos(b)*np.cos(lon), np.cos(b)*np.sin(lon), np.sin(b)]); u = np.array([u[0], u[1]*np.cos(EPSR)-u[2]*np.sin(EPSR), u[1]*np.sin(EPSR)+u[2]*np.cos(EPSR)])
        ra, dec = radec(u); w = np.array([np.sin(lon), -np.cos(lon), 0]); w = np.array([w[0], w[1]*np.cos(EPSR), w[1]*np.sin(EPSR)]); _, pa = motion(u, u+w*1e-5, 1.)
        jobs.append(dict(id=len(jobs), btjd=t, ra=float(ra), dec=float(dec), rate_px=float(rng.uniform(6, 18)), pa=float(pa+rng.uniform(-25, 25))))
    with ThreadPoolExecutor(6) as ex: sky = list(ex.map(lambda d: skybot(Track(d)) if 'sky' in sys.argv else None, jobs))
    cnt = {}; miss = []; fails = 0
    for d, s in zip(jobs, sky):
        r = K.check(d); r['skybot'] = s; out.append(r)
        for c in {o['cls'] for o in r['objects']}: cnt[c] = cnt.get(c, 0)+1
        if r['itf']: cnt['ITF'] = cnt.get('ITF', 0)+1
        if s is None: fails += 1
        else: miss += [(d['id'], n, v) for n, v in s.items() if max(q['sep_px'] for q in v) < 3 and not any(n in o['name'] for o in r['objects'])]
    print(n, 'random tracks; tracks with at least one entry, by class:', cnt); print('SkyBoT failures', fails, '; SkyBoT objects within 3 px at two or more times that known.py lacks:', miss)
    json.dump(out, open(f'test_empty{sys.argv[4] if len(sys.argv) > 4 else 4}.json', 'w'), indent=0)
