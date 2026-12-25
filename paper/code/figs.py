"""The four figures of the paper. Usage: figs.py [1 2 3 4]. Reads the fit, the tables in paper/data and the cut-out pictures."""
import csv, json, os, sys
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; OUT = P + 'figs/'; H = os.path.dirname(os.path.abspath(__file__)) + '/'
BLUE, ORANGE, AQUA, YELLOW, INK, INK2, GRID = '#257de0', '#f47230', '#00b894', '#f2a600', '#191919', '#666666', '#dddddd'
plt.rcParams.update({'font.family': 'serif', 'font.serif': ['STIXGeneral', 'DejaVu Serif'], 'mathtext.fontset': 'stix', 'font.size': 8, 'axes.edgecolor': INK2, 'axes.labelcolor': INK, 'xtick.color': INK2,
                     'ytick.color': INK2, 'axes.linewidth': .6, 'xtick.major.width': .6, 'ytick.major.width': .6, 'legend.frameon': False, 'legend.fontsize': 7, 'pdf.fonttype': 42, 'savefig.dpi': 300})
fit = json.load(open(H + 'orbits_fit.json')); OBJ = sorted(fit, key=lambda k: int(k[1:])); best = json.load(open(H + 'tess_best.json'))
CENT = ('A14', 'A24')


def tag(ax, s): ax.text(.02, .97, s, transform=ax.transAxes, va='top', ha='left', fontsize=8, color=INK, fontweight='bold')


def ellipse(o, n=2000):
    i, om, w = np.deg2rad([o['i'], o['node'], o['peri']]); E = np.linspace(0, 2 * np.pi, n); a, e = o['a'], o['e']
    x, y = a * (np.cos(E) - e), a * np.sqrt(1 - e * e) * np.sin(E); co, so, cw, sw, ci, si = np.cos(om), np.sin(om), np.cos(w), np.sin(w), np.cos(i), np.sin(i)
    return np.stack([(co * cw - so * sw * ci) * x + (-co * sw - so * cw * ci) * y, (so * cw + co * sw * ci) * x + (-so * sw + co * cw * ci) * y, sw * si * x + cw * si * y])


def place(o):
    M = np.deg2rad(o['M']); E = M
    for _ in range(200): E = E - (E - o['e'] * np.sin(E) - M) / (1 - o['e'] * np.cos(E))
    q = ellipse(o, 2); i, om, w = np.deg2rad([o['i'], o['node'], o['peri']]); a, e = o['a'], o['e']; x, y = a * (np.cos(E) - e), a * np.sqrt(1 - e * e) * np.sin(E)
    co, so, cw, sw, ci, si = np.cos(om), np.sin(om), np.cos(w), np.sin(w), np.cos(i), np.sin(i)
    return np.array([(co * cw - so * sw * ci) * x + (-co * sw - so * cw * ci) * y, (so * cw + co * sw * ci) * x + (-so * sw + co * cw * ci) * y, sw * si * x + cw * si * y])


def fig1():
    f, (a, b) = plt.subplots(2, 1, figsize=(3.4, 5.3), gridspec_kw=dict(height_ratios=[1, .52], hspace=.22)); L = 72
    for r, n in ((5.2, 'Jupiter'), (9.55, None), (19.2, None), (30.07, 'Neptune')):
        t = np.linspace(0, 2 * np.pi, 400); a.plot(r * np.cos(t), r * np.sin(t), color='#bbbbbb', lw=.6, zorder=1); b.plot([-r, r], [0, 0], color='#bbbbbb', lw=.6, zorder=1)
    off = dict.fromkeys(OBJ, (4, 3)) | {'A19': (-17, -2), 'A5': (4, 2), 'A35': (5, -4), 'A24': (4, 3)}
    offb = dict.fromkeys(OBJ, (4, 3)) | {'A35': (4, -8), 'A24': (-15, 3), 'A5': (-13, -3), 'A32': (-17, 0), 'A19': (3, -8), 'A14': (4, 2)}
    for k in OBJ:
        q = ellipse(fit[k], 6000); c = ORANGE if k in CENT else (AQUA if k == 'A19' else BLUE); p = place(fit[k])
        for ax, u, v, o in ((a, 0, 1, off), (b, 0, 2, offb)):
            ax.plot(q[u], q[v], color=c, lw=.7, alpha=.75, zorder=2); ax.plot(p[u], p[v], 'o', color=c, ms=3.6, mec='white', mew=.5, zorder=4)
            ax.annotate(k, (p[u], p[v]), xytext=o[k], textcoords='offset points', fontsize=6.5, color=INK, zorder=5)
    a.plot(0, 0, '+', color=INK, ms=5); b.plot(0, 0, '+', color=INK, ms=5)
    a.set(xlim=(-L, L), ylim=(-L, L), ylabel='ecliptic $y$ (au)', aspect='equal'); b.set(xlim=(-L, L), ylim=(-L * .52, L * .52), xlabel='ecliptic $x$ (au)', ylabel='ecliptic $z$ (au)', aspect='equal')
    a.text(0, -31, 'Neptune', fontsize=6, color=INK2, ha='center', va='top')
    h = [plt.Line2D([], [], color=c, lw=1.2, marker='o', ms=3.6, mec='white', mew=.5, label=l) for c, l in ((BLUE, 'beyond Neptune, or crossing its orbit'), (ORANGE, 'Centaur'), (AQUA, 'retrograde'))]
    a.legend(handles=h, loc='lower center', bbox_to_anchor=(.5, 1.0), ncol=3, handlelength=1.6, columnspacing=1.0, handletextpad=.4); tag(a, '(a)'); tag(b, '(b)')
    f.savefig(OUT + 'fig1_orbits.pdf', bbox_inches='tight'); f.savefig(OUT + 'fig1_orbits.png', bbox_inches='tight', dpi=170)


