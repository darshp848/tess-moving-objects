"""One-sector peak -> orbit cloud -> ZTF stack. python -m methods.onesector DIR MODE X Y RESULTJSON"""
import search, json, pickle, sys, numpy as np
from pathlib import Path
from search import orbit, stack, followup as f
W = Path('/home/user/runs/one'); W.mkdir(exist_ok=True)
if __name__ == '__main__':
    d, mode, x, y, js = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]; h = min(json.load(open(js))['peaks']['fwd'], key=lambda h: np.hypot(h['x'] - x, h['y'] - y)); F = stack.Field(d, mode); nm = f"{Path(d).name}_{mode}_{x:.0f}_{y:.0f}"; q = W / f'{nm}.pkl'; S = pickle.load(open(q, 'rb'))[1] if q.exists() else orbit.posterior(F, h, log=lambda *a, **k: None); pickle.dump((h, S), open(q, 'wb')); C = f.Cloud(S, 1500, -60, 60, seed=3, h=4.); days = float(sys.argv[6]) if len(sys.argv) > 6 else 32.; rows, bad = f.ztf_list(C, days); r = f.ztf_stack(C, rows, clip=4., inject=(21.5, 22.)); r['dropped'] = len(r.get('dropped', [])); r['nights'] = len({int(q['mjd']) for q in rows}); r['no_answer'] = bad; v = np.hypot(h['vx'], h['vy']); print(nm, 'z', round(h['z'], 1), f'{v:.1f} px/day', 'r au', [round(float(q), 1) for q in S['summary']['r']], json.dumps(r), flush=True); json.dump(r, open(W / f'{nm}.json', 'w'))
