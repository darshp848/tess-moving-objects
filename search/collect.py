"""Pool all survey results (own files and the survey branches) into results/CANDIDATES.csv and results/pooled.json."""
import subprocess, json, csv, numpy as np
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; G = lambda *a: subprocess.run(['git', *a], capture_output=True, text=True, cwd=ROOT).stdout


def files():
    seen = set()
    for b in ['HEAD', *G('for-each-ref', '--format=%(refname:short)', 'refs/remotes/origin/survey-*').split()]:
        for f in G('ls-tree', '-r', '--name-only', b, 'results').split():
            p = Path(f)
            if p.parent.name in ('part-a', 'part-b', 'part-c', 'part-d', 'part-e', 'part-h', 'part-j', 'part-m', 'part-n', 'part-gates', 'part-epoch2') and p.name[:2] == 's0' and p.suffix == '.json' and 'known' not in p.name and f not in seen:
                r = json.loads(G('show', f'{b}:{f}'))
                if 'count' in r: seen.add(f); yield b, f, r


if __name__ == '__main__':
    rows = []; pool = {}; fields = {}
    for b, f, r in files():
        k = (r['sector'], r['cam'], r['ccd'], r['mode'])
        if k in fields: continue
        fields[k] = f; m = r['mode']; g = 'epoch2' if 'epoch2' in f else 'gates' if 'gates' in f else 'survey'
        q = pool.setdefault(f'{g}_{m}', dict(fields=0, fwd={}, rev={}, known_found=0, known_V=[], sn=[])); q['fields'] += 1
        for n in ('fwd', 'rev'):
            for t, c in r['count'][n].items(): q[n][t] = q[n].get(t, 0) + c
        q['known_V'] += [[o['V'], o['z'], o['rate'], o['on_chip'][1] - o['on_chip'][0]] for o in r['known_in_range']]
        if r['depth'].get('sn'): q['sn'].append(r['depth']['sn'][2])
        for h in r['peaks']['fwd']:
            if h['good'] and h['z'] >= 7.5 and not h.get('known'):
                rows.append([g, r['sector'], r['cam'], r['ccd'], m, *(round(h[c], 2) for c in ('z', 'x', 'y', 'vx', 'vy', 'delta')), round(h.get('rough') or -1, 2), round(h.get('vet', {}).get('shape', -1), 2), round(h.get('vet', {}).get('V', 0) - .45, 1), round(h['chi'], 1), f'{b}:{f}'])
    rows.sort(key=lambda r: -r[5]); w = csv.writer(open(ROOT / 'results/CANDIDATES.csv', 'w')); w.writerow('group sector cam ccd mode z x y vx vy delta rough shape V_approx chi file'.split()); w.writerows(rows)
    json.dump(pool, open(ROOT / 'results/pooled.json', 'w'))
    for k, q in pool.items():
        kv = [(v, z) for v, z, _, on in q['known_V'] if on > 20]; print(k, 'fields', q['fields'], 'fwd', q['fwd'], 'rev', q['rev'], '| known on chip > 20 d, found/total by V:', {f'{a}-{a+.5}': f"{sum(a <= v < a+.5 and z is not None for v, z in kv)}/{sum(a <= v < a+.5 for v, _ in kv)}" for a in (19, 20, 20.5, 21, 21.5, 22)})
    for r in rows: print(*r[:15])
