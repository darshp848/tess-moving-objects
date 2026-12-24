"""Row band of one CCD, averaged per hour bin. usage: fetch.py TAG SECTOR CCD Y0 Y1 hourly|all THREADS. Resumable (state saved each minute)."""
from common import *
tag, sec, ccd, y0, y1, mode, nth = sys.argv[1], *map(int, sys.argv[2:6]), sys.argv[6], int(sys.argv[7])
out = D / f'{tag}_{ccd}.npz'
if out.exists(): print(tag, ccd, 'there'); sys.exit()
cam = int(sys.argv[8]) if len(sys.argv) > 8 else 1
K = frames(sec, ccd, cam); ft = np.array([ftime(k) for k in K]); b = np.floor((ft - ft[0]) * 24 + 1e-6).astype(int); nb = b.max() + 1; nr = y1 - y0
acc = np.zeros((nb, nr, 2136), 'f4'); cnt = np.zeros(nb, int); ts = np.zeros(nb); stray = np.zeros(nb, int); bad = np.zeros(nb, int); fail = []
st = D / f'{tag}_{ccd}.state.npz'; done = np.zeros(nb, bool)
if st.exists():
    z = np.load(st); acc, cnt, ts, stray, bad, done = [z[k] for k in ('acc', 'cnt', 'ts', 'stray', 'bad', 'done')]
def one(i):
    if done[i]: return
    a = np.zeros((nr, 2136), 'f8'); m = 0; tt = 0.; ss = 0; bb = 0
    for j in np.where(b == i)[0]:
        try:
            h, q = head(K[j]); dq = int(h['DQUALITY'])
            if dq & load.BADBITS: bb += 1; continue
            r = get(B + K[j], headers={'Range': f'bytes={q+y0*8544}-{q+y1*8544-1}'}); A = np.frombuffer(r.content, '>f4').reshape(nr, 2136)
        except Exception as e: fail.append(K[j]); print('FAIL', K[j], repr(e)[:100], flush=True); continue
        a += np.nan_to_num(A); m += 1; tt += (h['TSTART'] + h['TSTOP']) / 2; ss += bool(dq)
        if mode == 'hourly': break
    if m: acc[i] = a / m; ts[i] = tt / m
    cnt[i] = m; stray[i] = ss; bad[i] = bb; done[i] = True
t0 = time.time(); last = t0
with ThreadPoolExecutor(nth) as p:
    for i, _ in enumerate(p.map(one, range(nb))):
        if time.time() - last > 40:
            last = time.time(); print(tag, ccd, f'{i}/{nb} bins {last-t0:.0f}s', flush=True)
            if mode == 'all' and i % 3 == 0: np.savez(st, acc=acc, cnt=cnt, ts=ts, stray=stray, bad=bad, done=done)
ok = cnt > 0
np.savez(out, cube=acc[ok], t=ts[ok], stray=stray[ok] > 0, cnt=cnt[ok], y0=y0, nb=nb, nfail=len(fail))
if st.exists(): st.unlink()
print(tag, ccd, 'done', int(ok.sum()), 'of', nb, 'bins, frames', int(cnt.sum()), 'bad', int(bad.sum()), 'fail', len(fail), f'{time.time()-t0:.0f}s', flush=True)
