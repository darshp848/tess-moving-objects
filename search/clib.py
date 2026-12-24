import ctypes, subprocess, numpy as np
from pathlib import Path
H = Path(__file__).parent; so = H / '_cstack.so'
if not so.exists() or so.stat().st_mtime < (H / 'stack.c').stat().st_mtime:
    subprocess.check_call(['gcc', '-O3', '-march=native', '-ffast-math', '-fopenmp', '-shared', '-fPIC', '-o', str(so) + '.tmp', str(H / 'stack.c'), '-lm'])
    Path(str(so) + '.tmp').rename(so)
L = ctypes.CDLL(str(so)); P = ctypes.c_void_p; I = ctypes.c_int; F = ctypes.c_float
L.corr.argtypes = [P, I, I, I, P, I, P]
L.search.argtypes = [P, P, I, I, P, I, P, P, P, P, P, P, P, I, I, I, I, P, P, F, F, F, P, P, P, P]
L.search2.argtypes = [P, P, I, I, P, I, P, P, P, I, I, I, I, P, P, F, F, F, P, F, P, P, P, P]
L.direct.argtypes = [P, P, I, I, I, P, P, P, I, F, F, P, P]


def ptr(a): assert a.flags.c_contiguous; return a.ctypes.data


def corr(A, K):
    A = np.ascontiguousarray(A, 'f4'); K = np.ascontiguousarray(K, 'f4'); O = np.empty_like(A)
    L.corr(ptr(A), *A.shape, ptr(K), K.shape[0] // 2, ptr(O)); return O


def direct(N, D, px, py, g, G, un, ud):
    px = np.ascontiguousarray(px, 'f4'); py = np.ascontiguousarray(py, 'f4'); g = np.ascontiguousarray(g, 'i4'); m, T = px.shape
    a = np.empty((m, G), 'f4'); b = np.empty((m, G), 'f4')
    L.direct(ptr(N), ptr(D), N.shape[1], T, m, ptr(px), ptr(py), ptr(g), G, un, ud, ptr(a), ptr(b)); return a, b


for f in (L.crms0, L.crms1): f.argtypes = [P, I, I, P]; f.restype = None


def crms(X, axis):
    X = np.ascontiguousarray(X, 'f4'); q = np.abs(X[::9] if axis == 0 else X[:, ::37])
    s = (1.4826 * np.median(q, axis=axis)).astype('f4') + 1e-9; s = np.ascontiguousarray(s)
    (L.crms0 if axis == 0 else L.crms1)(ptr(X), *X.shape, ptr(s)); return s
