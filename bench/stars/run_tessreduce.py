"""TESSreduce 2.0.0 (R. Ridden-Harper et al., MIT) on our binned images: background, alignment, reference subtraction, background again.

The package's own class and reduce(), given a cube directly (its flux=, mjd=, wcs= input). Usage: run_tessreduce.py FIELD_DIR GAIA_CSV OUT CUBE y0 x0 [...]
"""
import json, os, sys, time
for k in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ.setdefault(k, '1')
import numpy as np, warnings; warnings.filterwarnings('ignore')
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import data, fast_inpaint, tessreduce as tr
if not os.environ.get('SLOW_INPAINT'): fast_inpaint.install()      # same numbers, less time
BIG = Path('/opt/b/stars'); MARGIN = 16
OPT = dict(calibrate=False, plot=False, create_lc=False, center_mask=False, num_cores=1, verbose=int(os.environ.get('TR_VERBOSE', '1')), timing=True)      # no light curve, no target in the centre; the rest is the package's default


def cat_file(csv, F):
    """Star list in the package's offline form (ra, dec, Gmag, RPmag)."""
    import pandas as pd
    f = Path(csv).with_suffix('.tr.csv')
    if not f.exists():
        q = pd.read_csv(csv); q = q[q.phot_g_mean_mag < 19.5]; g = f.with_suffix(f'.{os.getpid()}'); pd.DataFrame(dict(ra=q.ra, dec=q.dec, Gmag=q.phot_g_mean_mag, RPmag=q.phot_rp_mean_mag)).to_csv(g, index=False); os.replace(g, f)
    return str(f)


def ref_index(bg):
    """The package's rule in get_ref (brightest of the 5% lowest skies). We apply it to the sky that was taken off before."""
    s = bg.copy(); s[s <= 0] = 1e5; lim = np.percentile(s, 5); s[s > lim] = 0; return int(np.argmax(s))


def tile(F, cat, cube, y0, x0, core=data.BLK, hours=3, **kw):
    """Difference images of the core x core px at (y0, x0), 3 h bins, e/s. hours: bins given to the package."""
    n = core + 2 * MARGIN; a, b = min(max(y0 - MARGIN, 0), 2048 - n), min(max(x0 - MARGIN, 0), 2048 - n); X = F.flux(cube, a, b, n, n); t, bg = F.t, F.bg
    if hours == 3: X, t, bg = F.bin3(X), F.t3, np.array([F.bg[g].mean() for g in F.g3])
    q = tr.tessreduce(flux=X.astype('f8'), mjd=t + 56999.5, wcs=F.wcs(a, b), sector=F.sec, camera=F.cam, ccd=F.ccd, ref_ind=ref_index(bg), reduce=False, catalogue_path=cat, prf_path=str(BIG / 'prf'), vector_path=str(BIG / 'vec'), col_offset=45, **{**OPT, **kw}); del X
    q.column, q.row = b, a; q.shift = None; q.reduce()
    R = np.asarray(q.flux, 'f4'); R = R if hours == 3 else F.bin3(R); return R[:, y0 - a:y0 - a + core, x0 - b:x0 - b + core], q


if __name__ == '__main__':
    a = sys.argv[1:]; F = data.Field(a[0]); cat = cat_file(a[1], F); out = Path(a[2]); out.mkdir(parents=True, exist_ok=True); core = int(os.environ.get('TR_CORE', '256')); import resource
    kw = json.loads(os.environ.get('TR_OPT', '{}'))
    for y0, x0 in np.array(a[4:], int).reshape(-1, 2):      # corners of core x core squares
        fs = [(out / f'r_{y0+i:04}_{x0+j:04}.npy', i, j) for i in range(0, core, 128) for j in range(0, core, 128)]
        if all(f.exists() for f, *_ in fs): continue
        t0 = time.time(); R, q = tile(F, cat, a[3], y0, x0, core, **kw)
        for f, i, j in fs: np.save(f, R[:, i:i + 128, j:j + 128])
        np.save(out / f'shift_{y0:04}_{x0:04}.npy', q.shift); print(f'tessreduce {a[3]} {y0} {x0} {time.time()-t0:.0f}s nan {np.isnan(R).mean():.4f} dead bins {int(np.isnan(R).all((1, 2)).sum())} shift sd {np.nanstd(q.shift, 0).round(4)}', flush=True); print('peak memory GB', round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6, 2), flush=True)
