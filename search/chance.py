"""How often would unrelated peaks of the second sector link with a first-sector peak? Every peak of the second CCD (forward and
reversed with its velocity turned round) is moved to random places, keeps its speed, and goes through the same box, speed and orbit tests.

python -m search.chance DIR1 MODE X Y DIR2 X0 X1 Y0 Y1 V0 V1 [N]"""
import sys, json, numpy as np
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'tools' / 'c'))


def main(d1, mode, x, y, d2, box, N=4000, zmin=6.5, seed=5):
    import link
    from from_peak import Small, convert
    from . import report, geom
    from .stack import Field
    F1 = Small(d1, mode); h1 = min((h for v in json.load(open(f'{d1}/peaks_{mode}_fwd.json')).values() for h in v['hits']), key=lambda h: np.hypot(h['x'] - x, h['y'] - y)); a = convert(F1, h1)
    F = Field(d2, mode); H = []
    for n, s in (('fwd', 1), ('rev', -1)):
        H += [(s, h) for h in report.localise(F, report.dedupe(F, json.load(open(f'{d2}/peaks_{mode}_{n}.json')), s, 6.0), s) if h['good'] and h['z'] >= zmin and h['z'] < 15]
    G = Small(d2, mode); r = np.random.default_rng(seed); x0, x1, y0, y1, v0, v1 = box; nb = nv = nl = 0; per = {1: sum(s > 0 for s, _ in H), -1: sum(s < 0 for s, _ in H)}
    for i in range(N * len(H)):
        s, h = H[i % len(H)]; px, py = r.uniform(0, 2048, 2)
        if not (x0 < px < x1 and y0 < py < y1): continue
        nb += 1; sp = np.hypot(h['vx'], h['vy'])
        if not v0 < sp < v1: continue
        nv += 1; T = geom.Tile(G.w, h['tx'] + 128, h['ty'] + 128, G.t, G.obs, G.tref); q = T.path(h['delta'], h['va'], h['vb']) + [px, py]      # forward path with the same velocity
        try: b = convert(G, dict(h, x=px, y=py, ends=q[[0, -1]].tolist()))
        except Exception: continue
        nl += link.verdict(link.fit([a, b])) == 'LINK'
    t = N * len(H); n = np.mean(list(per.values())); out = dict(peaks=per, trials=t, in_box=nb, and_speed=nv, linked=nl, expected_per_field_box=nb / t * n, expected_box_speed=nv / t * n, expected_linked=nl / t * n)
    print(json.dumps(out)); return out


if __name__ == '__main__': a = sys.argv; main(a[1], a[2], float(a[3]), float(a[4]), a[5], list(map(float, a[6:12])), int(a[12]) if len(a) > 12 else 4000)
