"""Sum of all control skies. usage (in the work folder): ctlsum.py"""
import sys, os, glob, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import judge as J
W = {'A180': 10, 'B180': 12, 'B60': 6, 'B300': 6, 'B120': 6, 'B240': 6, 'C180': 10, 'C60': 10, 'C300': 10, 'C120': 10, 'C240': 10}
D = {'A180': 'ph180/tracks'} | {f'B{p}': f'B/gaia_tracks/B/ph{p}' for p in (180, 60, 300, 120, 240)} | {f'C{p}': f'C/gaia_tracks/C/ph{p}' for p in (180, 60, 300, 120, 240)}
tl = nf = v5 = p6 = 0; S = []; ns = sum(W.values())/32
for k, d in D.items():
    F = glob.glob(d+'/tracks_*.npz'); assert len(F) >= W[k], (k, len(F)); tl += sum(len(np.load(f)['n']) for f in F); z = np.load(f'final/ctl{k}.npz', allow_pickle=True)['obj']; q = np.load(f'final/ctl{k}.vs.npy'); nf += len(z)
    for r, s in zip(z, q):
        c = r['chi']/(2*len(r['tid'])-6); p6 += all(J.rules(r).values()) and s >= 25
        if r['vis'][-1]+1 >= 5: v5 += 1; S.append((s, c < 1.8, len(r['tid']) >= 8, r['score']))
S = np.array(S); g = S[S[:, 1] == 1]; print('windows', sum(W.values()), 'skies %.2f' % ns, '| links', tl, 'followed', nf, 'with 5+ visits', v5, '| chi2 ok', len(g), 'and 8 rows', int((g[:, 2] == 1).sum()), '| pass all rules', p6)
print('best score by visits', S[:, 0].max().round(1), 'with chi2 ok', g[:, 0].max().round(1), '| best score by rows', S[:, 3].max().round(1), 'with chi2 ok', g[:, 3].max().round(1), '| chi2 ok, by visits over 8 10 12 14 16:', [int((g[:, 0] > x).sum()) for x in (8, 10, 12, 14, 16)])
t = g[g[:, 0] > 8][:, 0]-8; print('mean excess over 8: %.2f' % t.mean(), '| model: chi2-ok links over 25 for each whole sky: %.3f' % (len(t)*np.exp(-17/t.mean())/ns))
