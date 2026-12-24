"""One table of all reduced detections, ordered by revolution (6 h) and sky cell, memory-mapped and shared by the
growth processes. usage: index.py DIR [RED] [IDX] [delete]   DIR/IDX/{tid,ra,dec,g,off}.npy; "delete" removes RED files"""
import sys, os, glob, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cells as L
from cells import N1, O1
NREV = 9110
def mark(mask, r, ra, dec):
    """Set the 1 degree cells within about 0.45 degree of the rows, for each revolution."""
    ra, dec = ra[::3].astype(float), dec[::3].astype(float); r = r[::3]; nb = mask.shape[1]
    for x in (-.45, 0, .45):
        for y in (-.45, 0, .45):
            d = np.clip(dec+y, -89.999, 89.999); j = (d+90).astype(int); a = (ra+x/np.maximum(.02, np.cos(np.radians(d)))) % 360; c = O1[j]+np.minimum(N1[j]-1, (a*N1[j]/360).astype(int))
            u = np.unique(r*nb*8+c); np.bitwise_or.at(mask.reshape(-1), u >> 3, (1 << (u & 7)).astype(np.uint8))
def shifted(D, idx, new, deg):
    """Control for real seeds with chance rows: the same table with every right ascension moved by deg."""
    import link; X = [np.memmap(f"{D}/{idx}/{k}.bin", t, "r") for k, t in (("tid", np.int64), ("ra", np.float32), ("dec", np.float32), ("g", np.int16))]; off = np.load(f"{D}/{idx}/off.npy")
    os.makedirs(f"{D}/{new}", exist_ok=True); fh = [open(f"{D}/{new}/{k}.bin", "wb") for k in ("tid", "ra", "dec", "g")]; mask = np.zeros((NREV, O1[-1]//8+1), np.uint8)
    for r in np.flatnonzero(np.diff(off)):
        a, b = off[r], off[r+1]; ra = ((X[1][a:b].astype(float)+deg) % 360).astype(np.float32); dec = np.array(X[2][a:b]); o = np.argsort(L.cells(ra.astype(float), dec.astype(float), L.NXC, L.OFC), kind="stable")
        mark(mask, np.full(b-a, r), ra, dec)
        for h, x in zip(fh, (X[0][a:b], ra, dec, X[3][a:b])): h.write(np.asarray(x)[o].tobytes())
    np.save(f"{D}/{new}/off.npy", off); np.save(f"{D}/{new}/mask.npy", mask)
def seedrows(D, seeds, idx, new):
    """Table with only the rows of the seeds, at their true places."""
    import link, glob; d = link.Det(D, 0, idx); T = np.unique(np.concatenate([np.load(f)[k] for f in glob.glob(seeds+"/seeds_*.npz") for k in ("a1", "b1", "a2", "b2")]))
    r = d.rows(T); r = r[r >= 0]; os.makedirs(f"{D}/{new}", exist_ok=True); rev = np.searchsorted(d.X[0][4], r, side="right")-1; o = np.argsort(r)
    for k, x in zip(("tid", "ra", "dec", "g"), d.X[0]): x[r[o]].tofile(f"{D}/{new}/{k}.bin")
    np.save(f"{D}/{new}/off.npy", np.searchsorted(r[o], d.X[0][4])); np.save(f"{D}/{new}/mask.npy", np.zeros((1, 1), np.uint8))
def main(D, red="red", idx="idx", delete=False):
    final, idx = idx, idx+".new"
    F = sorted(glob.glob(f"{D}/{red}/rev?????.npz")); os.makedirs(f"{D}/{idx}", exist_ok=True); cnt = np.zeros(NREV+1, np.int64)
    mask = np.zeros((NREV, O1[-1]//8+1), np.uint8); fh = {k: open(f"{D}/{idx}/{k}.bin", "wb") for k in ("tid", "ra", "dec", "g")}
    for f in F:
        z = np.load(f); tid, ra, dec, g = z["tid"], z["ra"], z["dec"], z["g"]
        if len(tid) == 0: continue
        r = ((tid >> 17)*204800)//21600000000000; num = int(f[-9:-4]); assert r.min() >= num-1 and r.max() < num+5
        r = np.clip(r, num, num+3); c = L.cells(ra.astype(float), dec.astype(float), L.NXC, L.OFC); o = np.argsort(r*L.NC+c, kind="stable")
        mark(mask, r, ra, dec); cnt[:-1] += np.bincount(r, minlength=NREV)
        for k, x in (("tid", tid.astype(np.int64)), ("ra", ra.astype(np.float32)), ("dec", dec.astype(np.float32)), ("g", g.astype(np.int16))): fh[k].write(x[o].tobytes())
        if delete: os.remove(f)
    for h in fh.values(): h.close()
    np.save(f"{D}/{idx}/mask.npy", mask); np.save(f"{D}/{idx}/off.npy", np.r_[0, np.cumsum(cnt[:-1])]); os.system(f"rm -rf {D}/{final}; mv {D}/{idx} {D}/{final}"); print("rows", cnt.sum(), "folders", len(F))
if __name__ == "__main__": main(*sys.argv[1:4], *([sys.argv[4] == "delete"] if len(sys.argv) > 4 else []))
