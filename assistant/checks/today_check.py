"""Sending-day check: do the newest Minor Planet Center circulars, JPL's newest objects or a newer OrbitSift version hold an orbit like signal 3's?"""
import html, json, re, sys, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
sys.stdout.reconfigure(encoding='utf-8'); A, E, I = 45.687, 0.16362, 27.878
def get(u, n=3):
    for k in range(n):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'python-urllib'}), timeout=40).read().decode('utf-8', 'replace')
        except Exception as e: err = f'FAILED {type(e).__name__} {str(e)[:80]}'
    return err
def jpl():
    t = get('https://ssd-api.jpl.nasa.gov/sbdb_query.api?' + urllib.parse.urlencode({'fields': 'full_name,a,e,i,om,w,first_obs,last_obs,H', 'sb-cdata': json.dumps({'AND': ['a|RG|43|48.5', 'i|RG|25.5|30.5', 'e|RG|0.08|0.25']})}))
    if t.startswith('FAILED'): return 'JPL ' + t
    d = json.loads(t).get('data') or []; s = sorted(d, key=lambda r: abs(float(r[1]) - A) / .5 + abs(float(r[2]) - E) / .02 + abs(float(r[3]) - I) / .3)
    return f'JPL: {len(d)} objects in a wide box around it; nearest three (a, e, i, node, peri): ' + ' | '.join(f'{r[0].strip()} {r[1]} {r[2]} {r[3]} {r[4]} {r[5]}' for r in s[:3])
def mpec():
    t = get('https://www.minorplanetcenter.net/mpec/RecentMPECs.html'); L = list(dict.fromkeys(re.findall(r'href="([^"]*K26[^"]*\.html)"', t)))
    N = [html.unescape(re.sub(r'<[^>]+>', '', x)).strip() for x in re.findall(r'MPEC 2026-[A-Z]\d+[^\n]*', t)]
    def one(u):
        u = urllib.parse.urljoin('https://www.minorplanetcenter.net/mpec/', u); p = re.sub(r'<[^>]+>', '', get(u, 2)); o = []
        a, e, i = (re.search(p_, p) for p_ in (r'\ba\s+(\d+\.\d+)', r'\be\s+(\d\.\d+)', r'Incl\.\s+(\d+\.\d+)'))
        if a and e and i: o = [float(a[1]), float(e[1]), float(i[1])]
        return u.rsplit('/', 1)[-1], o, p.startswith('FAILED')
    with ThreadPoolExecutor(4) as P: R = list(P.map(one, L[:140]))
    near = [r for r in R if r[1] and abs(r[1][0] - A) < 1.5 and abs(r[1][2] - I) < 1]
    return f'MPEC list: {len(N)} titles, {len(L)} links, {len(R)} opened, {sum(r[2] for r in R)} failed, {sum(bool(r[1]) for r in R)} with one orbit; newest: {N[:2]}; orbits near it: {near}'
def orbitsift():
    v = sorted({int(x) for x in re.findall(r'2611\.14330v(\d+)', get('https://arxiv.org/abs/2611.14330'))}); return f'OrbitSift newest version on arXiv: v{v[-1] if v else "?"} (checked: v6)'
def han():
    v = sorted({int(x) for x in re.findall(r'2611\.18452v(\d+)', get('https://arxiv.org/abs/2611.18452'))}); return f'Han et al. newest version: v{v[-1] if v else "?"}'
with ThreadPoolExecutor(4) as P:
    for f in [P.submit(x) for x in (jpl, mpec, orbitsift, han)]: print(f.result()[:1100])
