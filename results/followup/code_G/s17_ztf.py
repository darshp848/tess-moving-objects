"""Session G: ZTF matched-filter maps along worker B's orbit of the S17 1-4 source, with B's loader. s17_ztf.py load LO HI | (then s17_win.py)
load: lists ZTF images from IRSA for days LO..HI from mid-sector and saves maps (1 arcsec grid, +-50 arcsec around B's orbit place) to /root/work/g_s17/maps_LO_HI.npz."""
import sys, json, pickle, os, numpy as np, concurrent.futures as cf
sys.path.insert(0, '/root/work/g_s17/b')
_T = cf.ThreadPoolExecutor; cf.ThreadPoolExecutor = lambda n=2, *a, **k: _T(2)      # at most 2 requests at a time to IRSA
import arc, archives as A
W = '/root/work/g_s17/'; d = json.load(open(W + 'b/s0017_1_4_1315_548_arc.json')); P = arc.Path(d['start']); p = np.array([d['windows'][2]['best']])
if __name__ == '__main__':
    lo, hi = float(sys.argv[2]), float(sys.argv[3]); X, V, D = P.state(p); el = A.state_to_elements(X[0], V[0], P.t0 - D[0] / arc.C); f = W + 'rows_%g_%g.pkl' % (lo, hi)
    if os.path.exists(f): rows = pickle.load(open(f, 'rb'))
    else: rows = A.ztf_irsa(el, P.t0 + lo, P.t0 + hi); pickle.dump(rows, open(f, 'wb'))
    print(len(rows), 'images listed', flush=True); out = []
    for i in range(0, len(rows), 40):
        I = arc.Images(rows[i:i + 40], P, np.tile(p, (2, 1)), extra=50); out.append(I); print(i, 'usable', len(I.t), 'lost', I.lost, 'H', I.H, flush=True)
    H = max(I.H for I in out); pad = lambda a, h: np.pad(a, ((0, 0), (H - h, H - h), (H - h, H - h)))
    np.savez(W + 'maps_%g_%g.npz' % (lo, hi), psi=np.concatenate([pad(I.psi, I.H) for I in out]), phi=np.concatenate([pad(I.phi, I.H) for I in out]), t=np.concatenate([I.t for I in out]), ob=np.concatenate([I.ob for I in out]), m=np.concatenate([I.m for I in out]), e=np.concatenate([I.e for I in out]), q=np.concatenate([I.q for I in out]), names=np.array([r['image'] for I in out for r in I.rows]), filt=np.array([r['filt'] for I in out for r in I.rows]), maglim=np.array([r['maglim'] for I in out for r in I.rows]), H=H)
    print('saved', flush=True)
