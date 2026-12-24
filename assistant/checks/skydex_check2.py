"""Step 2: read the solar-system folders of SkyDex (names only decide) and list every line with an orbit like signal 3's
(a 45.65 to 45.69 au, i 27.87 deg, e 0.161 to 0.164; wide limits). Stops itself after 50 s and says what was not read."""
import json, re, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True); T0 = time.time()
T = json.load(open('skydex_tree.json')); part = int(sys.argv[1]); of = int(sys.argv[2])
K = re.compile(r'tno|centaur|kbo|trans-?neptun|gct\d|gct-|dtn\d|pbt\d|sednoid|plutino|dwarf-planet|kuiper|p9c|planet-nine|tess-moving|outer-solar|distant-object|trojan|decam-(archive|nsc)|minor-planet|mpc-', re.I)
F = [x for x in T['tree'] if x['type'] == 'blob' and K.search('/'.join(x['path'].split('/')[:-1]) + '/' + x['path'].split('/')[-1]) and re.search(r'\.(csv|json|md|psv|tsv|txt)$', x['path'], re.I) and x['size'] < 600_000]
F.sort(key=lambda x: (not re.search(r'catalog|orbit|element|\.md$', x['path'], re.I), x['size'])); n = len(F); F = F[part::of]; num = re.compile(r'(?<![\d.])(\d{0,3}\.\d+|\d{2,3})(?![\d.])')


def look(x):
    if time.time() - T0 > 50: return x['path'], None, 0
    try: t = urllib.request.urlopen(urllib.request.Request('https://raw.githubusercontent.com/macrogrants/skydex/main/' + urllib.parse.quote(x['path']), headers={'User-Agent': 'python-urllib'}), timeout=15).read().decode('utf-8', 'replace')
    except Exception: return x['path'], None, 0
    L = t.split('\n'); L += [' '.join(L[i:i + 14]) for i in range(0, len(L), 7)] if x['path'].endswith('.json') else []; out = []
    for l in L:
        if len(l) > 4000: continue
        q = [float(v) for v in num.findall(l)]
        if any(45.2 <= v <= 46.2 for v in q) and any(27.6 <= v <= 28.15 for v in q) and any(.14 <= v <= .185 for v in q): out.append(l.strip()[:300])
    return x['path'], out, len(L)


with ThreadPoolExecutor(8) as ex: Z = list(ex.map(look, F))
print(f'part {part}: {len(F)} of {n} files; not read {sum(m is None for _, m, _ in Z)}; lines {sum(k for *_, k in Z)}; {time.time() - T0:.0f} s')
print('  GCT catalogues read:', [(p[-60:], k) for p, m, k in Z if m is not None and re.search(r'gct-archive.*catalog', p)][:4])
for p, m, _ in Z:
    if m: print('\n', p, len(m)); [print('    ', q) for q in m[:3]]
