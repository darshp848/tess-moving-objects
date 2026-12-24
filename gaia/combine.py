"""Join the outputs of several extend.py runs; an object seen in more than one keeps the version with most rows.
usage: combine.py OUT.npz IN1.npz IN2.npz ..."""
import sys, numpy as np
R = [r for f in sys.argv[2:] for r in np.load(f, allow_pickle=True)["obj"]]; R.sort(key=lambda r: (-len(r["tid"]), r["chi"])); own = set(); keep = []
for r in R:
    if sum(int(x) in own for x in r["tid"]) >= 0.5*len(r["tid"]): continue
    keep.append(r); own.update(int(x) for x in r["tid"])
np.savez(sys.argv[1], obj=np.array(keep, dtype=object)); print(len(R), "in,", len(keep), "kept")
