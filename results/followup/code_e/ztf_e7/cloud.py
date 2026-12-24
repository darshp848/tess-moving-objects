import sys; from e7 import *
for nm in sys.argv[1:]:
    F, h, Q, S = cloud(nm); o = Path(W + 'run/' + nm); o.mkdir(exist_ok=True); pickle.dump((h, S), open(o / 'orbit.pkl', 'wb')); e = S['el']
    K = min(json.load(open(R + 'part-c/s%04d_%d_%d' % FD.get(nm, (7, 1, 4)) + ('' if nm in FAST else '_slow') + '_known.json'))['fwd'], key=lambda k: np.hypot(k['x'] - h['x'], k['y'] - h['y']))['track']
    s = F.w.all_pix2world(Q, 0); print(nm, 'path ends', Q[[0, -1]].round(1).tolist(), 'saved', h['ends'], '; rebuilt minus saved sky path, arcsec', (np.c_[(s[:, 0] - K['ra']) * np.cos(np.radians(s[:, 1])), s[:, 1] - K['dec']] * 3600)[[0, 4, 8]].round(1).tolist(), 'drift px', orbit.drift(F.meta, h['x'], h['y'])[[0, -1]].round(2).tolist())
    (o / 'orbit.json').write_text(json.dumps(dict(hit=h, summary=S['summary']), default=float, indent=1)); print(json.dumps(S['summary']), 'backward share', (e['i'] > 90).mean())
    C = f.Cloud(S, 1000, -400, 400); mj = C.T0 - 2400000.5; print('mid MJD', mj, 'region (RA, Dec, arcmin long, wide)', {k: [round(v, 4) for v in C.middle(mj + k)] for k in (-365, -90, -32, -16, 0, 16, 32, 90, 365)}, flush=True)
