"""Build two lists from Gaia DR4 AllSourceAstrometry.
List 1, stars (DIR/start.npy, DIR/stars.npy). List 2, singles (DIR/s_start.npy, DIR/s_stars.npy): entries not in
gaia_source with at most 3 matched transits. These are the detections that Gaia could not tie to a source.
Kept: in_gaia_source, or matched_transits >= 4. Entries with fewer transits are NOT used: all_source holds one entry
for each unmatched single detection, so moving objects are in it (93 to 99.6% of known asteroid detections).
Stars with proper motion above 0.1 arcsec/yr are entered at five epochs.
usage: starlist.py DIR       (resumes; needs about 13 GB scratch, result 5 GB)"""
import sys, os, time, numpy as np, concurrent.futures as cf, multiprocessing as mp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rangefile import RangeFile, get
import tiles as T
B = "https://cdn.gea.esac.esa.int/Gaia/gdr4/All-source/AllSourceAstrometry/"
C = ["ra", "dec", "pmra", "pmdec", "matched_transits", "in_gaia_source"]
def one(a):
    import pyarrow.parquet as pq
    i, p, s, D = a; fn = f"{D}/runs/{i:04d}.npz"
    if os.path.exists(fn): return 0, 0, 0
    for k in range(4):
        try:
            d = pq.ParquetFile(RangeFile(B + p[2:], int(s)), pre_buffer=True).read(columns=C, use_threads=False); break
        except Exception as e:
            if k == 3: raise
            time.sleep(5)
    f = lambda c: np.nan_to_num(d[c].to_numpy(zero_copy_only=False).astype(float))
    ra, dec, pa, pd_, mt = (f(c) for c in C[:5]); gs = d["in_gaia_source"].to_numpy(zero_copy_only=False).astype(bool)
    k = gs | (mt >= 4); q = ~k; nq = int(q.sum())
    save(fn.replace("runs/", "sruns/"), ra[q], dec[q])
    ra, dec, pa, pd_ = ra[k], dec[k], pa[k], pd_[k]
    h = np.hypot(pa, pd_) > 100
    R, Dd = [ra], [dec]
    for t in (-2.7, -1.5, 1.4, 2.6):
        Dd.append(dec[h] + pd_[h] * t / 3.6e6); R.append((ra[h] + pa[h] * t / 3.6e6 / np.cos(np.radians(dec[h]))) % 360)
    ra, dec = np.concatenate(R), np.clip(np.concatenate(Dd), -90, 90)
    save(fn, ra, dec)
    return len(k), len(ra), nq
def save(fn, ra, dec):
    t = np.empty(len(ra), np.uint32); xy = np.empty(len(ra), np.uint16)
    T.encode(ra, dec, T.NX, T.OFF, t, xy)
    o = np.argsort((t.astype(np.uint64) << np.uint64(16)) | xy); t, xy = t[o], xy[o]
    np.savez(fn + ".tmp.npz", t=t, xy=xy); os.replace(fn + ".tmp.npz", fn)
def main(D):
    os.makedirs(D + "/runs", exist_ok=True); os.makedirs(D + "/sruns", exist_ok=True)
    L = [l.split() for l in get(B + "_data_file_sizes.txt").decode().split("\n") if ".parquet" in l]
    J = [(i, p, s, D) for i, (p, s) in enumerate(L)]
    t0 = time.time(); n = m = q = 0
    T.encode(np.zeros(1), np.zeros(1), T.NX, T.OFF, np.empty(1, np.uint32), np.empty(1, np.uint16))
    with cf.ProcessPoolExecutor(8, mp_context=mp.get_context("spawn")) as e:
        for k, (a, b, c) in enumerate(e.map(one, J)):
            n += a; m += b; q += c
            if k % 50 == 0: print(f"{k}/{len(J)} files, {n/1e6:.0f}M read, {m/1e6:.0f}M stars, {q/1e6:.0f}M singles, {time.time()-t0:.0f} s", flush=True)
    merge(D, len(J), "sruns", "s_"); merge(D, len(J), "runs", "")
def merge(D, n, sub, pre):
    c = np.zeros(T.NTILE + 1, np.uint32)
    for i in range(n):
        u, k = np.unique(np.load(f"{D}/{sub}/{i:04d}.npz")["t"], return_counts=True); c[u + 1] += k.astype(np.uint32)
    st = np.cumsum(c.astype(np.uint64)); assert st[-1] < 2**32; st = st.astype(np.uint32); np.save(f"{D}/{pre}start.npy", st)
    out = np.lib.format.open_memmap(f"{D}/{pre}stars.npy", "w+", np.uint16, (int(st[-1]),)); pos = st[:-1].copy()
    seen = np.zeros(T.NTILE, np.uint8)
    for i in range(n):
        z = np.load(f"{D}/{sub}/{i:04d}.npz"); _fill(z["t"].astype(np.int64), z["xy"], pos, out, seen)
    _sortt(st, out, seen); out.flush(); print(sub, len(out), "tiles", T.NTILE, flush=True)
import numba as nb
@nb.njit(cache=True)
def _fill(t, xy, pos, out, seen):
    last = -1
    for i in range(len(t)):
        k = t[i]
        if k != last: seen[k] += 1; last = k
        out[pos[k]] = xy[i]; pos[k] += 1
@nb.njit(cache=True)
def _sortt(st, out, seen):
    for k in range(len(seen)):
        if seen[k] > 1: out[st[k]:st[k + 1]] = np.sort(out[st[k]:st[k + 1]])
if __name__ == "__main__": main(sys.argv[1])
