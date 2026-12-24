"""Two shortcuts for TESSreduce, both checked against the originals: griddata() and inpaint_biharmonic().

inpaint_biharmonic: same answer as skimage.restoration.inpaint_biharmonic for one image, with solved regions kept in memory. TESSreduce calls it for every image with nearly the same mask.

loss() follows tessreduce.sep_aligner (MIT License, Copyright (c) 2020 Ryan Ridden-Harper).
The equations are skimage's (biharmonic stencil, cut at the edges by the same rule, clip to the range of the known pixels). Regions more than two pixels apart do not influence each other, so each is solved alone.
"""
import numpy as np, scipy.sparse as sp, scipy.ndimage as ndi
from scipy.sparse.linalg import splu
from skimage.restoration.inpaint import _get_neigh_coef
from skimage.measure import label
_L, _C, _M = {}, {}, {}
KR = ndi.generate_binary_structure(2, 1)


def stencil(shape):
    if shape in _L: return _L[shape]
    H, W = shape; r, c, v = [], [], []; memo = {}
    for i in range(H):
        for j in range(W):
            a, b, e, f = max(i - 2, 0), min(i + 3, H), max(j - 2, 0), min(j + 3, W); k = (b - a, f - e, i - a, j - e)
            if k not in memo: _, x, y = _get_neigh_coef(k[:2], k[2:], dtype=float); memo[k] = x, y
            x, y = memo[k]; r += [i * W + j] * len(y); c += list((x[0] + a) * W + x[1] + e); v += list(y)
    _L[shape] = sp.csr_matrix((v, (r, c)), shape=(H * W, H * W)); return _L[shape]


def region(shape, idx):
    """Solver of one region: (known pixels used, function of their values)."""
    k = (shape, idx.tobytes())
    if k in _C: return _C[k]
    A = stencil(shape)[idx]; A.sum_duplicates(); inside = np.zeros(A.shape[1], bool); inside[idx] = True; cols = np.unique(A.indices); kn = cols[~inside[cols]]; Q = A[:, idx].tocsc(); B = -A[:, kn]
    lu = splu(Q)
    if len(idx) <= 400: W = lu.solve(B.toarray()); s = (idx, kn, W.dot)
    else: s = (idx, kn, lambda x, lu=lu, B=B: lu.solve(B @ x))
    if len(_C) > 30000: _C.clear()
    _C[k] = s; return s


def inpaint_biharmonic(image, mask):
    image = np.asarray(image, float); mask = np.asarray(mask, bool); k = (mask.shape, mask.tobytes()); s = _M.get(k)
    if s is None:
        lab = label(ndi.binary_dilation(mask, structure=KR)) * mask; f = lab.ravel(); o = np.argsort(f, kind='stable'); u, st = np.unique(f[o], return_index=True); P = np.split(o, st[1:]); s = [region(mask.shape, q) for l, q in zip(u, P) if l > 0]
        if len(_M) > 4: _M.clear()
        _M[k] = s
    out = image.copy().ravel(); src = image.ravel(); known = src[~mask.ravel()]
    for idx, kn, g in s: out[idx] = g(src[kn])
    return np.clip(out, known.min(), known.max()).reshape(image.shape)


_G = {}


def griddata(points, values, xi, method='linear', **kw):
    """scipy.interpolate.griddata for the same points again and again: triangulation, weights and neighbours are kept."""
    from scipy.interpolate import griddata as slow
    from scipy.interpolate import NearestNDInterpolator
    from scipy.spatial import Delaunay
    if kw or method not in ('linear', 'nearest'): return slow(points, values, xi, method=method, **kw)
    values = np.ma.filled(values, np.nan) if np.ma.isMaskedArray(values) else np.asarray(values); P = np.c_[points[0], points[1]].astype(float); k = (method, P.tobytes(), xi[0].shape)
    if k not in _G:
        if len(_G) > 3: _G.clear()
        X = np.c_[xi[0].ravel(), xi[1].ravel()].astype(float)
        if method == 'linear':
            D = Delaunay(P); e = D.find_simplex(X); t = D.transform[e]; b = np.einsum('ijk,ik->ij', t[:, :2], X - t[:, 2]); _G[k] = D.simplices[e], np.c_[b, 1 - b.sum(1)], e < 0
        else: _G[k] = NearestNDInterpolator(P, np.arange(len(P), dtype=float))(X).astype(int),
    g = _G[k]
    if method == 'nearest': return values[g[0]].reshape(xi[0].shape)
    o = (values[g[0]] * g[1]).sum(1); o[g[2]] = np.nan; return o.reshape(xi[0].shape)


class _Np:
    """numpy, but nanmedian of a float64 array without axis comes from bottleneck (same value, less time)."""
    def __getattr__(s, k): return getattr(np, k)

    @staticmethod
    def nanmedian(a, axis=None, **k):
        import bottleneck as bn
        return bn.nanmedian(a) if axis is None and not k and type(a) is np.ndarray and a.dtype == np.float64 and a.size else np.nanmedian(a, axis=axis, **k)


def loss(sci, ref, w_cols, dx, dy):
    """sep_aligner._loss_composite with the loop over stars written as one array sum."""
    from scipy.ndimage import shift
    c = sci.shape[0]; h = (c - 1) // 2; n = len(w_cols) // c; d = ((shift(sci, (-dy, -dx), order=5, mode='nearest') - ref) ** 2)[h - 1:h + 2].reshape(3, n, c)[:, :, h - 1:h + 2].sum((0, 2)); w = w_cols[::c][:n]; ok = np.isfinite(d)
    return float((w[ok] * d[ok]).sum()) / max(float(w[ok].sum()), 1e-30)


def install():
    """Put both in the places that tessreduce.helpers.Smooth_bkg calls."""
    import types, tessreduce.helpers as h, tessreduce.sep_aligner as g
    h.np = g.np = _Np(); g._loss_composite = loss
    h.griddata = griddata; h.inpaint = types.SimpleNamespace(inpaint_biharmonic=inpaint_biharmonic)
