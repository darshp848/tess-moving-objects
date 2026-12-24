"""One daily folder of the on-board log in, candidate moving detections out.

Kept: G (on board) 12 to 21, a sky position, real field of view, a "single" entry of all_source within 0.4 arcsec,
no star of the star list within 0.5 arcsec, no other kept detection at the same place (0.4 arcsec) at another time
of the same folder. Output DIR/red/revNNNNN.npz: tid (int64), ra, dec (float32, deg), g (int16, G = 21 - g/64).
usage: reduce.py DIR FIRST LAST [STEP] [WORKERS]      folder numbers, LAST exclusive; resumes"""
import sys, os, time, json, numpy as np, concurrent.futures as cf, multiprocessing as mp, numba as nb
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rangefile import RangeFile, get
import tiles as T
B = "https://cdn.gea.esac.esa.int/Gaia/gdr4/Auxiliary/OnboardDetectionAfXp/"
C = ["transit_id", "g_mag", "ra_low_precision", "dec_low_precision", "virtual_object_flag"]
RAD_SINGLE, RAD_STAR = 0.4, 0.5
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
@nb.njit(cache=True)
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
def one(a):
    import pyarrow.parquet as pq
    name, files, D = a; fn = f"{D}/red/rev{name}.npz"
    if os.path.exists(fn): return None
    t0 = time.time(); st = dict(name=name, rows=0, pos=0, single=0, kept=0, net=0.0); R = []
    for p, s in files:
        for k in range(5):
            try:
                rf = RangeFile(B + p, s); f = pq.ParquetFile(rf, pre_buffer=True); break
            except Exception:
                time.sleep(5 * k + 1)
        for q in range(f.metadata.num_row_groups):
            t1 = time.time(); d = f.read_row_group(q, columns=C, use_threads=False); st["net"] += time.time() - t1
            st["rows"] += len(d)
            tid = d[0].to_numpy(); g = d[1].to_numpy(zero_copy_only=False); ra = d[2].to_numpy(zero_copy_only=False); dec = d[3].to_numpy(zero_copy_only=False)
            k = np.isfinite(ra) & np.isfinite(dec) & (g >= 0) & (g <= 576) & (((tid >> 15) & 3) < 2) & (d[4].to_numpy(zero_copy_only=False) == 0)
            tid, g, ra, dec = tid[k], g[k].astype(np.int16), ra[k].astype(np.float32), dec[k].astype(np.float32); st["pos"] += len(tid)
            del d
            m = np.empty(len(ra), np.bool_); T.match(ra.astype(np.float64), dec.astype(np.float64), T.NX, T.OFF, A["s_start"], A["s_stars"], RAD_SINGLE, m)
            tid, g, ra, dec = tid[m], g[m], ra[m], dec[m]; st["single"] += len(tid)
            m = np.empty(len(ra), np.bool_); T.match(ra.astype(np.float64), dec.astype(np.float64), T.NX, T.OFF, A["start"], A["stars"], RAD_STAR, m)
            R.append((tid[~m], g[~m], ra[~m], dec[~m]))
    tid, g, ra, dec = (np.concatenate(x) for x in zip(*R))
    o = np.argsort(dec, kind="stable"); tid, g, ra, dec = tid[o], g[o], ra[o], dec[o]
    k = ~fixed(ra.astype(np.float64), dec.astype(np.float64), (tid >> 17) * 2.048e-4, 0.4)
    st["nostar"] = len(k); tid, g, ra, dec = tid[k], g[k], ra[k], dec[k]; o = np.argsort(tid)
    np.savez(fn + ".tmp.npz", tid=tid[o], g=g[o], ra=ra[o], dec=dec[o]); os.replace(fn + ".tmp.npz", fn)
    st["kept"] = len(o); st["s"] = round(time.time() - t0, 1); st["net"] = round(st["net"], 1); return st
def main():
    D = sys.argv[1]; a, b = int(sys.argv[2]), int(sys.argv[3]); step = int(sys.argv[4]) if len(sys.argv) > 4 else 1
    w = int(sys.argv[5]) if len(sys.argv) > 5 else 8
    os.makedirs(D + "/red", exist_ok=True); F = folders(D); print(len(F), "folders in the log", flush=True)
    J = [(n, f, D) for n, f in F[a:b:step]]; t0 = time.time(); n = 0
    with cf.ProcessPoolExecutor(w, mp_context=mp.get_context("spawn"), initializer=init, initargs=(D,)) as e, open(D + "/reduce_stats.jsonl", "a") as o:
        for f in cf.as_completed([e.submit(one, j) for j in J]):
            n += 1; r = f.result()
            if r: o.write(json.dumps(r) + "\n"); o.flush()
            if n % 10 == 0 or len(J) < 40: print(n, len(J), f"{time.time()-t0:.0f} s", r, flush=True)
if __name__ == "__main__": main()
