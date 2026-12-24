"""What is new in SkyDex since the last check, and does any new or changed solar-system file hold an orbit or a place like signal 3's?
Orbit: a 45.4-46.0, i 27.6-28.1, e 0.150-0.175 on one line, any order. Place: RA and Dec within 0.6 deg of its path on five dates."""
import json, re, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
sys.stdout.reconfigure(encoding='utf-8'); T0 = time.time(); H = {'User-Agent': 'python-urllib'}; R = 'macrogrants/skydex'
get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=20).read()
new = json.loads(get(f'https://api.github.com/repos/{R}/git/trees/main?recursive=1')); old = {x['path']: x['sha'] for x in json.load(open('skydex_tree.json'))['tree']}
ch = [x for x in new['tree'] if x['type'] == 'blob' and old.get(x['path']) != x['sha']]; print(len(new['tree']), 'entries now; new or changed files:', len(ch), '; cut short', new.get('truncated'))
sel = [x for x in ch if re.search(r'\.(csv|json|md|psv|txt|tsv|obs|yaml|yml)$', x['path'], re.I) and x['size'] < 3_000_000]; [print('  ', x['size'], x['path'][:120]) for x in ch[:14]]
P = [(194.73, 24.71), (196.55, 23.80), (200.54, 22.17), (203.93, 20.77), (204.16, 20.27), (206.5, 19.2)]; num = re.compile(r'(?<![\w.])-?\d+\.\d+'); done = 0; hits = []
def one(x):
    try: t = get(f"https://raw.githubusercontent.com/{R}/main/{urllib.parse.quote(x['path'])}").decode('utf-8', 'replace')
    except Exception as e: return x['path'], repr(e), []
    out = []
    for l in t.split('\n') if '\n' in t else [t]:
        v = [float(q) for q in num.findall(l[:6000])]
        if any(45.4 < q < 46.0 for q in v) and any(27.6 < q < 28.1 for q in v) and any(.150 < q < .175 for q in v): out.append('ORBIT ' + l[:260])
        if any(any(abs(q - a) < .6 for q in v) and any(abs(q - d) < .5 for q in v) for a, d in P): out.append('PLACE ' + l[:260])
    return x['path'], None, out
with ThreadPoolExecutor(6) as ex:
    for p, err, out in ex.map(one, sel[:400]):
        if err: print('not read', p[:100], err[:80]); continue
        done += 1; hits += [(p, o) for o in out]
print('read', done, 'of', len(sel), 'text files;', round(time.time() - T0), 's; lines that look alike:', len(hits)); [print('  ', p[-70:], '|', o[:230]) for p, o in hits[:12]]
json.dump(new, open('skydex_tree_new.json', 'w'))
