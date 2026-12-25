"""Stamps of P4 in the DECam images of 2017, and the S/N map after the light of other dates is taken away. python survey-p/follow/picture.py"""
import sys, pickle
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[1])]
from follow import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
R = [q for q in json.load(open(out('P4r3') / 'result.json'))['images'] if q.get('hits')]; F, A = plt.subplots(2, len(R), figsize=(3 * len(R), 6.4), squeeze=False); g = np.arange(-15, 15.1, .3); X, Y = np.meshgrid(g, g); PL = {v['image']: v for v in json.load(open(out('P4r3') / 'places.json'))['places']}
for k, q in enumerate(R):
    h = q['hits'][0]; v = PL[q['image']]; m = fi.Img(v, v['ra'], v['dec'], 325.); r, d = h['ra'], h['dec']; x, y = m.w.all_world2pix(*fi.off(r, d, X, Y), 0); from scipy.ndimage import map_coordinates as mc
    A[0, k].imshow(mc(m.d, [y + m.dy, x + m.dx], order=1) / m.sd, vmin=-2, vmax=6, cmap='gray', origin='lower', extent=[-15, 15, -15, 15]); n = pickle.load(open(fi.W / 'nights' / f"P4r3_{q['image'].replace(' ', '_')}.pkl", 'rb')); s = n['step']
    i, j = [int(round((h[c] - n['X'][0, 0]) / s)) for c in 'EN']; w = int(15 / s); A[1, k].imshow(n['z'][j - w:j + w + 1, i - w:i + w + 1], vmin=-3, vmax=8, cmap='gray', origin='lower', extent=[-15, 15, -15, 15]); A[1, k].plot(-h['E'], -h['N'], 'r+', ms=9); A[0, k].set_title(f"{q['utc'][:16]} {q['filt']}\nS/N {h['sn']}, G {h['G']}", fontsize=9)
    for a in A[:, k]: a.invert_xaxis(); a.set_xticks([-10, 0, 10]); a.set_yticks([-10, 0, 10]); a.tick_params(labelsize=7)
A[0, 0].set_ylabel('image, arcsec (north up, east left)', fontsize=8); A[1, 0].set_ylabel('S/N, other dates taken away; + = place written before', fontsize=8); plt.tight_layout(); plt.savefig(out('P4r3') / 'P4_decam_2017.png', dpi=80)
