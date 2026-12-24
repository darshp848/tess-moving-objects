"""Separate look at one track from the raw frames: read only the detector rows around it (HTTP ranges), every STEP-th frame.

  strip.py fetch NAME Y0 Y1 STEP OUT.npz        run in the CODE worktree; NAME = sSSSS_C_D ; at most 4 requests at a time
Saves rows Y0..Y1 and all 2048 image columns limited to X0..X1 (optional last two arguments) as float32 with the frame times.
"""
import io, json, re, sys, time, numpy as np
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, '.')
from search import load, known
from astropy.io import fits


def fetch(name, y0, y1, step, out, x0=0, x1=2048):
    sec, cam, ccd = int(name[1:5]), int(name[6]), int(name[8]); keys = load.frames(sec, cam, ccd)[::step]; t0 = time.time(); off = {}
    for k in (keys[0], keys[len(keys) // 2], keys[-1]):
        h = fits.open(io.BytesIO(load.get(load.B + k, headers={'Range': 'bytes=0-199999'}).content), lazy_load_hdus=True, ignore_missing_end=True); off[k] = h[1]._data_offset, h[1].header['NAXIS1'], h[1].header['BITPIX']
    assert len(set(off.values())) == 1, off; o, nx, bp = list(off.values())[0]; assert bp == -32; print('data offset', o, 'row length', nx, len(keys), 'frames', flush=True)

    def one(k):
        try: b = load.get(load.B + k, headers={'Range': f'bytes={o + y0 * nx * 4}-{o + y1 * nx * 4 - 1}'}).content; return np.frombuffer(b, '>f4').reshape(y1 - y0, nx)[:, 44 + x0:44 + x1].astype('f4')
        except Exception as e: print('missing', k, e); return np.full((y1 - y0, x1 - x0), np.nan, 'f4')
    with ThreadPoolExecutor(4) as p: A = np.array(list(p.map(one, keys)))
    t = np.array([known.key_btjd(k) for k in keys]); np.savez(out, A=A, t=t, y0=y0, x0=x0); print('done', A.shape, round(time.time() - t0), 's', flush=True)


if __name__ == '__main__': a = sys.argv[2:]; fetch(a[0], int(a[1]), int(a[2]), int(a[3]), a[4], *map(int, a[5:7]))
