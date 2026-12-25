#!/usr/bin/env python3
"""Stamps of the CFHT places: target image and other-night images side by side. Usage: cfht_stamps.py <pkl> <png>"""
import sys, pickle
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
st = pickle.load(open(sys.argv[1], 'rb'))
ids = list(st)
nc = max(len(v) for v in st.values())
fig, ax = plt.subplots(len(ids), nc, figsize=(2.0 * nc, 2.1 * len(ids)), squeeze=False)
for i, k in enumerate(ids):
    for j in range(nc):
        a = ax[i, j]; a.set_xticks([]); a.set_yticks([])
        if j >= len(st[k]):
            a.axis('off'); continue
        nm, cut = st[k][j]
        a.imshow(cut, origin='lower', cmap='gray_r', vmin=-2, vmax=6, interpolation='nearest')
        c = (cut.shape[0] - 1) / 2
        a.plot([c], [c], marker='o', ms=14, mfc='none', mec='r', mew=0.6)
        a.set_title(('%s target ' % k if j == 0 else '') + nm, fontsize=6)
fig.suptitle('12 arcsec stamps, pixel grid of each image (not rotated to north), centred on the measured source or the given place', fontsize=7)
fig.tight_layout()
fig.savefig(sys.argv[2], dpi=70)
