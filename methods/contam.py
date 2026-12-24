"""z that unmasked catalogued asteroids (V 19 to 21.5) add to the gate peaks, against random forward and reversed tracks."""
import search, json, sys, numpy as np
from search import known, geom
from methods import asteroids, forced


def go(s, c, k, mode, vmin=19.):
    r = json.load(open(f'results/part-gates/s{s:04}_{c}_{k}{"" if mode == "fast" else "_slow"}.json')); h = known.field(s, c, k); T = 579 if mode == 'fast' else 193; t = np.linspace(h['t0'] + .03, h['t1'] - .03, T); F = forced.Small(s, c, k, t); F.tref = r.get('tref', F.tref)
    V, X, Y, sp, q = asteroids.tracks(s, c, k, t); m = (V >= vmin) | (sp < 20); V, X, Y, sp = V[m], X[m], Y[m], sp[m]; w0 = (31 / 1.72)**2 / T if mode == 'fast' else (25 / 1.72)**2 / T; hrs = 1. if mode == 'fast' else 3.
    path = lambda h, sg: sg * geom.Tile(F.w, h['tx'] + 128, h['ty'] + 128, F.t, F.obs, F.tref).path(h['delta'], h['va'], h['vb']) + [h['x'], h['y']]
    def z(Q): W = np.where(((Q > 0) & (Q < 2047)).all(2), w0, 0.); return asteroids.load(Q, V, X, Y, sp, W, hrs)
    P = [h for h in r['peaks']['fwd'] if h['good'] and h['z'] >= 7 and not h.get('known')]; R = [h for h in r['peaks']['rev'] if h['good'] and h['z'] >= 6.5]; L = [h for h in r['peaks']['fwd'] if h['good'] and 6.5 <= h['z'] < 7 and not h.get('known')]; g = np.random.default_rng(0)
    if not P + R: return
    B = [path(h, 1) for h in P] or [path(R[0], 1)]; rnd = np.array([B[g.integers(len(B))] - np.array(B[0]).mean(0) * 0 + g.uniform(-600, 600, 2) for _ in range(400)]); zr = z(rnd); rv = z(np.array([b[::-1] + g.uniform(-600, 600, 2) for b in [B[g.integers(len(B))] for _ in range(300)]]))
    pc = lambda a: np.percentile(a, [50, 84, 95, 99]).round(2).tolist()
    print(f'\nS{s} {c}-{k} {mode}: asteroids {len(V)}. added z, random forward tracks 50/84/95/99%: {pc(zr)}; the same reversed: {pc(rv)}')
    for h, a in zip(P, z(np.array([path(h, 1) for h in P])) if P else []): print(f"   x {h['x']:.0f} y {h['y']:.0f} v {np.hypot(h['vx'], h['vy']):.1f} z {h['z']:.1f}: asteroids add {a:.2f} (higher than {np.mean(zr < a)*100:.0f}% of random tracks)", flush=True)
    a = z(np.array([path(h, 1) for h in L])) if L else np.zeros(1); b = z(np.array([path(h, -1) for h in R])) if R else np.zeros(1); print(f'   forward 6.5-7: n {len(L)} mean {a.mean():.2f} share over the 84% line {np.mean(a > np.percentile(zr, 84)):.2f};  reversed peaks over 6.5: n {len(R)} mean {b.mean():.2f}, share {np.mean(b > np.percentile(rv, 84)):.2f}')


if __name__ == '__main__':
    for f in ((19, 1, 2), (23, 1, 2), (19, 1, 1), (19, 1, 4)): go(*f, sys.argv[1])
