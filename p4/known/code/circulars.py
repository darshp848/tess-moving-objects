"""Circulars and confirmation pages -> 80-column lines and planes of orbits. circulars.py MPEC_DIR NEOCP.txt PCCP.txt OUT.txt ORBITS.csv
Confirmation pages: one request a name, two at a time."""
import sys, re, glob, html, csv, time, requests; from concurrent.futures import ThreadPoolExecutor
M, N, C, OUT, ORB = sys.argv[1:]; L = []; O = []; J = {}; n = 0; ok = 0
G = re.compile(r'^.{14}[ A-Za-z0-9]\d{4} \d\d \d\d\.\d{2,6}')
for f in sorted(glob.glob(M + '/K26*.html')):
    t = html.unescape(re.sub(r'<[^>]+>', '', open(f, encoding='latin1').read())); n += 1; c = f[-12:-5]; q = [l for l in t.split('\n') if len(l) >= 80 and G.match(l)]; ok += bool(q); L += [l[:80] for l in q]
    for b in re.split(r'\n(?=Epoch |[A-Z0-9][^\n]{0,60}\nEpoch )', t):
        g = lambda k: (lambda m: float(m[1]) if m else None)(re.search(r'(?:^|\s)' + k + r'\s+([-\d.]+)', b)); e, i, nd, w, a, q_ = g('e'), g(r'Incl\.'), g('Node'), g(r'Peri\.'), g('a'), g('q')
        if e is not None and i is not None and nd is not None: O.append([c, a or '', e, i, nd, w, q_ or (a * (1 - e) if a else '')])
names = [l[:7].strip() for f in (N, C) for l in open(f)]; names = list(dict.fromkeys(names)); s = requests.Session(); s.headers['User-Agent'] = 'research-script/1.0'
def one(x):
    for k in range(4):
        try: r = s.get('https://cgi.minorplanetcenter.net/cgi-bin/showobsorbs.cgi', params=dict(Obj=x, obs='y'), timeout=60); r.raise_for_status(); return x, [l[:80] for l in re.sub(r'<[^>]+>', '', r.text).split('\n') if len(l) >= 80 and G.match(l)]
        except Exception as z: time.sleep(5 * (k + 1))
    return x, None
with ThreadPoolExecutor(2) as p: R = list(p.map(one, names))
print('circulars', n, 'with observations', ok, 'lines', len(L), 'orbit blocks', len(O), '| confirmation pages', len(names), 'names,', sum(len(r or []) for _, r in R), 'positions, not answered', [x for x, r in R if r is None], 'empty', [x for x, r in R if r == []])
L += [l for _, r in R for l in r or []]; L = [l for l in L if 'TMOA' not in l[:12]]; open(OUT, 'w', encoding='latin1').write('\n'.join(L) + '\n'); w = csv.writer(open(ORB, 'w')); w.writerow('name a e i node w q'.split()); w.writerows(O)
