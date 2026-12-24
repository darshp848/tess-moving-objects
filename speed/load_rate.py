"""Mean CPU share, MB/s and CPU seconds per frame while a log shows 'frames' lines.  python load_rate.py LOG MON"""
import re, sys, numpy as np
M = np.genfromtxt(sys.argv[2], delimiter=',', invalid_raise=False); a = [(int(m[1]), int(m[2])) for l in open(sys.argv[1]) if (m := re.match(r'(\d{10}) .*frames (\d+)/', l))]
(t0, n0), (t1, n1) = a[0], a[-1]; k = (M[:, 0] > t0) & (M[:, 0] <= t1); q = M[k]; print(f'{n1-n0} frames in {t1-t0} s, cpu {q[:,1].mean():.2f}, {q[:,3].mean():.0f} MB/s, CPU seconds per frame {q[:,1].mean()*4*(t1-t0)/(n1-n0):.3f}')
