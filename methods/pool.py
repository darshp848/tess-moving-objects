"""Pool the saved field results: false-alarm tail, known objects against magnitude, repeats at one detector place, corrected V.

python -m methods.pool results/part-*/s*.json          uses only the JSON files written by search.field
Give the slow files and the fast files in one call; they are kept apart. Gate fields should be left out of the survey's numbers."""
import glob, json, sys, numpy as np
CAL = dict(fast=([7.5, 10.5, 13.5, 16.5], [.504, .568, .619, .649]), slow=([1.6, 2.85, 4.15, 5.4], [.265, .455, .545, .59]))     # speed, measured / true flux (test 16)


def vfix(V, mode, speed): return V + 2.5 * np.log10(np.interp(speed, *CAL[mode]))


def tail(z, z0):
    """Exponential tail above z0: slope per unit z with 1-sigma error (maximum likelihood)."""
    x = np.array([q - z0 for q in z if q >= z0]); return (len(x), len(x) / x.sum(), np.sqrt(len(x)) / x.sum()) if len(x) > 2 else (len(x), np.nan, np.nan)


def main(files):
    R = [r for r in (json.load(open(f)) for f in files) if 'peaks' in r and 'count' in r]
    for mode in ('fast', 'slow'):
        S = [r for r in R if r.get('mode', 'fast') == mode]
        if not S: continue
        nf = len(S); g = lambda n: [(h, r) for r in S for h in r['peaks'][n] if h['good']]; zr = [h['z'] for h, _ in g('rev')]; un = [(h, r) for h, r in g('fwd') if not h.get('known')]; zu = [h['z'] for h, _ in un]
        print(f'\n== {mode}: {nf} fields, noisy {sum(bool(r.get("noisy")) for r in S)}'); print('   z over        ', *[f'{t:>6}' for t in (6.5, 7, 7.5, 8, 9)]); print('   reversed      ', *[f'{sum(z >= t for z in zr):6d}' for t in (6.5, 7, 7.5, 8, 9)]); print('   forward, no known object', *[f'{sum(z >= t for z in zu):4d}' for t in (6.5, 7, 7.5, 8, 9)])
        for z0 in (6.5, 7.):
            n, b, e = tail(zr, z0)
            if n > 9:
                lo, hi = [n * np.exp(-(b + s * 1.645 * e) * (7.5 - z0)) for s in (1, -1)]; P = lambda s: z0 + np.log(n / .1) / max(b + s * 1.645 * e, .1); print(f'   reversed tail from {z0}: n {n}, falls as exp(-{b:.2f} +- {e:.2f} per unit z); expected over 7.5 in all fields {n*np.exp(-b*(7.5-z0)):.2f} (90%: {lo:.2f} to {hi:.2f}); 0.1 false peaks in all fields at z {P(0):.1f} (90%: {P(1):.1f} to {P(-1):.1f})')
        K = [(o['V'], (o.get('z') or 0) >= 7.5, o['name']) for r in S for o in r['known_in_range'] if o['r'] > 5.6 and abs(np.subtract(*o['on_chip'])) > 17]
        for a, b in ((0, 20), (20, 21), (21, 21.5), (21.5, 22), (22, 22.5)):
            k = [q for q in K if a <= q[0] < b]
            if k: print(f'   known objects beyond 5.6 au, JPL V {a} to {b}: found {sum(q[1] for q in k)} of {len(k)}', [q[2] for q in k if not q[1]][:6])
        # the same small place on the detector in different sectors
        U = [(h, r) for n in ('fwd', 'rev') for h, r in g(n) if h['z'] >= 6.5 and not h.get('known')]; key = lambda r: (r['sector'], r['cam'], r['ccd']); seen = set()
        for i, (h, r) in enumerate(U):
            m = [j for j, (q, s) in enumerate(U) if key(s) != key(r) and np.hypot(q['x'] - h['x'], q['y'] - h['y']) < 20 and np.hypot(q['vx'] - h['vx'], q['vy'] - h['vy']) < 1.5]
            if m and i not in seen: seen |= {i, *m}; print('   repeat on the detector:', [(key(U[j][1]), round(U[j][0]['x']), round(U[j][0]['y']), round(U[j][0]['z'], 1)) for j in [i, *m]])
        n = np.array([len(r['peaks']['rev']) for r in S]); A = 2048**2; print(f'   (chance pairs within 20 px and 1.5 px/day: about {len(U)**2 / 2 * np.pi * 400 / A * .05:.2f}, if places are random)')
        E = [(h, r) for h, r in U if h['z'] >= 7 and (min(h['x'], h['y'], 2047 - h['x'], 2047 - h['y']) < 25)]
        if E: print('   within 25 px of the chip edge, z over 7:', [(key(r), round(h['x']), round(h['y']), round(h['z'], 1)) for h, r in E])
        for h, r in sorted(un, key=lambda q: -q[0]['z']):
            if h['z'] >= 7.5: v = np.hypot(h['vx'], h['vy']); V = (h.get('vet') or {}).get('V'); print(f"   peak S{r['sector']} {r['cam']}-{r['ccd']} x {h['x']:.0f} y {h['y']:.0f} {v:.1f} px/day z {h['z']:.1f}", f'V listed {V:.1f}, corrected {vfix(V, mode, v):.1f} (T {vfix(V, mode, v)-.65:.1f})' if V else '')


if __name__ == '__main__': main([f for a in sys.argv[1:] for f in sorted(glob.glob(a))])
