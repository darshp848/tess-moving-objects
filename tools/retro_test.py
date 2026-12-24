"""How well does the TESS search grid (eastward bound orbits, 4.5 to 32 au, no radial speed) follow a backward (retrograde) object?
Two-body object, Earth on a circle, 27 days, sky offsets in pixels of 21 arcsec. For each true object: the best allowed path, its rms
offset, and the rough share of S/N kept, mean exp(-d^2 / 4 s^2) with s = 0.8 px. A check with forward objects must give about 0 px."""
import numpy as np
GM = 0.01720209895 ** 2; PX = 206265 / 21.; t = np.linspace(-13.5, 13.5, 28); S = .8
E = np.c_[np.cos(.01720209895 * t), np.sin(.01720209895 * t), 0 * t]           # opposition is +x at t = 0


def frame(lon, lat):
    l, b = np.radians([lon, lat]); n = np.array([np.cos(b) * np.cos(l), np.cos(b) * np.sin(l), np.sin(b)])
    e = np.array([-np.sin(l), np.cos(l), 0]); return n, e, np.cross(n, e)


def track(n, e, q, d, V):
    P = E[14 - 1:15].mean(0) + d * n; r = np.linalg.norm(P); X = P + V * t[:, None] - .5 * GM * P / r ** 3 * t[:, None] ** 2 - E
    w = X @ n; return np.c_[X @ e / w, X @ q / w] * PX, r


def best(T, n, e, q):
    """Smallest rms offset over distances and allowed transverse velocities (half disc: eastward, up to sqrt(1.6 GM / r))."""
    out = (9e9, 0, 0)
    for d in np.geomspace(4.5, 32, 90):
        T0, r = track(n, e, q, d, np.zeros(3)); vm = np.sqrt(1.6 * GM / r); g = np.linspace(-1, 1, 61) * vm
        a, b = [z.ravel() for z in np.meshgrid(g, g)]; ok = (a * a + b * b <= vm ** 2) & (a > 0); a, b = a[ok], b[ok]
        D = T - T0; D = D - D.mean(0); s = t - t.mean(); k = PX / d                       # leftover minus v * t / d
        c = ((D ** 2).sum() - 2 * k * (a * (s @ D[:, 0]) + b * (s @ D[:, 1])) + k * k * (a * a + b * b) * (s @ s)) / len(t)
        i = np.argmin(c); rms = np.sqrt(max(c[i], 0))
        if rms < out[0]:
            R = D - k * np.outer(s, [a[i], b[i]]); out = (rms, d, np.exp(-(R ** 2).sum(1) / (4 * S * S)).mean())
    return out


rate = lambda T: np.hypot(*[np.polyfit(t, T[:, k], 1)[0] for k in (0, 1)])
print('kind      place(lon from opposition, lat)  r au   px/day   best offset px   at au   S/N kept')
for kind, sg in (('forward', 1), ('backward', -1)):
    for lon, lat in ((0, 6), (0, 18), (10, 18), (0, 40)):
        n, e, q = frame(lon, lat)
        for d in (8, 12, 14, 17, 21):
            r = np.linalg.norm(E[13:15].mean(0) + d * n); T, r = track(n, e, q, d, sg * np.sqrt(GM / r) * e); v = rate(T); m = best(T, n, e, q)
            print(f'{kind:9s} {lon:4d} {lat:4d} {r:28.1f} {v:8.1f} {m[0]:12.2f} {m[1]:12.1f} {m[2]:9.2f}' + ('   (outside 5.6 to 18.4)' if not 5.6 <= v <= 18.4 else ''))
