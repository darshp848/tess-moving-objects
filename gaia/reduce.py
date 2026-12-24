"""One daily folder of the on-board log in, candidate moving detections out.

Kept: G (on board) 12 to 21, a sky position, real field of view, a "single" entry of all_source within 0.4 arcsec,
no star of the star list within 0.5 arcsec, no other unmatched row of the same transit within 3 arcsec, no other kept
detection at the same place (0.25 arcsec) at another time of the same folder. Output DIR/red/revNNNNN.npz: tid (int64), ra, dec (float32, deg), g (int16, G = 21 - g/64).
usage: reduce.py DIR FIRST LAST [STEP] [WORKERS]      folder numbers, LAST exclusive; resumes"""
import sys, os, time, json, numpy as np, concurrent.futures as cf, multiprocessing as mp, numba as nb
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rangefile import RangeFile, get
import tiles as T
B = "https://cdn.gea.esac.esa.int/Gaia/gdr4/Auxiliary/OnboardDetectionAfXp/"
C = ["transit_id", "g_mag", "ra_low_precision", "dec_low_precision", "virtual_object_flag"]
RAD_SINGLE, RAD_STAR, RAD_FIXED, RAD_ISO = 0.4, 0.5, 0.25, 3.0
A = {}
def folders(D):
    fn = D + "/log_sizes.txt"
    if not os.path.exists(fn): open(fn, "wb").write(get(B + "_data_file_sizes.txt"))
    F = {}
    for l in open(fn):
        if ".parquet" in l:
            p, s = l.split(); F.setdefault(p.split("rev")[2][:5], []).append((p[2:], int(s)))
    return sorted(F.items())
def init(D):
    for k in ("start", "stars", "s_start", "s_stars"): A[k] = np.load(f"{D}/stars/{k}.npy", mmap_mode="r")
@nb.njit(cache=True, nogil=True)
def fixed(ra, dec, t, rad):
    """True where another row at another time (> 60 s) lies within rad arcsec; rows sorted by dec."""
    n = len(ra); out = np.zeros(n, np.bool_); rd = rad / 3600
    for i in range(n):
        c = np.cos(np.radians(dec[i]))
        for j in range(i + 1, n):
            dd = dec[j] - dec[i]
            if dd > rd: break
            x = abs(ra[j] - ra[i])
            if x > 180: x = 360 - x
            x *= c
            if x * x + dd * dd < rd * rd and abs(t[i] - t[j]) > 60: out[i] = out[j] = True
    return out
@nb.njit(cache=True, nogil=True)
def crowd(t, ra, dec, rad):
    """Number of other rows of the same transit (0.12 s) within rad arcsec; rows sorted by time."""
    n = len(t); o = np.zeros(n, np.int64); r2 = (rad / 3600) ** 2
    for i in range(n):
        j = i + 1; c = np.cos(np.radians(dec[i]))
        while j < n and t[j] - t[i] < 0.12:
            x = abs(ra[j] - ra[i]); x = min(x, 360 - x) * c; y = dec[j] - dec[i]
            if x * x + y * y < r2: o[i] += 1; o[j] += 1
            j += 1
    return o
def fetch_all(files, nthread=2, ahead=3):
    """Row groups of the files in order, fetched and decoded ahead by two threads (two connections)."""
    import pyarrow.parquet as pq, collections
    def group(p, s, q, meta):
        for k in range(6):
            try:
                rf = RangeFile(B + p, s, 1); d = pq.ParquetFile(rf, metadata=meta, pre_buffer=True).read_row_group(q, columns=C, use_threads=False); break
            except Exception:
                if k == 5: raise
                time.sleep(3 * k + 1)
        tid = d[0].to_numpy(); g, ra, dec, v = (d[i].to_numpy(zero_copy_only=False) for i in (1, 2, 3, 4))
        k = np.isfinite(ra) & np.isfinite(dec) & (g >= 0) & (g <= 576) & (((tid >> 15) & 3) < 2) & (v == 0)
        return tid[k], g[k].astype(np.int16), ra[k].astype(np.float32), dec[k].astype(np.float32), len(k)
    J = []
    for p, s in files:
        m = pq.ParquetFile(RangeFile(B + p, s)).metadata; J += [(p, s, q, m) for q in range(m.num_row_groups)]
    with cf.ThreadPoolExecutor(nthread) as e:
        Q = collections.deque()
        for j in J:
            Q.append(e.submit(group, *j))
            if len(Q) >= ahead: yield Q.popleft().result()
        while Q: yield Q.popleft().result()
