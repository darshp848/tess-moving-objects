"""Cut the full-sector stack ("all" panel) of each object's strongest blind TESS signal out of the picture that the search wrote.
Needs all branches of this repository (git fetch origin)."""
import io, json, os, subprocess
import numpy as np
from PIL import Image
G = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); os.makedirs('tess', exist_ok=True); run = lambda *a: subprocess.run(['git', '-C', G, *a], capture_output=True, check=True).stdout
S = {'A1': ('lead', 'results/part-gates/s0023_1_2_slow', 729.4), 'A2': ('survey-b', 'results/part-b/s0017_1_3_slow', 955.9), 'A5': ('survey-e', 'results/part-c/s0007_1_4_slow', 783.8),
     'A11': ('survey-e', 'results/part-c/s0018_1_3_slow', 867.1), 'A13': ('linker', 'results/part-p/s0047_1_1_slow', 1704.9), 'A14': ('survey-j', 'results/part-a/s0020_1_2', 737.8),
     'A19': ('survey-e', 'results/part-c/s0009_1_1', 313.4), 'A24': ('survey-m', 'results/part-b/s0001_1_1', 1338.5), 'A27': ('survey-c', 'results/part-c/s0003_1_1_slow', 2022.9),
     'A32': ('survey-b', 'results/part-b/s0037_1_1', 1215.6), 'A35': ('survey-m', 'results/part-epoch2/s0069_1_4_slow', 588.3), 'A36': ('survey-p', 'results/part-p/s0083_1_3_slow', 2014.0)}
info = {}
for o, (b, p, x) in S.items():
    d = json.loads(run('show', f'origin/{b}:{p}.json')); P = d['peaks']['fwd']
    if x is None: n = 0
    else: n = min(range(len(P)), key=lambda i: abs(P[i]['x'] - x))
    q = P[n]; info[o] = dict(sector=d['sector'], cam=d['cam'], ccd=d['ccd'], x=q['x'], y=q['y'], z=q['z'], rate=float(np.hypot(q['vx'], q['vy'])), z0=q.get('z0'), tref=d['tref'])
    pre = p if p.endswith('slow') else p + '_fast'; names = run('ls-tree', '-r', '--name-only', f'origin/{b}').decode().split('\n')
    pics = [m for m in names if m.startswith(pre + '_fwd') and m.endswith('.png')]; good = [i for i, r in enumerate(P) if r['z'] >= 7.5]
    info[o]['rank'] = good.index(n) + 1 if n in good else None; info[o]['pics'] = len(pics); info[o]['over7.5'] = len(good)
    if n in good:
        im = Image.open(io.BytesIO(run('show', f'origin/{b}:{pre}_fwd{good.index(n) + 1}.png'))).convert('RGB'); info[o]['size'] = im.size; im.save(f'tess/{o}_full.png')
    print(o, info[o])
json.dump(info, open('tess_best.json', 'w'), indent=1)
