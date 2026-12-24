"""Batch test of ztf_stack.py: known objects near opposition in TESS Sectors 14 to 26, and empty places 200" away."""
import sys, os, json, math, subprocess, numpy as np, concurrent.futures as cf
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from archives import jpl_radec
out = sys.argv[1]; done = {(r['name'], r['shift']) for r in map(json.loads, open(out))} if os.path.exists(out) else set()
names = ['2008 FC76', '2010 TY53', '2013 PH44', '2012 BR61', '2007 JG43', '2002 QX47', '1998 TF35', '2001 SQ73', '2003 WL7', '2012 UT68', '2014 FW', '54598',
         '2007 RG283', '2005 RL43', '2008 YB3', '2006 XQ51', '2015 DB216', '2013 TC146', '2012 VU85', '2010 PL66']
T = np.arange(58690, 59030, 20.)
def job(a):
    n, sh, seed = a
    try:
        j = jpl_radec(n, T); k = int(np.argmin(j[:, 4])); 
        if j[k, 1] < -25: return dict(name=n, shift=sh, note='too far south', V=j[k, 4])
        o = subprocess.run([sys.executable, H + '/ztf_stack.py', '--test', f'{n}@{T[k]:.0f}', '--shift', str(sh), '--seed', str(seed)], capture_output=True, text=True, timeout=400)
        return json.loads(o.stdout.strip().splitlines()[-1]) if o.returncode == 0 else dict(name=n, shift=sh, V=j[k, 4], note='failed: ' + o.stderr.strip().splitlines()[-1][:150])
    except Exception as e: return dict(name=n, shift=sh, note=f'failed: {type(e).__name__}')
jobs = [(n, s, i) for i, n in enumerate(names) for s in (0., 200.) if (n, s) not in done]
with cf.ThreadPoolExecutor(2) as ex, open(out, 'a') as f:
    for r in ex.map(job, jobs):
        f.write(json.dumps(r) + '\n'); f.flush()
        ok = '' if r.get('shift') or 'sn' not in r else 'FOUND' if math.hypot(r['dx'] - r['true_dx'], r['dy'] - r['true_dy']) < 5 and r['sn'] > 7 else 'missed'
        print({k: r.get(k) for k in ('name', 'shift', 'V', 'n', 'sn', 'off_max', 'off_med', 'dx', 'dy', 'true_dx', 'true_dy', 'r', 'rmag', 'lim5', 'note') if r.get(k) is not None}, ok, flush=True)
