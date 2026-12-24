"""Detection cuts applied to refined peaks. Thresholds are fixed in PROTOCOL.md."""
import numpy as np
THR = 7.5


def stats(h):
    s = np.array(h['seg']); w = np.array(h['segd']); W = max(w.sum(), 1e-3); z = h['z']
    n = s * np.sqrt(w); ok = w > .03 * W
    e = z * np.sqrt(w / W); chi = float((((s - e) ** 2)[ok]).sum() / (1 + .02 * z * z / 8)); dof = int(ok.sum()) - 1
    k = int(np.argmax(np.where(ok, s, -99))); rest = float((n.sum() - n[k]) / np.sqrt(max(W - w[k], 1e-3)))
    half = [float(n[a].sum() / np.sqrt(max(w[a].sum(), 1e-3))) for a in (slice(0, 4), slice(4, 8))]
    return dict(chi=chi, dof=dof, nseg=int(ok.sum()), rest=rest, npos=int((s[ok] > 0).sum()), half=half)


def good(h, thr=None, chi=3.5, rest=.65, nseg=4):
    q = stats(h)
    return (thr is None or h['z'] >= thr) and q['nseg'] >= nseg and q['chi'] <= chi * q['dof'] + 4 and q['rest'] >= rest * h['z'] and q['npos'] >= q['nseg'] - 1
