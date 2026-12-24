"""Isolated Tracklet File: parse once, reduce to tracklets (position, rate) and cache as npz.

python -m methods.itf build         -> /home/user/itf/tracklets.npz, all tracklets 2018 July on
"""
import gzip, sys, time, numpy as np
from pathlib import Path
D = Path('/home/user/itf')


def f(col, bad=np.nan):
    """bytes column -> float, blanks give nan"""
    s = np.char.strip(col); o = np.full(len(s), bad, 'f8'); k = s != b''
    try: o[k] = s[k].astype('f8')
    except ValueError:
        for i in np.where(k)[0]:
            try: o[i] = float(s[i])
            except ValueError: pass
    return o


def parse(raw):
    A = np.frombuffer(raw, 'u1').reshape(-1, 81); c = lambda a, b: np.ascontiguousarray(A[:, a:b]).view(f'S{b-a}').ravel()
    ok = (A[:, 19] == 32) & (A[:, 22] == 32) & (A[:, 80] == 10); y = f(c(15, 19)); ok &= np.isfinite(y) & (y > 2017)
    A = A[ok]; c = lambda a, b: np.ascontiguousarray(A[:, a:b]).view(f'S{b-a}').ravel()
    Y, M, dd = f(c(15, 19)), f(c(20, 22)), f(c(23, 32))
    ym = (Y.astype(int) - 1970) * 12 + M.astype(int) - 1; mjd = ym.astype('datetime64[M]').astype('datetime64[D]').astype(int) + 40587 + dd - 1
    ra = (f(c(32, 34)) + f(c(35, 37)) / 60 + np.nan_to_num(f(c(38, 44))) / 3600) * 15
    sg = np.where(A[:, 44] == 45, -1, 1); dec = sg * (f(c(45, 47)) + f(c(48, 50)) / 60 + np.nan_to_num(f(c(51, 56))) / 3600)
    return dict(trk=c(5, 12).copy(), mjd=mjd, ra=ra, dec=dec, mag=f(c(65, 70)), band=c(70, 71).copy(), obs=c(77, 80).copy(), note=c(14, 15).copy())


def build(t0=2017.9):
    s = time.time(); out = []; L = 81 * 1500000; odd = 0
    with gzip.open(D / 'itf.txt.gz') as h:
        rest = b''
        while (b := h.read(L)):
            b = rest + b; cut = b.rfind(b'\n') + 1; rest = b[cut:]; b = b[:cut]
            if len(b) % 81 or b[80::81].strip(b'\n'):
                l = b.split(b'\n')[:-1]; odd += sum(len(x) != 80 for x in l); b = b'\n'.join(x[:80].ljust(80) for x in l) + b'\n'
            out.append(parse(b)); print(f'{time.time()-s:.0f}s', len(out), sum(len(o['mjd']) for o in out), 'odd', odd, flush=True)
    o = {k: np.concatenate([p[k] for p in out]) for k in out[0]}
    k = np.isfinite(o['ra'] + o['dec'] + o['mjd']) & (o['note'] != b's') & (o['note'] != b'S')   # satellite position lines go
    o = {a: b[k] for a, b in o.items()}; np.savez(D / 'obs.npz', **o)
    # a tracklet: same name, same observatory, gap under 0.6 day
    i = np.lexsort((o['mjd'], o['trk'], o['obs'])); o = {a: b[i] for a, b in o.items()}
    new = np.r_[True, (o['trk'][1:] != o['trk'][:-1]) | (o['obs'][1:] != o['obs'][:-1]) | (np.diff(o['mjd']) > .6)]
    g = np.cumsum(new) - 1; n = np.bincount(g); a = np.where(new)[0]; m = lambda v: np.bincount(g, v) / n
    t = m(o['mjd']); dt = o['mjd'] - t[g]; r0 = o['ra'][a]; dr = (o['ra'] - r0[g] + 180) % 360 - 180; cd = np.cos(np.deg2rad(o['dec'][a]))
    x = dr * cd[g] * 3600; yy = (o['dec'] - o['dec'][a][g]) * 3600; xx = np.bincount(g, dt * dt)
    with np.errstate(all='ignore'):
        vx, vy = np.bincount(g, dt * x) / xx, np.bincount(g, dt * yy) / xx
        fx = x - m(x)[g] - vx[g] * dt; fy = yy - m(yy)[g] - vy[g] * dt; rms = np.sqrt((np.bincount(g, fx * fx) + np.bincount(g, fy * fy)) / np.maximum(2 * n - 4, 1))
        mg = np.isfinite(o['mag']); mag = np.bincount(g, np.where(mg, o['mag'], 0)) / np.bincount(g, mg)
    span = np.maximum.reduceat(o['mjd'], a) - np.minimum.reduceat(o['mjd'], a)
    np.savez(D / 'tracklets.npz', trk=o['trk'][a], obs=o['obs'][a], band=o['band'][a], n=n, mjd=t, ra=(r0 + m(x) / 3600 / cd) % 360, dec=o['dec'][a] + m(yy) / 3600,
             vx=vx, vy=vy, rms=rms, span=span, mag=mag)
    print('tracklets', len(a), 'span>0', (span > 0).sum(), f'{time.time()-s:.0f}s')


if __name__ == '__main__': build()