CUT = {'A1': ('a1_20210220', 'DECam 2021-02-20 i'), 'A2': ('a2_20181013', 'DECam 2018-10-13 r'), 'A5': ('a5_20200317', 'DECam 2020-03-17'), 'A11': ('a11_20181103', 'DECam 2018-11-03'), 'A13': ('a13_20171123', 'CFHT 2017-11-23 r'),
       'A14': ('a14_20181214', 'Bok 2018-12-14'), 'A19': ('a19_20180312', 'DECam 2018-03-12'), 'A24': ('a24_20230717', 'DECam 2023-07-17 r'), 'A27': ('a27_20161002', 'DECam 2016-10-02'),
       'A32': ('a32_20210301', 'DECam 2021-03-01 i'), 'A35': ('a35_20230717', 'DECam 2023-07-17 r'), 'A36': ('a36_20170721', 'DECam 2017-07-21 g')}


def fig2():
    f, ax = plt.subplots(3, 8, figsize=(7.1, 3.35), gridspec_kw=dict(wspace=.05, hspace=.36))
    for n, k in enumerate(OBJ):
        t, g = ax[n // 4, 2 * (n % 4)], ax[n // 4, 2 * (n % 4) + 1]; b = best[k]; p = H + f'tess/{k}_full.png'
        if b['rank']:
            q = np.asarray(Image.open(p).convert('L'))[30:165, :140] < 250; y = np.where(q.mean(1) > .55)[0]; x = np.where(q[y[0]:y[-1]].mean(0) > .7)[0]
            t.imshow(np.asarray(Image.open(p))[30 + y[0] + 1:30 + y[-1], x[0] + 1:x[-1]], interpolation='nearest', aspect='auto')
        else: t.set_facecolor('#f3f3f3'); t.text(.5, .5, 'no stamp\nsaved', ha='center', va='center', transform=t.transAxes, fontsize=6, color=INK2)
        g.imshow(np.asarray(Image.open(H + f'cut/{CUT[k][0]}.webp').convert('RGB'))); s = g.images[0].get_array().shape[0]
        for u in ((-.16, -.06), (.06, .16)):
            g.plot([s / 2 + s * u[0], s / 2 + s * u[1]], [s / 2] * 2, color=ORANGE, lw=.8); g.plot([s / 2] * 2, [s / 2 + s * u[0], s / 2 + s * u[1]], color=ORANGE, lw=.8)
        g.set(xlim=(0, s), ylim=(s, 0))
        for x in (t, g): x.set_box_aspect(1); x.set_xticks([]); x.set_yticks([]); [v.set_linewidth(.4) for v in x.spines.values()]
        t.set_title(f"{k}   S{b['sector']}", fontsize=6.6, pad=2, loc='left', color=INK, fontweight='bold'); g.set_title(CUT[k][1], fontsize=5.2, pad=2, loc='right', color=INK2)
        t.text(.04, .04, f"z = {b['z']:.1f}", transform=t.transAxes, fontsize=5.8, color='white' if b['rank'] else INK2, va='bottom')
        q = ax[n // 4, 2 * (n % 4)].get_position(); d = .006 * (n % 4) - .009
        for x in (t, g): r = x.get_position(); x.set_position([r.x0 + d, r.y0, r.width, r.height])
    f.savefig(OUT + 'fig2_detections.pdf', bbox_inches='tight'); f.savefig(OUT + 'fig2_detections.png', bbox_inches='tight', dpi=200)


def wilson(k, n):
    if not n: return np.nan, np.nan
    p = k / n; d = 1 + 1 / n; c = (p + .5 / n) / d; h = np.sqrt(p * (1 - p) / n + .25 / n ** 2) / d; return c - h, c + h


def fig3():
    from astropy.coordinates import SkyCoord; import astropy.units as u
    from matplotlib.patches import Rectangle
    f, ax = plt.subplots(2, 2, figsize=(7.1, 5.3), gridspec_kw=dict(hspace=.5, wspace=.24)); a, b, c, d = ax.ravel()
    F = [r for r in csv.DictReader(open(P + 'data/fields.csv', encoding='utf-8')) if r['ecl_lon']]; hs = []
    for sets, col, lab, fill in ((('survey',), BLUE, 'survey', 1), (('survey-p',), YELLOW, 'added', 1), (('test', 'second look'), INK2, 'test and second look', 0)):
        q = [r for r in F if r['set'] in sets]
        for r in q:
            lo, la = float(r['ecl_lon']), float(r['ecl_lat']); w = 12 / np.cos(np.deg2rad(la))
            for s in (-360, 0, 360): a.add_patch(Rectangle((lo - w / 2 + s, la - 6), w, 12, fc=col if fill else 'none', ec='none' if fill else col, alpha=.22 if fill else .8, lw=.5, zorder=1 if fill else 2))
        hs.append(Rectangle((0, 0), 1, 1, fc=col if fill else 'none', ec='none' if fill else col, alpha=.45 if fill else .9, lw=.6, label=f'{lab} ({len(q)})'))
    for k in OBJ:
        r = json.load(open(H + 'tess_radec.json'))[k]; e = SkyCoord(r[0] * u.deg, r[1] * u.deg).barycentricmeanecliptic; cc = ORANGE if k in CENT else INK
        a.plot(e.lon.deg, e.lat.deg, 'o', ms=3.4, color=cc, mec='white', mew=.4); a.annotate(k, (e.lon.deg, e.lat.deg), xytext=(3, 3), textcoords='offset points', fontsize=6, color=INK)
    a.axhline(0, color=INK2, lw=.6, ls=':'); a.set(xlim=(360, 0), ylim=(-50, 45), xlabel='ecliptic longitude (deg)', ylabel='ecliptic latitude (deg)'); a.legend(handles=hs, loc='lower center', bbox_to_anchor=(.5, 1.0), ncol=3, handlelength=1.1, columnspacing=1.0); tag(a, '(a)')
    K = list(csv.DictReader(open(P + 'data/known.csv', encoding='utf-8'))); ed = np.arange(18.5, 24.01, .5)
    for m, col, lab, dx in (('slow', BLUE, '1–6 pixels per day', -.03), ('fast', ORANGE, '6–18 pixels per day', .03)):
        X = []; Y = []; E = []; N = []
        for lo, hi in zip(ed[:-1], ed[1:]):
            q = [int(r['found']) for r in K if r['range'] == m and lo <= float(r['V']) < hi]
            if len(q) >= 3: X.append((lo + hi) / 2 + dx); Y.append(np.mean(q)); w = wilson(sum(q), len(q)); E.append((max(0, Y[-1] - w[0]), max(0, w[1] - Y[-1]))); N.append(len(q))
        b.errorbar(X, Y, np.array(E).T, fmt='o-', ms=4, lw=1.3, color=col, elinewidth=.7, label=lab, mec='white', mew=.5)
    b.axhline(.5, color=INK2, lw=.6, ls=':'); b.set(ylim=(-.03, 1.05), xlabel='$V$ of known objects (mag)', ylabel='fraction found'); b.legend(loc='lower left', bbox_to_anchor=(.02, .03)); b.text(.98, .97, '(b)', transform=b.transAxes, va='top', ha='right', fontweight='bold')
    C = list(csv.DictReader(open(P + 'data/counts.csv', encoding='utf-8')))
    for rg, col, lab in (('slow', BLUE, 'slow'), ('fast, under 14 px/day', ORANGE, 'fast, under 14 pixels/day')):
        q = [r for r in C if r['range'] == rg and float(r['z_min']) <= 11]; z = np.array([float(r['z_min']) for r in q]); fw = np.array([float(r['forward_not_matched']) for r in q]); rv = np.array([float(r['reversed']) for r in q])
        c.plot(z, fw, '-', color=col, lw=1.4, label=f'{lab}: unmatched'); c.plot(z, np.where(rv > 0, rv, np.nan), '--', color=col, lw=1.2, label=f'{lab}: time-reversed')
    c.axvline(7.5, color=INK2, lw=.6, ls=':'); c.set(yscale='log', ylim=(.8, 4000), xlabel='$z$ limit', ylabel='signals above the limit'); c.legend(loc='lower center', bbox_to_anchor=(.5, 1.0), ncol=2, fontsize=6.2, columnspacing=1.0, handlelength=1.8); c.text(7.45, .95, 'limit 7.5', fontsize=6.5, color=INK2, ha='right', va='bottom'); tag(c, '')
    c.text(.02, .03, '(c)', transform=c.transAxes, fontweight='bold')
    A = np.logspace(1, 2.6, 400)
    for q0, l in ((30.07, '$q=a_{\\rm N}$'), (15, '$q=15$ au')): d.plot(A[A > q0], 1 - q0 / A[A > q0], color='#bbbbbb', lw=.7);
    d.axvline(30.07, color='#bbbbbb', lw=.7, ls=':'); d.text(30.6, .985, 'Neptune', fontsize=6, color=INK2, va='top', rotation=90)
    d.text(115, .69, '$q = 30.1$ au', fontsize=6, color=INK2, rotation=24); d.text(98, .872, '$q = 15$ au', fontsize=6, color=INK2, rotation=17)
    offd = {'A24': (-4, -9), 'A36': (-17, -3), 'A35': (4, -7), 'A11': (4, -7), 'A5': (4, -5), 'A1': (4, 1), 'A14': (-17, 2)}
    for k in OBJ:
        o = fit[k]; cc = ORANGE if k in CENT else (AQUA if k == 'A19' else BLUE); d.plot(o['a'], o['e'], 'o', color=cc, ms=4.5, mec='white', mew=.5); d.annotate(k, (o['a'], o['e']), xytext=offd.get(k, (4, 2)), textcoords='offset points', fontsize=6.5, color=INK)
    d.set(xscale='log', xlim=(18, 330), ylim=(0, 1), xlabel='semimajor axis (au, barycentric)', ylabel='eccentricity'); d.set_xticks([20, 30, 50, 100, 200, 300]); d.set_xticklabels(['20', '30', '50', '100', '200', '300']); d.minorticks_off(); tag(d, '(d)')
    for x in (b, c): x.grid(color=GRID, lw=.4); x.set_axisbelow(True)
    for x in ax.ravel(): x.spines[['top', 'right']].set_visible(False)
    f.savefig(OUT + 'fig3_survey.pdf', bbox_inches='tight'); f.savefig(OUT + 'fig3_survey.png', bbox_inches='tight', dpi=170)


def fig4():
    R = list(csv.DictReader(open(H + 'residuals.csv', encoding='utf-8'))); L = list(csv.DictReader(open(H + 'loo.csv', encoding='utf-8')))
    f, (a, b) = plt.subplots(1, 2, figsize=(7.1, 2.5), gridspec_kw=dict(wspace=.28, width_ratios=[1.35, 1]))
    yr = np.array([float(r['time'][:4]) + (float(r['time'][5:7]) - .5) / 12 for r in R])
    for key, e, col, lab, m in (('dra', 'era', BLUE, 'R.A.', 'o'), ('ddec', 'edec', ORANGE, 'Decl.', 's')): a.plot(yr, [float(r[key]) / float(r[e]) for r in R], m, ms=2.8, color=col, mec='white', mew=.3, label=lab)
    for v in (-2, 2): a.axhline(v, color=INK2, lw=.6, ls=':')
    a.axhline(0, color=INK2, lw=.5); a.set(xlabel='year of the image', ylabel='residual / stated error', ylim=(-4, 4)); a.legend(loc='upper left', ncol=2, bbox_to_anchor=(.06, 1.02)); tag(a, '(a)')
    x = np.array([np.sqrt(float(r['chi2_2d'])) for r in L]); g = np.linspace(0, 4, 200); b.step(np.sort(x), np.arange(1, len(x) + 1) / len(x), where='post', color=BLUE, lw=1.4, label=f'{len(x)} left-out nights'); b.plot(g, 1 - np.exp(-g * g / 2), color=INK2, lw=.9, ls='--', label='expected for true errors')
    b.set(xlabel='distance from the prediction / its error', ylabel='cumulative fraction', xlim=(0, 4), ylim=(0, 1.02)); b.legend(loc='lower right'); tag(b, '(b)')
    for q in (a, b): q.spines[['top', 'right']].set_visible(False)
    f.savefig(OUT + 'fig4_residuals.pdf', bbox_inches='tight'); f.savefig(OUT + 'fig4_residuals.png', bbox_inches='tight', dpi=170); r = np.array([[float(q['dra']) / float(q['era']), float(q['ddec']) / float(q['edec'])] for q in R]); print('residual rms in sigma', np.sqrt((r ** 2).mean()), 'max', abs(r).max(), 'n', len(R), '| median', np.median([float(q['dist']) for q in L]), 'max', max(float(q['dist']) for q in L), 'over 3 sigma (2d)', (x > 3).sum())


if __name__ == '__main__':
    for n in sys.argv[1:] or '1234': globals()['fig' + n]()
