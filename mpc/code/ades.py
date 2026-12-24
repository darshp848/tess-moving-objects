"""Official ADES tools, offline: psv -> xml -> submit.xsd, next to broken copies that must fail."""
import glob, os, subprocess, sys; from lxml import etree; from concurrent.futures import ThreadPoolExecutor
A = '/tmp/w/ades/ADES-Master'; D = '/tmp/w/adesrun'; os.makedirs(D, exist_ok=True); env = dict(os.environ, PYTHONPATH=A + '/Python')
def run(a):
    n, t = a; p, x = f'{D}/{n}.psv', f'{D}/{n}.xml'; open(p, 'w').write(t); os.path.exists(x) and os.remove(x); r = subprocess.run([sys.executable, '-m', 'ades.psvtoxml', p, x], capture_output=True, text=True, env=env, cwd=D)
    if not os.path.exists(x) or not os.path.getsize(x): return n, 'NOT CONVERTED', (r.stderr or r.stdout).strip().split('\n')[-1]
    s = etree.XMLSchema(etree.parse(A + '/xsd/submit.xsd')); d = etree.parse(x); return n, 'VALID' if s.validate(d) else 'NOT VALID', len(d.findall('.//optical')), [e.message[:200] for e in list(s.error_log)[:3]]
J = []
for f in sorted(glob.glob('mpc/*.psv')):
    t = open(f).read(); n = os.path.basename(f)[:-4]; L = t.rstrip('\n').split('\n'); q = L[-1].split('|'); J.append((n, t))
    for k, i, v in (('ra', 6, '494.73'), ('time', 5, ''), ('mode', 3, 'QQQ')): z = list(q); z[i] = v; J.append((f'{n}_broken_{k}', '\n'.join(L[:-1] + ['|'.join(z)]) + '\n'))
with ThreadPoolExecutor(3) as p:
    for r in p.map(run, J): print(*r, sep=' | ')
