"""predict(): is the true later position inside the predicted cloud, and how large is the cloud?"""
import time, numpy as np, link, test_known as k
for n, a, b in [("2060", 42, 43), ("2060", 42, 70), ("54598", 19, 60), ("54598", 19, 86)]:
    x, y = k.pts(n, a, 5.), k.pts(n, b, 5.); m = y["points"][2]; t = time.time()
    P, d = link.predict(x, [m[0]], n=1500)
    c = np.cos(np.radians(m[2])); e = np.stack([(P[:, 0, 0] - m[1]) * c, P[:, 0, 1] - m[2]], 1)
    print(n, f"S{a} -> S{b}: {len(P)} orbits, distance range {d.min():.1f}-{d.max():.1f} au, nearest {np.hypot(*e.T).min():.3f} deg from the truth,",
          "cloud 16-84% width ra, dec:", np.round((np.percentile(e, 84, 0) - np.percentile(e, 16, 0)), 2), "deg", f"{time.time()-t:.0f} s", flush=True)
