"""KBMOD's own loop against kbcore.c on one real tile (512 x 512 px, about 100 speeds per guessed distance): same signals? how long?"""
import json, glob
d = '/opt/b/search/s0010_1_4/'; out = {}
for f in sorted(glob.glob(d + 'check_own_*.json')):
    a, b = json.load(open(f)), json.load(open(f.replace('_own_', '_fast_'))); k = lambda h: (round(h['x'], 2), round(h['y'], 2), round(h['vx'], 3), round(h['vy'], 3), h['nobs']); A, B = {k(h): h['z'] for h in a['H']}, {k(h): h['z'] for h in b['H']}
    n = a['t']['nvel']; out[f.split('_')[-1][:-5]] = dict(velocities=n, images=a['t']['n_images'], signals_own=len(A), signals_kbcore=len(B), in_one_only=len(set(A) ^ set(B)), largest_difference=max([abs(A[q] - B[q]) for q in set(A) & set(B)], default=None), cpu_own=round(a['t']['cpu'], 1), cpu_kbcore=round(b['t']['cpu'], 1), wall_own=round(a['t']['wall'], 1), wall_kbcore=round(b['t']['wall'], 1), peak_mb_own=round(a['t']['peak_mb']), cpu_own_per_velocity=round(a['t']['cpu'] / n, 3))
json.dump(out, open('/opt/b/search/own_check.json', 'w'), indent=1); print(json.dumps(out, indent=1))
