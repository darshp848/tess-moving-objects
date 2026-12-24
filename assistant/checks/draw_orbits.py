"""Simple pictures: orbit seen from above plus a close-up with every night, one file per object, and the telescope snapshots of signal 3."""
import json
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from PIL import Image
INK, INK2, GRID = '#191919', '#666666', '#d9d9d9'
COL = {'DECam': '#257de0', 'Pan-STARRS': '#f47230', 'SDSS': '#00b894', 'TESS': '#ec4647'}; MRK = {'DECam': 'o', 'Pan-STARRS': 's', 'SDSS': 'D', 'TESS': '^'}
WHERE = {'DECam': 'DECam (Chile)', 'Pan-STARRS': 'Pan-STARRS (Hawaii)', 'SDSS': 'SDSS (New Mexico)', 'TESS': 'TESS (space)'}
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10.5, 'text.color': INK, 'axes.edgecolor': GRID, 'axes.labelcolor': INK2, 'xtick.color': INK2, 'ytick.color': INK2})
D = json.load(open('orbit_data.json')); MON = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
def draw(key, out, title, sub, lim, zoom, side, foot, weak=(), dashed=False, step=5, top=(), bar=(.05, .05), names=None):
    o = D[key]; C = np.array(o['curve']); N = o['nights']; P = np.array([n['xyz'] for n in N])
    f, (a, b) = plt.subplots(1, 2, figsize=(13, 7.2), dpi=130); f.subplots_adjust(left=.03, right=.975, top=.835, bottom=.15, wspace=.09)
    f.text(.03, .945, title, fontsize=17, fontweight='bold'); f.text(.03, .895, sub, fontsize=11.5, color=INK2)
    th = np.linspace(0, 2 * np.pi, 400); ls = (0, (5, 3)) if dashed else '-'
    for nm, r, ang in (('Jupiter', 5.2, 90), ('Saturn', 9.58, 90), ('Uranus', 19.2, 90), ('Neptune', 30.1, 90)):
        a.plot(r * np.cos(th), r * np.sin(th), color='#bdbdbd', lw=1); a.text(0, r if nm in top else -r, nm, fontsize=9, color=INK2, ha='center', va='center', bbox=dict(fc='white', ec='none', pad=.8))
    a.plot(0, 0, 'o', ms=8, color='#f2a600', mec='white', mew=1); a.text(.8, .9, 'Sun', fontsize=9, color=INK2)
    a.plot(C[:, 0], C[:, 1], color=INK, lw=1.8, ls=ls); b.plot(C[:, 0], C[:, 1], color=INK, lw=1.8, ls=ls)
    for i, n in enumerate(N):
        for ax, ms in ((a, 6), (b, 10)):
            w = n['date'] in weak; ax.plot(*P[i][:2], MRK[n['by']], ms=ms, mfc='white' if w else COL[n['by']], mec=COL[n['by']] if w else 'white', mew=1.6 if w else 1.1, zorder=5)
    a.set_xlim(-lim, lim); a.set_ylim(-lim, lim); x0, x1, y0, y1 = zoom; b.set_xlim(x0, x1); b.set_ylim(y0, y1)
    a.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, ec=INK2, lw=1, ls=':', zorder=6))
    for ax in (a, b): ax.set_aspect('equal'); ax.set_xticks([]); ax.set_yticks([])
    a.set_title('Whole view, looking down on the solar system', fontsize=11.5, loc='left', color=INK); b.set_title('Close-up of the dotted box' + ('' if names else ': each mark is one night'), fontsize=11.5, loc='left', color=INK)
    v = P[-1][:2] - P[[i for i, n in enumerate(N) if n['date'][:4] != N[-1]['date'][:4]][-1]][:2]; v = v / np.linalg.norm(v); q = np.array([-v[1], v[0]]); q = q if q[0] * side < 0 else -q; e = P[-1][:2] + q * (y1 - y0) * .05
    b.annotate('', xy=e + v * (y1 - y0) * .05, xytext=e - v * (y1 - y0) * .05, arrowprops=dict(arrowstyle='-|>', color=INK, lw=1.6)); b.text(*(e + q * (y1 - y0) * .03), 'moving\nthis way', fontsize=9, color=INK2, ha='right' if side > 0 else 'left', va='center')
    G = {}
    for i, n in enumerate(N): G.setdefault(n['date'][:4], []).append(i)
    w = x1 - x0; h = y1 - y0; Y = np.array([P[g][:, 1].mean() for g in G.values()]); need = h * .062; order = np.argsort(Y); T = Y.copy()                       # spread labels that would touch
    for _ in range(400):
        for p, q in zip(order[:-1], order[1:]):
            gap = T[q] - T[p]
            if gap < need: T[p] -= (need - gap) / 2; T[q] += (need - gap) / 2
    for (yr, g), t in zip(G.items(), T):
        x, y = P[g][:, 0].mean(), P[g][:, 1].mean(); lx = x + side * w * .11; d = ', '.join(f"{int(N[i]['date'][8:])} {MON[int(N[i]['date'][5:7]) - 1]}" for i in g)
        b.plot([x + side * w * .018, lx - side * w * .008], [y, t], color='#a8a8a8', lw=.9, zorder=1); b.text(lx, t, names[yr] if names else f'{yr}: {d}', fontsize=10, ha='left' if side > 0 else 'right', va='center')
    bx = x0 + w * bar[0]; by = y0 + h * bar[1]; b.plot([bx, bx + step], [by, by], color=INK, lw=2); b.text(bx, by + h * .015, f'{step} × Earth–Sun distance' if step > 1 else 'Earth–Sun distance', fontsize=9, color=INK2, ha='left', va='bottom')
    H = [plt.Line2D([], [], ls='', marker=MRK[k], ms=9, mfc=COL[k], mec='white', label=WHERE[k]) for k in dict.fromkeys(n['by'] for n in N) if not all(n['date'] in weak for n in N if n['by'] == k)]
    if weak: H.append(plt.Line2D([], [], ls='', marker='o', ms=9, mfc='white', mec=COL['DECam'], mew=1.6, label='DECam (Chile): weak, may not be the object'))
    H.append(plt.Line2D([], [], color=INK, lw=1.8, ls=ls, label='Rough path' if dashed else 'Estimated orbit')); f.legend(handles=H, loc='lower left', bbox_to_anchor=(.022, .075), ncol=len(H), frameon=False, fontsize=10.5, handletextpad=.5, columnspacing=1.8)
    f.text(.03, .028, foot, fontsize=9.3, color=INK2, va='bottom', linespacing=1.45); f.savefig(out, facecolor='white'); plt.close(f); print(out)
