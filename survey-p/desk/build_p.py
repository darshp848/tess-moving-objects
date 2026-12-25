"""tools/d/build.py with less memory (columns instead of a list of records), plus what the short-arc test needs: observed arc in days,
date of the last observation. Same orbits, same integrator (tools/d/kernels.py, unchanged).   build_p.py DATADIR"""
import gzip, json, sys, time, datetime as dt
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools/d'))
from jplephem.spk import SPK
from kernels import K2, elements_to_state, propagate, _drift_all
D = Path(sys.argv[1]); AU = 149597870.7; T0 = time.time()
def log(*a): print(f'{time.time()-T0:6.1f}s', *a, flush=True)
W = 202; raw = gzip.open(D / 'mpc/MPCORB.DAT.gz').read(); k = raw.index(b'\n-----'); raw = raw[raw.index(b'\n', k + 1) + 1:]
L = [l[:W].ljust(W) for l in raw.split(b'\n') if len(l) >= 160 and l[20:21].strip()]; n0 = len(L); have = {l[:7] for l in L}; del raw
for f in ('Distant.txt', 'DAILY.DAT'):
    new = [l[:W].ljust(W) for l in open(D / 'mpc' / f, 'rb').read().split(b'\n') if len(l) >= 160 and l[20:21].strip() and l[:7] not in have]; have |= {l[:7] for l in new}; L += new; log(f, 'adds', len(new))
del have; A = np.frombuffer(b''.join(L), 'S1').reshape(-1, W); del L
S = lambda a, b: np.ascontiguousarray(A[:, a:b]).view(f'S{b-a}')[:, 0]
def num(a, b, d=np.nan):
    x = np.char.strip(S(a, b)); o = np.full(len(x), d); g = x != b''; o[g] = x[g].astype(float); return o
B = {c: i for i, c in enumerate('0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz')}
u, iv = np.unique(S(20, 25), return_inverse=True); ep = np.array([dt.date({'I': 18, 'J': 19, 'K': 20}[s[0]] * 100 + int(s[1:3]), B[s[3]], B[s[4]]).toordinal() + 1721424.5 for s in (x.decode() for x in u)])[iv]
a, e = num(92, 103), num(70, 79); ok = np.isfinite(a) & np.isfinite(e) & (e < 1); log('minor planets', n0, len(ok), 'without usable orbit', int((~ok).sum())); A = A[ok]; ep, a, e = ep[ok], a[ok], e[ok]
M = (np.radians(num(26, 35)) + np.pi) % (2 * np.pi) - np.pi; q = a * (1 - e)
Y = elements_to_state(q, e, *[np.radians(num(x, x + 9)) for x in (59, 48, 37)], M / (np.sqrt(K2) / a**1.5))
H, G = num(8, 13), num(14, 19, .15); T = lambda a, b: np.char.strip(np.char.decode(S(a, b), 'latin1'))
name = T(166, 194); U = T(105, 106); ref = T(107, 116); arc = T(127, 136); last = num(194, 202, 0); bad = name == ''; name[bad] = T(0, 7)[bad]; del A
J = json.load(open(D / 'jpl/comets.json')); F = {k: i for i, k in enumerate(J['fields'])}
c = [r for r in J['data'] if None not in [r[F[k]] for k in ('epoch', 'e', 'q', 'i', 'om', 'w', 'tp')]]; cf = lambda k: np.array([float(r[F[k]]) if r[F[k]] else np.nan for r in c])
Yc = elements_to_state(cf('q'), cf('e'), *[np.radians(cf(k)) for k in ('i', 'om', 'w')], cf('epoch') - cf('tp')); near = np.abs(cf('epoch') - 2459500) < 60 * 365.25; cc = [r for r, k in zip(c, near) if k]; log('comets', len(c), 'kept', near.sum())
Y = np.concatenate([Y, Yc[near]]); ep = np.r_[ep, cf('epoch')[near]]; q = np.r_[q, cf('q')[near]]; e = np.r_[e, cf('e')[near]]; a = np.r_[a, (cf('q') / (1 - np.where(cf('e') == 1, 1.0000001, cf('e'))))[near]]
H = np.r_[H, cf('M1')[near]]; G = np.r_[G, cf('K1')[near]]; z = [' '] * len(cc); kind = np.r_[np.full(len(name), 'A'), np.full(len(cc), 'C')]
name = np.r_[name, [r[F['full_name']].strip() for r in cc]]; U = np.r_[U, z]; ref = np.r_[ref, ['JPL'] * len(cc)]; arc = np.r_[arc, [f"{r[F['first_obs']]}..{r[F['last_obs']]}" for r in cc]]; last = np.r_[last, np.zeros(len(cc))]
lo, hi = int(ep.min()) - 10, int(max(ep.max(), 2461500)) + 10; grid0 = lo + .5; tt = grid0 + np.arange(2 * (hi - lo) + 1) * .5
P = SPK.open(str(D / 'jpl/de440s.bsp')); seg = lambda x, y: P[x, y].compute(tt).T / AU; sun = seg(0, 10); emb = seg(0, 3)
TP = np.stack([seg(0, 1), seg(0, 2), emb + seg(3, 399), emb + seg(3, 301), *[seg(0, k) for k in (4, 5, 6, 7, 8)]], 1) - sun[:, None]; del sun, emb
gm = K2 / np.array([6023682.156, 408523.7187, 332946.0487, 27068703.2, 3098703.59, 1047.348625, 3497.9018, 22902.95, 19412.26])
targets = np.arange(2458320, 2461410, 32) - lo; off = np.round(ep - grid0) - (ep - grid0); b = np.abs(off) > 1e-6
if b.any(): Z = Y[b]; _drift_all(Z, off[b]); Y[b] = Z; ep = ep + off; log('off-grid epochs moved', b.sum())
sub = np.where(q < 1.7, 1, np.where(a < 4.5, 4, 8)).astype(np.int64); sub[(kind == 'C') & (q < 3)] = 1
np.savez(D / 'objects.npz', tj=grid0 + targets, H=H, G=G, q=q, a=a, e=e, ep=ep, U=U, name=name, ref=ref, arc=arc, kind=kind, last=last, y0=Y); log('integrating', len(Y), 'objects to', len(targets), 'dates')
O = np.lib.format.open_memmap(D / 'states.npy', 'w+', np.float32, (len(targets), len(Y), 6)); N = 50000
for i in range(0, len(Y), N):
    O[:, i:i + N] = propagate(Y[i:i + N], ep[i:i + N], grid0, .5, TP, gm, targets, sub[i:i + N])
    if i // N % 4 == 3: O.flush(); log('done', min(i + N, len(Y)))
O.flush(); log('finished; non-finite', int((~np.isfinite(O[0]).all(1)).sum()))
