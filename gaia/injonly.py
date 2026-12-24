"""Synthetic rows alone as folder files, their pairs, and the local magnitude limits of the real pairs applied to them.
usage: injonly.py DIR INJECTION NAME   -> DIR/NAMEred, DIR/NAMEpairs. Then link.py with NAMEpairs, growlinks.py with IDX = idx+NAMEidx (index.py DIR NAMEred NAMEidx)"""
import sys, os, glob, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pairs as P
def main(D, inj, name):
    import healpy as hp
    z = np.load(inj); tid = z["tid"]; f = ((tid >> 17)*2.048e-4//86400*4).astype(int); o = np.argsort(tid); tid = tid[o]
    rev = (tid >> 17)*2.048e-4/21600; F = sorted(glob.glob(f"{D}/red/rev?????.npz")); num = np.array([int(x[-9:-4]) for x in F]); os.makedirs(f"{D}/{name}red", exist_ok=True)
    k = np.searchsorted(num, rev, side="right")-1; ok = (k >= 0) & (rev < num[np.maximum(k, 0)]+4)
    for i in range(len(num)):
        q = o[ok & (k == i)]; np.savez(f"{D}/{name}red/rev{num[i]:05d}.npz", **{c: z[c][q] for c in ("tid", "ra", "dec", "g")})
    os.system(f"rm -rf {D}/{name}pairs"); P.main(D, 2, 0.0, name+"pairs", name+"red"); n = m = 0
    for i in num:
        a, b = f"{D}/{name}pairs/rev{i:05d}.npz", f"{D}/pairs/rev{i:05d}.npz"; x = dict(np.load(a)); n += len(x["a"])
        if len(x["a"]) == 0 or not os.path.exists(b): m += len(x["a"]); continue
        y = np.load(b); lim = dict(zip(y["capcell"].tolist(), y["caplim"].tolist())); px = hp.ang2pix(64, x["ra"][:, 0].astype(float), x["dec"][:, 0].astype(float), nest=True, lonlat=True)
        k = x["g"].min(1) > np.array([lim.get(int(p), -1) for p in px]); m += k.sum(); np.savez(a, **{c: (v[k] if c in ("a", "b", "ra", "dec", "g") else v) for c, v in x.items()})
    print("synthetic pairs", n, "within the local limits", m)
if __name__ == "__main__": main(*sys.argv[1:4])
