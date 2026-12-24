"""Detection cuts applied to refined peaks. Thresholds are fixed in PROTOCOL.md."""
import numpy as np
THR = 7.5


def stats(h):
    s = np.array(h['seg']); w = np.array(h['segd']); W = max(w.sum(), 1e-3); z = h['z0loc'] if 'z0loc' in h else h['z']
    n = s * np.sqrt(w); ok = w > .03 * W; any_ = w > .5                    # segments with little weight count in the chi-square too
    e = z * np.sqrt(w / W); chi = float((((s - e) ** 2)[any_]).sum() / (1 + .02 * z * z / 8)); dof = max(int(any_.sum()) - 1, 1)
    rest = float(min((n.sum() - n[k]) / np.sqrt(max(W - w[k], 1e-3)) for k in range(len(n))))
    half = [float(n[a].sum() / np.sqrt(max(w[a].sum(), 1e-3))) for a in (slice(0, 4), slice(4, 8))]
    return dict(chi=chi, dof=dof, nseg=int(ok.sum()), rest=rest, npos=int((s[ok] > 0).sum()), half=half)


def good(h, thr=None, chi=3.5, rest=.65, nseg=4, mode='fast'):
    q = stats(h); z = h['z0loc'] if 'z0loc' in h else h['z']; lim = chi * q['dof'] + 4
    if mode == 'slow':      # slow objects sit on few pixels: allow each segment a 30% model error
        s = np.array(h['seg']); w = np.array(h['segd']); e = z * np.sqrt(w / max(w.sum(), 1e-3)); c = float(((s - e) ** 2 / (1 + (.3 * e) ** 2))[w > .5].sum())
    else: c = q['chi']; lim *= 1 if z < 25 else 10
    return (thr is None or h['z'] >= thr) and q['nseg'] >= nseg and c <= lim and q['rest'] >= rest * z and q['npos'] >= q['nseg'] - 1
