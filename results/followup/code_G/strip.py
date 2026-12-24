"""Session G: a strip of rows of one TESS CCD for a whole sector, read by HTTP byte ranges from the public SPOC full-frame images (no whole frames kept).
strip.py SECTOR CAM CCD Y0 Y1 OUT.npz [BIN_HOURS=1]   Rows Y0..Y1 (0-based, as in the survey's trimmed pixels), all 2048 trimmed columns.
Frames are averaged into time bins. Times: file-name start time (search.known.key_btjd) plus half the cadence; not barycentred (error below 0.01 px for objects slower than 10 px/day).
Version 2 (as search/load.py does for whole frames): each frame's header is read too (second small request) for DQUALITY, TSTART and TSTOP; frames with bad quality bits
(all but the two stray-light bits) are dropped; a reference strip from a good mid-sector frame and a smooth background (median in 32-column cells) are subtracted from every frame
before averaging; the per-frame noise is kept. At most 8 parallel requests."""
import sys, io, time, numpy as np, threading
sys.path.insert(0, '/home/user/tess-moving-objects')
from search import known, load
from astropy.io import fits
from concurrent.futures import ThreadPoolExecutor
sec, cam, ccd, y0, y1 = map(int, sys.argv[1:6]); out = sys.argv[6]; bh = float(sys.argv[7]) if len(sys.argv) > 7 else 1.
keys = load.frames(sec, cam, ccd); print('frames', len(keys), flush=True)
raw = known.get(known.S3 + keys[len(keys) // 2], headers={'Range': 'bytes=0-287999'}).content; pos = 0; hs = []
for n in range(2):
    cards = ''
    while True:
        blk = raw[pos:pos + 2880].decode('ascii', 'replace'); pos += 2880; cards += blk
        if any(blk[i:i + 80].startswith('END' + ' ' * 77) for i in range(0, 2880, 80)): break
    hs.append(fits.Header.fromstring(cards))
h = hs[1]; nx, ny = h['NAXIS1'], h['NAXIS2']; assert h['BITPIX'] == -32 and (h['SCCSA'], h['SCCED'], h['SCIROWS'], h['SCIROWE']) == (45, 2092, 1, 2048), 'unexpected layout'
off = pos; a, b = off + y0 * nx * 4, off + (y1 + 1) * nx * 4 - 1; cad = (h['TSTOP'] - h['TSTART']); print('image %d x %d, data offset %d, cadence %.1f s, strip bytes %d' % (nx, ny, off, cad * 86400, b - a + 1), flush=True)
t = np.array([known.key_btjd(k) for k in keys]) + cad / 2; t0 = t.min(); nb_ = int((t.max() - t0) * 24 / bh) + 1; S = np.zeros((nb_, y1 - y0 + 1, 2048), 'f4'); N = np.zeros(nb_, 'i4'); TS = np.zeros(nb_); NZ = [[] for _ in range(nb_)]; lock = threading.Lock(); bad = [0]; flagged = [0]; done = [0]; tic = time.time()
def strip_of(key, o=None):
    o = off if o is None else o; a, b = o + y0 * nx * 4, o + (y1 + 1) * nx * 4 - 1   # the header length differs between frames of one sector (seen in Sector 105), so the offset is per frame
    r = known.get(known.S3 + key, headers={'Range': f'bytes={a}-{b}'}, tries=5).content; A = np.frombuffer(r, '>f4').reshape(y1 - y0 + 1, nx)[:, 44:2092].astype('f4')
    if not np.isfinite(A).mean() > .95: raise IOError('not finite')
    return np.nan_to_num(A)
def head_of(key):
    r = known.get(known.S3 + key, headers={'Range': 'bytes=0-34559'}, tries=5).content; p = 0
    for n in range(2):
        cards = ''
        while True:
            blk = r[p:p + 2880].decode('ascii', 'replace'); p += 2880; cards += blk
            if any(blk[i:i + 80].startswith('END' + ' ' * 77) for i in range(0, 2880, 80)): break
    hh = fits.Header.fromstring(cards); hh['_OFF'] = p; return hh
ref = None
for j in range(len(keys) // 3, len(keys)):
    hh = head_of(keys[j])
    if not (int(hh['DQUALITY']) & load.BADBITS): ref = strip_of(keys[j], hh['_OFF']); break
cells = np.arange(0, 2048, 32); cx = cells + 16
def flat(D):
    g = np.array([np.median(D[:, c:c + 32]) for c in cells]); g = np.convolve(np.r_[g[0], g, g[-1]], np.ones(3) / 3, 'valid') if False else g; return D - np.interp(np.arange(2048), cx, g)[None, :], g
def one(i):
    try:
        hh = head_of(keys[i])
        if int(hh['DQUALITY']) & load.BADBITS:
            with lock: flagged[0] += 1
            return
        D = strip_of(keys[i], hh['_OFF']) - ref; D, g = flat(D); tm = (float(hh['TSTART']) + float(hh['TSTOP'])) / 2; nz = float(1.4826 * np.median(np.abs(D[::2, ::4])))
    except Exception:
        with lock: bad[0] += 1
        return
    j = int((t[i] - t0) * 24 / bh)
    with lock:
        S[j] += D; N[j] += 1; TS[j] += tm; NZ[j].append(nz); done[0] += 1
        if done[0] % 1000 == 0: print('  %d frames, %.0f s, failed %d, flagged %d' % (done[0], time.time() - tic, bad[0], flagged[0]), flush=True)
with ThreadPoolExecutor(8) as p: list(p.map(one, range(len(keys))))
ok = N > 0; S[ok] /= N[ok, None, None]; np.savez(out, cube=S[ok], n=N[ok], btjd=TS[ok] / N[ok], noise=np.array([np.median(NZ[j]) for j in np.flatnonzero(ok)]), y0=y0, y1=y1, sector=sec, cam=cam, ccd=ccd, cadence_s=cad * 86400)
print('done: %d bins of %.1f h, %d frames used, %d failed, %d dropped for quality flags, %.0f s' % (ok.sum(), bh, done[0], bad[0], flagged[0], time.time() - tic))
