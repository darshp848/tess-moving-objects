"""Build the known-object database: every orbit in the MPC file plus JPL comets, integrated with
planetary perturbations and stored as heliocentric states every 32 days. Usage: build.py DATADIR"""
import gzip, json, sys, time, re
from pathlib import Path
import numpy as np
from jplephem.spk import SPK
from kernels import *
from kernels import _drift_all
D = Path(sys.argv[1]); AU = 149597870.7
t0 = time.time()
def log(*a): print(f'{time.time()-t0:6.1f}s', *a, flush=True)
B62 = {c: i for i, c in enumerate('0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz')}
from astropy.time import Time
_ep = {}
def epoch(s):
    if s not in _ep:
        y = {'I': 18, 'J': 19, 'K': 20}[s[0]]*100+int(s[1:3])
        _ep[s] = Time(f'{y}-{B62[s[3]]:02}-{B62[s[4]]:02}', scale='tt').jd
    return _ep[s]
def num(s, d=np.nan):
    try: return float(s)
    except ValueError: return d
def parse(lines, src):
    for l in lines:
        if len(l) < 160 or l.startswith('-') or not l[20:21].strip(): continue
        try:
            ep = epoch(l[20:25]); M = float(l[26:35]); e = float(l[70:79]); a = float(l[92:103])
            yield (l[:7].strip(), l[166:194].strip(), num(l[8:13]), num(l[14:19], .15), ep, M, float(l[37:46]),
                   float(l[48:57]), float(l[59:68]), e, a, l[105:106], l[107:116].strip(), l[127:136].strip(), l[123:126].strip(), src)
        except (ValueError, KeyError): bad.append(l)
bad = []; rows = {}
with gzip.open(D/'mpc/MPCORB.DAT.gz', 'rt', encoding='latin1') as f:
    for l in f:
        if l.startswith('-----'): break
    for r in parse(f, 'MPCORB'): rows[r[0]] = r
n0 = len(rows)
for fn in ['Distant.txt', 'DAILY.DAT']:
    n = len(rows)
    for r in parse(open(D/'mpc'/fn, encoding='latin1'), fn): 
        if r[0] not in rows: rows[r[0]] = r
    log(fn, 'adds', len(rows)-n)
R = list(rows.values()); log('minor planets', n0, len(R), 'unparsed lines', len(bad), [b[:30] for b in bad[:5]])
g = lambda k: np.array([r[k] for r in R])
a, e = g(10), g(9)
mm = np.sqrt(K2)/a**1.5
M = (np.deg2rad(g(5))+np.pi)%(2*np.pi)-np.pi
Y = elements_to_state(a*(1-e), e, np.deg2rad(g(8)), np.deg2rad(g(7)), np.deg2rad(g(6)), M/mm)
ep, H, G = g(4), g(2), g(3); q = a*(1-e)
name = [f'{r[1]}' or r[0] for r in R]; U = list(g(11)); ref = list(g(12)); arc = list(g(13)); kind = ['A']*len(R)
# comets from JPL
J = json.load(open(D/'jpl/comets.json')); F = {k: i for i, k in enumerate(J['fields'])}
c = [r for r in J['data'] if None not in [r[F[k]] for k in ('epoch', 'e', 'q', 'i', 'om', 'w', 'tp')]]
cf = lambda k: np.array([float(r[F[k]]) if r[F[k]] else np.nan for r in c])
Yc = elements_to_state(cf('q'), cf('e'), np.deg2rad(cf('i')), np.deg2rad(cf('om')), np.deg2rad(cf('w')), cf('epoch')-cf('tp'))
near = np.abs(cf('epoch')-2459500) < 60*365.25     # integrate at most 60 years
log('comets', len(c), 'kept', near.sum())
Y = np.concatenate([Y, Yc[near]]); ep = np.r_[ep, cf('epoch')[near]]
q = np.r_[q, cf('q')[near]]; e = np.r_[e, cf('e')[near]]; a = np.r_[a, (cf('q')/(1-np.where(cf('e') == 1, 1.0000001, cf('e'))))[near]]
H = np.r_[H, cf('M1')[near]]; G = np.r_[G, cf('K1')[near]]
cc = [r for r, k in zip(c, near) if k]
name += [r[F['full_name']].strip() for r in cc]; U += [' ']*len(cc); ref += ['JPL']*len(cc)
arc += [f"{r[F['first_obs']]}..{r[F['last_obs']]}" for r in cc]; kind += ['C']*len(cc)
# planet table every half day
lo, hi = int(ep.min())-10, int(max(ep.max(), 2461500))+10
grid0 = lo+.5; tt = grid0+np.arange(2*(hi-lo)+1)*.5
S = SPK.open(str(D/'jpl/de440s.bsp')); seg = lambda x, y: S[x, y].compute(tt).T/AU
sun = seg(0, 10); emb = seg(0, 3)
T = np.stack([seg(0, 1), seg(0, 2), emb+seg(3, 399), emb+seg(3, 301), *[seg(0, k) for k in (4, 5, 6, 7, 8)]], 1)-sun[:, None]
gm = K2/np.array([6023682.156, 408523.7187, 332946.0487, 27068703.2, 3098703.59, 1047.348625, 3497.9018, 22902.95, 19412.26])
targets = np.unique([np.arange(2458320, 2461410, 32)[np.argmin(abs(np.arange(2458320, 2461410, 32)+.5-2457000-o['track']['btjd'][4]))] for o in json.load(open(sys.argv[2]))])-lo      # only the dates next to our sectors
tj = grid0+targets
# bring odd epochs onto the grid
off = np.round(ep-grid0)-(ep-grid0)
bad_ep = np.abs(off) > 1e-6
if bad_ep.any(): 
    Z = Y[bad_ep]; _drift_all(Z, off[bad_ep]); Y[bad_ep] = Z; ep = ep+off
    log('off-grid epochs moved', bad_ep.sum())
sub = np.where(q < 1.7, 1, np.where(a < 4.5, 4, 8)).astype(np.int64)
sub[(kind == 'C') if False else np.array([k == 'C' for k in kind]) & (q < 3)] = 1
log('integrating', len(Y), 'objects to', len(targets), 'dates')
O = np.lib.format.open_memmap(D/'states.npy', 'w+', np.float32, (len(targets), len(Y), 6))
order = np.arange(len(Y)); N = 200000
for i in range(0, len(Y), N):
    O[:, i:i+N] = propagate(Y[i:i+N], ep[i:i+N], grid0, .5, T, gm, targets, sub[i:i+N])
    log('done', min(i+N, len(Y)))
np.savez(D/'objects.npz', tj=tj, H=H, G=G, q=q, a=a, e=e, ep=ep, U=np.array(U), name=np.array(name), ref=np.array(ref), arc=np.array(arc), kind=np.array(kind))
log('non-finite', int((~np.isfinite(O[0]).all(1)).sum()))
