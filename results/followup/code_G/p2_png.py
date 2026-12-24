"""Picture: each detection (top) and the same sky place in an image of another night (bottom). North up, East left only roughly (CCD axes). p2_png.py obs.json out.png"""
import sys, json, numpy as np, p2_lib as L
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.ndimage import gaussian_filter
g = sorted(json.load(open(sys.argv[1])), key=lambda o: o[0]); n = len(g); f, ax = plt.subplots(2, n, figsize=(1.9 * n, 4.2), squeeze=False); h = 38
def show(a, I, ra, de, t, col='k'):
    x, y = (np.array(I.w.all_world2pix(ra, de, 0)) - [I.x0, I.y0]).astype(float); s = gaussian_filter(I.s, .8); xi, yi = int(round(x)), int(round(y)); c = s[max(0, yi - h):yi + h + 1, max(0, xi - h):xi + h + 1]; d = I.pixnoise
    a.imshow(c, vmin=-1.5 * d, vmax=5 * d, cmap='gray_r', origin='lower'); a.plot(min(h, xi), min(h, yi), 'o', mfc='none', mec='r', ms=14, mew=.8); a.set_title(t, fontsize=7, color=col); a.set_xticks([]); a.set_yticks([])
for k, o in enumerate(g):
    im = o[4].split()[0]; Ls = L.lst(o[1], o[2]); me = [v for i, v in Ls.items() if L.same(i, im)][0]; I = L.Img(me[0], me[1], o[1], o[2], 60); show(ax[0, k], I, o[1], o[2], im[4:10] + ' ' + me[2] + '\n20 arcsec box', 'r')
    ot = [(i, v) for i, v in sorted(Ls.items()) if L.night(i) != L.night(im) and v[2] in (me[2], 'r', 'i', 'z')]; ot.sort(key=lambda q: (q[1][2] != me[2], q[0]))
    for i, v in ot:
        try: J = L.Img(v[0], v[1], o[1], o[2], 60)
        except Exception: continue
        if J.ok and J.at(o[1], o[2]) is not None: show(ax[1, k], J, o[1], o[2], 'same place\n' + i[4:10] + ' ' + v[2]); break
f.suptitle('S13 1-3 p2: DECam single exposures (Legacy Surveys viewer). Top: source at the measured place (red ring). Bottom: another night, same sky place.', fontsize=8); f.tight_layout(); f.savefig(sys.argv[2], dpi=90)
