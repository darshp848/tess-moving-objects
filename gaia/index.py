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
def main(D, red="red", idx="idx", delete=False):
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
    np.save(f"{D}/{idx}/mask.npy", mask); np.save(f"{D}/{idx}/off.npy", np.r_[0, np.cumsum(cnt[:-1])]); print("rows", cnt.sum(), "folders", len(F))
if __name__ == "__main__": main(*sys.argv[1:4], *([sys.argv[4] == "delete"] if len(sys.argv) > 4 else []))