COMMON = 'Telescopes measure only the direction; the distance comes from the orbit fit. Planet circles are average distances. An AI made this and no astronomer has checked it.'
draw('signal 3', 'orbit_signal3.png', 'Signal 3: one orbit, 14 nights from 2004 to 2024', 'About 42 times as far from the Sun as Earth, beyond Neptune. One lap takes roughly 308 years; the orbit is tilted 28° to the planets.', 58, (-46.5, -20, -13, 14), 1, 'Not drawn: the TESS signal that led to it, because it is a sum over weeks of images and not one night.\n' + COMMON)
draw('Sector 17 object', 'orbit_sector17.png', 'Sector 17 object: one orbit, 13 nights from 2009 to 2024', 'About 25 times as far from the Sun as Earth in late 2024, and moving outward. One lap takes roughly 191 years; the orbit is tilted 39° to the planets.', 48, (13, 34, -7.5, 17), 1, 'Not drawn: the TESS signals and nights where it shows only after adding images together. Still being reviewed.\n' + COMMON, top=('Jupiter', 'Saturn', 'Uranus'), bar=(.04, .62))
draw('Sector 11 signal', 'orbit_sector11.png', 'Sector 11 signal: NOT confirmed, rough path only', 'About 17 to 19 times as far from the Sun as Earth, moving the opposite way to the planets, if both TESS signals are one real object.', 34, (-20, -5, -15.5, 1), 1, 'The path rests on two TESS signals, each a sum of about four weeks of images. The hollow night is where the path puts it, not a clear sighting. Fable is still checking it.\n' + COMMON, weak=('2018-05-23',), dashed=True, step=1, names={'2018': '23 May 2018, weak', '2019': 'May 2019, TESS Sector 11', '2021': 'April 2021, TESS Sector 37'})
# telescope snapshots of signal 3
S = Image.open('peak3_stamps.png').convert('RGB'); Q = Image.open('peak3_nights.png').convert('RGB'); new = [('16 Mar 2017', 0, 0), ('29 Mar 2017', 2, 0), ('22 May 2017', 3, 0), ('14 Feb 2018', 4, 0), ('14 Mar 2018', 5, 0), ('20 Feb 2021', 1, 1), ('1 Jun 2021', 2, 1), ('1 Apr 2024', 4, 1)]
a = np.asarray(Q.convert('L')).astype(int); r = [y for y in range(a.shape[0]) if (a[y] < 60).sum() > 700]; c = [x for x in range(a.shape[1]) if (a[:, x] < 60).sum() > 350]; print('old picture frame rows', r, 'cols', c)
def edges(v): return [v[0]] + [q for p, q in zip(v[:-1], v[1:]) if q - p > 3]
R, K = edges(r), edges(c); old = [('15 Dec 2004', 0, 0), ('21 Feb 2010', 1, 0), ('25 Mar 2011', 2, 0), ('14 Mar 2012', 3, 0), ('1 Apr 2012', 0, 1), ('5 May 2014', 1, 1)]
f, A = plt.subplots(2, 7, figsize=(13, 4.9), dpi=130); f.subplots_adjust(left=.02, right=.98, top=.79, bottom=.1, wspace=.06, hspace=.26); A = A.ravel()
for ax, (d, i, j) in zip(A, old): im = Q.crop((K[2 * i] + 2, R[2 * j] + 2, K[2 * i + 1] - 1, R[2 * j + 1] - 1)); m = im.size[0] * (1 - 13.4 / 24) / 2; ax.imshow(im.crop((int(m), int(m), int(im.size[0] - m), int(im.size[1] - m))), interpolation='nearest'); ax.set_title(d, fontsize=10.5)
X0, Y0 = (12, 207, 402, 597, 792, 987), (31, 237)
for ax, (d, i, j) in zip(A[6:], new): ax.imshow(S.crop((X0[i] + 10, Y0[j] + 10, X0[i] + 174, Y0[j] + 174)), interpolation='nearest'); ax.set_title(d, fontsize=10.5)
for ax in A: ax.set_xticks([]); ax.set_yticks([])
f.text(.02, .925, 'Signal 3 in the real telescope images, one per night', fontsize=16, fontweight='bold'); f.text(.02, .868, 'Dark means bright. Blue circle or blue cross: where the orbit says it should be. Red circle: where it was measured.', fontsize=11, color=INK2)
f.text(.02, .025, 'Each square is about 13 arcseconds wide, 1/130 of the width of the full Moon. 2004: SDSS. 2010 to 2014: Pan-STARRS, several images of the night added up. 2017 to 2024: DECam, single images.', fontsize=9.3, color=INK2); f.savefig('signal3_snapshots.png', facecolor='white'); print('signal3_snapshots.png')
