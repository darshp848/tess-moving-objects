"""Turn a peak of the lead's pipeline (one entry of peaks_*.json) into a straight-line track for link.py.

From the repository root:  python tools/c/from_peak.py FIELD_DIR MODE THRESHOLD > tracks.json
Forward peaks only. The path is the one the search summed; it is reduced to a line because distance and speed
trade off inside one sector. Errors are assumptions, not measured per peak: 6 arcsec and 1 arcsec/day.
"""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2])); sys.path.insert(0, str(Path(__file__).resolve().parent))
import ephem, link


def convert(F, h, sigma=(6.0, 1.0)):
    from search import geom
    T = geom.Tile(F.w, h["x"], h["y"], F.t, F.obs, F.tref)
    q = T.path(h["delta"], h["va"], h["vb"]) + [h["x"], h["y"]]
    s = F.w.all_pix2world(q, 0); u = link.unit(s[:, 0], s[:, 1])
    tb = F.t + 2457000.0                                          # barycentre, undone on the next line
    ts = tb - (ephem.tess(tb) * T.n).sum(1) / link.C
    m = len(ts) // 2; f = link.frame_at(s[m, 0], s[m, 1])
    y = link.plane(u, f)
    # line fit at NLINE equal steps, as link.py does for the model
    g = np.linspace(ts[0], ts[-1], link.NLINE); yg = np.stack([np.interp(g, ts, y[:, i]) for i in (0, 1)], 1)
    k = np.polyfit(g - g.mean(), yg, 1); w = f[2] + k[1] @ f[:2]; w /= np.linalg.norm(w)
    return dict(id=f"s{F.meta['sector']}-{F.meta['cam']}-{F.meta['ccd']}-{h['x']:.0f}-{h['y']:.0f}", sector=F.meta["sector"], z=round(h["z"], 2),
                line=dict(start=ts[0], stop=ts[-1], ra=float(np.degrees(np.arctan2(w[1], w[0])) % 360), dec=float(np.degrees(np.arcsin(w[2]))),
                          rate_ra=float(k[0][0] * link.AS), rate_dec=float(k[0][1] * link.AS), sigma_pos=sigma[0], sigma_rate=sigma[1]))


if __name__ == "__main__":
    from search import stack
    d, mode, thr = sys.argv[1], sys.argv[2], float(sys.argv[3])
    F = stack.Field(d, mode); P = json.load(open(Path(d) / f"peaks_{mode}_fwd.json"))
    print(json.dumps([convert(F, h) for t in P.values() for h in t["hits"] if h["z"] >= thr], indent=1))
