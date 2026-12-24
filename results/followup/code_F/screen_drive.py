import json, os, subprocess, sys, math, numpy as np, concurrent.futures as cf
sys.path.insert(0, '/home/user/tess-moving-objects/tools/b'); import archives as A
U = json.load(open('/home/user/run/ident/unexplained.json')); Pp = json.load(open('/home/user/run/ident/pairs.json'))
def track(field, pid):
    for r in U:
        if r['file'] == field and r['id'] == pid: return r['track'], r['rate']
    for r in Pp:
        if r['file'].split('/')[-1].replace('_known.json', '') == field and r['id'][4:] == pid: return r['track'], None
    raise KeyError((field, pid))
SLOW = [('s0021_1_3_slow', 'x868 y426'), ('s0004_1_3_slow', 'x1870 y317'), ('s0034_1_3_slow', 'x1133 y642'), ('s0037_1_4_slow', 'x1519 y1331'), ('s0006_1_2_slow', 'x1123 y1111'), ('s0007_1_3_slow', 'x1666 y1977'), ('s0028_1_3_slow', 'x1894 y170'), ('s0035_1_4_slow', 'x243 y1733'), ('s0037_1_4_slow', 'x1840 y1796'), ('s0007_1_4_slow', 'x184 y1538')]
FAST = [('s0036_1_4', 'x792 y792'), ('s0003_1_2', 'x1001 y1442'), ('s0006_1_4', 'x960 y1072'), ('s0033_1_4', 'x1253 y335'), ('s0009_1_3', 'x767 y1801'), ('s0033_1_3', 'x746 y486'), ('s0009_1_3', 'x1667 y1818'), ('s0030_1_3', 'x565 y1536')]
jobs = []
# control
t0 = 1503.89 + 56999.5; j = A.jpl_radec('2021 CK46', [t0 - 3, t0, t0 + 3]); cd = math.cos(math.radians(j[1, 1])); q = np.random.default_rng(46); ex, ey = q.normal(0, 6, 2); ux, uy = q.normal(0, 1., 2)
rate = math.hypot((j[2, 0] - j[0, 0]) * cd * 600, (j[2, 1] - j[0, 1]) * 600) / 21.
jobs.append(('control_2021CK46', dict(mjd=t0, ra=j[1, 0] + ex / 3600 / cd, dec=j[1, 1] + ey / 3600, mura=(j[2, 0] - j[0, 0]) * cd * 600 + ux, mudec=(j[2, 1] - j[0, 1]) * 600 + uy, dist=140 / rate, epos=6., evel=1., p0=[0., 0.], smin=5, smax=120, note='control, JPL start blurred by %.1f %.1f arcsec, %.2f %.2f arcsec/day' % (ex, ey, ux, uy))))
for lst, ep, ev in ((SLOW, 6., 1.), (FAST, 10., 2.)):
    for f, p in lst:
        t, _ = track(f, p); bt = np.array(t['btjd']); ra = np.array(t['ra']); de = np.array(t['dec']); m = len(bt) // 2; cd = math.cos(math.radians(de[m])); a = np.polyfit(bt - bt[m], (ra - ra[m]) * cd * 3600, 1); b = np.polyfit(bt - bt[m], (de - de[m]) * 3600, 1); rate = math.hypot(a[0], b[0]) / 21.
        jobs.append((f + '_' + p.replace(' ', '_'), dict(mjd=float(bt[m] + 56999.5), ra=float(ra[m] + a[1] / 3600 / cd), dec=float(de[m] + b[1] / 3600), mura=float(a[0]), mudec=float(b[0]), dist=float(140 / rate), epos=ep, evel=ev, p0=[0., 0.], smin=4, smax=150, rate_px=rate)))
def run(job):
    n, o = job; d = f'/home/user/run/screen/{n}'; os.makedirs(d, exist_ok=True); json.dump(o, open(d + '/start.json', 'w'))
    if os.path.exists(d + '/finished'): return n
    env = dict(os.environ, OPENBLAS_NUM_THREADS='1', NUMBA_NUM_THREADS='1', SCREEN='1')
    with open(d + '/log.txt', 'a') as L: r = subprocess.run(['/home/user/venv/bin/python', '-u', '/home/user/tess-moving-objects/results/followup/code_F/fz.py', d + '/start.json', d + '/out'], stdout=L, stderr=subprocess.STDOUT, env=env)
    if r.returncode == 0: open(d + '/finished', 'w').write('0'); print('finished', n, r.returncode, flush=True); return n
with cf.ThreadPoolExecutor(1) as ex: list(ex.map(run, jobs))
print('ALL DONE', flush=True)
