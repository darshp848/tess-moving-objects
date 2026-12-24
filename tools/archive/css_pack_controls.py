"""Pack the per-night values at the place (index 0) and at 1000 shifted places into one file per object, results/archive/css_controls/NAME.npz (arrays NIGHTKEY_f and NIGHTKEY_e, flux and error in units of a source of G 22), so that the sums can be repeated from the repository.
python css_pack_controls.py pack NAME ...   |   python css_pack_controls.py unpack NAME ... (writes them where css_report.py reads them)"""
import sys, glob, os, numpy as np; W = '/tmp/claude-0/s/710951617327/scratchpad/css/'; O = '../../results/archive/css_controls/'; os.makedirs(O, exist_ok=True); os.makedirs(W, exist_ok=True)
for nm in sys.argv[2:]:
    if sys.argv[1] == 'pack':
        D = {}
        for f in sorted(glob.glob(W + f'ctl_{nm}_*.npz')): z = np.load(f); k = os.path.basename(f)[len(f'ctl_{nm}_'):-4]; D[k + '__f'] = z['f'].astype('float32'); D[k + '__e'] = z['e'].astype('float32')
        np.savez_compressed(O + nm + '.npz', **D); print(nm, len(D) // 2, 'nights', os.path.getsize(O + nm + '.npz') // 1000, 'kB')
    else:
        z = np.load(O + nm + '.npz')
        for k in z.files:
            if k.endswith('__f'): f = W + f'ctl_{nm}_{k[:-3]}.npz'; os.path.exists(f) or np.savez(f, f=z[k], e=z[k[:-3] + '__e'])
