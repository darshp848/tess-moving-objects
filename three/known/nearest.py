"""Joint fits with the nearest misses (place or orbit plane), with today's observations from the Center's service. nearest.py OURS.json OUT.json POSITIONS.json WORK OBJECT=DESIGNATION...
Each: rms of their places alone and with ours, and by how much our place misses theirs at their own dates."""
import sys, json, re, time, subprocess, requests, numpy as np
from pathlib import Path
F, OUT, D, W = sys.argv[1:5]; W = Path(W); (W / 'obs').mkdir(exist_ok=True); prs = [a.split('=') for a in sys.argv[5:]]; txt = ''; keys = {}
for d in dict.fromkeys(d for _, d in prs):          # each name once: a repeated name got a number already in use
    f = W / 'obs' / (re.sub(r'\W', '_', d) + '.txt')
    if not f.exists():
        r = requests.get('https://data.minorplanetcenter.net/api/get-obs', json={'desigs': [d], 'output_format': ['OBS80']}, headers={'User-Agent': 'research-client'}, timeout=60); r.raise_for_status(); f.write_text(r.json()[0].get('OBS80') or ''); time.sleep(1)
    n = ('N%03d' % len(keys)).ljust(12); keys[d] = n.strip(); txt += ''.join(n + l[12:80] + '\n' for l in f.read_text().splitlines() if len(l) >= 80)
(W / 'near.txt').write_text(txt); H = Path(__file__).parent; subprocess.run([sys.executable, H / 'obs80.py', W / 'near.txt', W / 'near.npz', '200000'], check=True)
scr = {}
for o, d in prs: scr.setdefault(o, dict(lists=dict(near=dict(kept=[]))))['lists']['near']['kept'].append(dict(key=keys[d], jd=0, sep=-1))
json.dump(scr, open(W / 'near_scr.json', 'w')); NP = {k: v for k, v in keys.items() if v in txt}; [print('no positions given for', k) for k in keys if k not in NP]; [r.update(kept=[x for x in r['kept'] if x['key'] in NP.values()]) for q in scr.values() for r in q['lists'].values()]; json.dump(scr, open(W / 'near_scr.json', 'w')); subprocess.run([sys.executable, H / 'pairs.py', F, W / 'near_scr.json', OUT, D, W], check=True, stdout=subprocess.DEVNULL); R = json.load(open(OUT)); inv = {v: k for k, v in keys.items()}
for r in R: r['name'] = inv[r['name']]; print(r['ours'], r['name'], 'n', r.get('n'), 'arc %.0f d' % r.get('arc_days', -1), '| our place misses by', r.get('our_place_misses_by_deg'), 'deg | rms alone', r.get('rms_alone'), 'joint', r.get('rms_joint'), 'ours max sigma', r.get('ours_max_sigma'), '|', r['verdict'], r.get('why', ''), r.get('first_verdict', ''), r.get('el_alone'))
json.dump(R, open(OUT, 'w'), indent=0)