def one(a):
    name, files, D = a; fn = f"{D}/red/rev{name}.npz"
    if os.path.exists(fn): return None
    t0 = time.time(); st = dict(name=name, rows=0, pos=0, single=0, kept=0); R = []
    for tid, g, ra, dec, nr in fetch_all(files):
            st["rows"] += nr; st["pos"] += len(tid)
            f8 = (ra.astype(np.float64), dec.astype(np.float64)); m = np.empty(len(ra), np.bool_); t1 = time.time()
            T.match(*f8, T.NX, T.OFF, A["start"], A["stars"], RAD_STAR, m); m = ~m; st["nostar"] = st.get("nostar", 0) + int(m.sum())
            # isolation is judged among all rows that match no star
            tid, g, ra, dec = tid[m], g[m], ra[m], dec[m]; o = np.argsort(tid); tid, g, ra, dec = tid[o], g[o], ra[o], dec[o]
            f8 = (ra.astype(np.float64), dec.astype(np.float64)); m = np.empty(len(ra), np.bool_)
            T.match(*f8, T.NX, T.OFF, A["s_start"], A["s_stars"], RAD_SINGLE, m); st["single"] += int(m.sum())
            iso = crowd((tid >> 17) * 2.048e-4, *f8, RAD_ISO) == 0; st["single_iso"] = st.get("single_iso", 0) + int((m & iso).sum()); st["iso"] = st.get("iso", 0) + int(iso.sum())
            st["match"] = round(st.get("match", 0) + time.time() - t1, 1); m &= iso
            R.append((tid[m], g[m], ra[m], dec[m]))
    tid, g, ra, dec = (np.concatenate(x) for x in zip(*R))
    o = np.argsort(dec, kind="stable"); tid, g, ra, dec = tid[o], g[o], ra[o], dec[o]
    k = ~fixed(ra.astype(np.float64), dec.astype(np.float64), (tid >> 17) * 2.048e-4, RAD_FIXED)
    tid, g, ra, dec = tid[k], g[k], ra[k], dec[k]; o = np.argsort(tid)
    np.savez(fn + ".tmp.npz", tid=tid[o], g=g[o], ra=ra[o], dec=dec[o]); os.replace(fn + ".tmp.npz", fn)
    st["kept"] = len(o); st["s"] = round(time.time() - t0, 1); return st
def main():
    D = sys.argv[1]; a, b = int(sys.argv[2]), int(sys.argv[3]); step = int(sys.argv[4]) if len(sys.argv) > 4 else 1
    w = int(sys.argv[5]) if len(sys.argv) > 5 else 4
    os.makedirs(D + "/red", exist_ok=True); F = folders(D); print(len(F), "folders in the log", flush=True)
    J = [(n, f, D) for n, f in F[a:b:step]]; t0 = time.time(); n = 0
    with cf.ProcessPoolExecutor(w, mp_context=mp.get_context("spawn"), initializer=init, initargs=(D,)) as e, open(D + "/reduce_stats.jsonl", "a") as o:
        for f in cf.as_completed([e.submit(one, j) for j in J]):
            n += 1; r = f.result()
            if r: o.write(json.dumps(r) + "\n"); o.flush()
            if n % 10 == 0 or len(J) < 40: print(n, len(J), f"{time.time()-t0:.0f} s", r, flush=True)
if __name__ == "__main__": main()
